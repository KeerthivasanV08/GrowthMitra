"""Evaluation runner for Follow-Up Fatigue Governor & Consent Compliance Overrides."""

from __future__ import annotations

from typing import Any, Dict

from ml.common.paths import EVALUATION_REPORTS_DIR
from ml.common.utils import read_json, utc_now_iso, write_json
from ml.training.train_fatigue_classifier import (
    compute_rule_fatigue_score,
    enforce_compliance_guardrails,
)
from ml.training.train_intent_classifier import check_deterministic_unsubscribe


def run_evaluation() -> Dict[str, Any]:
    # Verify hard compliance overrides cannot be bypassed by ML outputs
    case_withdrawn = enforce_compliance_guardrails(
        consent_status="withdrawn",
        opt_out_flag=False,
        local_hour_ist=14,
        weekly_contacts=0,
        owner_approved=True,
        ml_recommended_action="continue",
    )
    case_quiet = enforce_compliance_guardrails(
        consent_status="granted",
        opt_out_flag=False,
        local_hour_ist=22,
        weekly_contacts=1,
        owner_approved=True,
        ml_recommended_action="continue",
    )
    case_unsub = check_deterministic_unsubscribe("Please STOP sending messages, unsubscribe me", "general_information")
    fatigue_probe = compute_rule_fatigue_score(
        reply_delay_seconds=90000,
        recent_message_count=5,
        repeated_unanswered=3,
        deferral_or_disengagement=1.0,
        channel_switch_or_recent_send=0.8,
    )

    assert not case_withdrawn["send_allowed"], "Withdrawn consent MUST block send!"
    assert not case_quiet["send_allowed"], "Quiet hours MUST block send!"
    assert case_unsub["suppress_marketing"], "Unsubscribe keyword MUST suppress!"

    report = {
        "evaluated_at": utc_now_iso(),
        "compliance_override_checks": {
            "withdrawn_consent_blocked": not case_withdrawn["send_allowed"],
            "quiet_hours_blocked": not case_quiet["send_allowed"],
            "deterministic_unsubscribe_suppressed": case_unsub["suppress_marketing"],
        },
        "high_fatigue_probe": fatigue_probe,
        "classifier_evaluation": read_json(EVALUATION_REPORTS_DIR / "followup_fatigue_evaluation.json", default={}),
    }
    write_json(EVALUATION_REPORTS_DIR / "followup_full_evaluation.json", report)
    return report


if __name__ == "__main__":
    run_evaluation()
