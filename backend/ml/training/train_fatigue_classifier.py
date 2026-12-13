"""Model 8: Consent-First Follow-Up Fatigue Governor & Supervised Classifier (Challenges C3 & C6)."""

from __future__ import annotations

from typing import Any, Dict

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def compute_rule_fatigue_score(
    reply_delay_seconds: float,
    recent_message_count: int,
    repeated_unanswered: int,
    deferral_or_disengagement: float,
    channel_switch_or_recent_send: float,
) -> Dict[str, Any]:
    """Transparent configurable fatigue formula: F = 100 * (0.25D + 0.20M + 0.20R + 0.20V + 0.15S)."""
    w = CONFIG.fatigue_weights
    d_norm = float(np.clip(reply_delay_seconds / 86400.0, 0.0, 1.0))
    m_norm = float(np.clip(recent_message_count / 6.0, 0.0, 1.0))
    r_norm = float(np.clip(repeated_unanswered / 3.0, 0.0, 1.0))
    v_norm = float(np.clip(deferral_or_disengagement, 0.0, 1.0))
    s_norm = float(np.clip(channel_switch_or_recent_send, 0.0, 1.0))

    f_score = 100.0 * (
        w["reply_delay"] * d_norm
        + w["message_volume"] * m_norm
        + w["repeated_unanswered"] * r_norm
        + w["deferral_signal"] * v_norm
        + w["channel_switch"] * s_norm
    )
    f_score = round(float(np.clip(f_score, 0.0, 100.0)), 2)

    if f_score < 30:
        action = "continue"
    elif f_score < 50:
        action = "slow_down"
    elif f_score < 70:
        action = "value_only"
    elif f_score < 85:
        action = "pause"
    else:
        action = "stop"

    return {
        "fatigue_score": f_score,
        "recommended_action": action,
        "components": {"D": round(d_norm, 3), "M": round(m_norm, 3), "R": round(r_norm, 3), "V": round(v_norm, 3), "S": round(s_norm, 3)},
    }


def enforce_compliance_guardrails(
    consent_status: str,
    opt_out_flag: bool,
    local_hour_ist: int,
    weekly_contacts: int,
    owner_approved: bool,
    ml_recommended_action: str,
) -> Dict[str, Any]:
    """Deterministic hard constraints that ALWAYS override any ML fatigue or conversion prediction."""
    blocks = []
    if consent_status == "withdrawn":
        blocks.append("withdrawn_consent_block")
    elif consent_status != "granted":
        blocks.append("missing_required_consent_block")
    if opt_out_flag:
        blocks.append("opt_out_suppression")
    if local_hour_ist >= CONFIG.quiet_hours_start or local_hour_ist < CONFIG.quiet_hours_end:
        blocks.append("quiet_hours_block")
    if weekly_contacts >= CONFIG.weekly_contact_cap:
        blocks.append("weekly_frequency_cap_block")
    if not owner_approved:
        blocks.append("owner_approval_required")

    allowed = len(blocks) == 0 and ml_recommended_action != "stop"
    final_action = "blocked" if blocks else ml_recommended_action
    return {
        "send_allowed": allowed,
        "final_action": final_action,
        "hard_blocks": blocks,
        "ml_recommended_action": ml_recommended_action,
    }


def train_fatigue_classifier() -> Dict[str, Any]:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DOMAINS["followup"] / "followup_dataset.csv")

    # Train supervised classifier ONLY on reviewed rows (human_qa_reviewed / rule_verified_synthetic)
    reviewed = df[df["annotation_source"].isin(["human_qa_reviewed", "rule_verified_synthetic"])].copy()
    reviewed["reply_delay_seconds"] = pd.to_numeric(reviewed["reply_delay_seconds"], errors="coerce").fillna(3600.0)
    reviewed["is_defer_or_unsub"] = reviewed["intent_label"].isin(["defer", "unsubscribe"]).astype(int)

    # Conversation-level volume features
    conv_counts = reviewed.groupby("conversation_id")["message_id"].transform("count")
    reviewed["conv_msg_count"] = conv_counts

    cat_cols = ["intent_label", "language", "channel", "sender_type"]
    num_cols = ["reply_delay_seconds", "conv_msg_count", "is_defer_or_unsub"]

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=CONFIG.seed)
    tr_idx, te_idx = next(splitter.split(reviewed, reviewed["fatigue_label"], groups=reviewed["lead_id"]))
    train_df = reviewed.iloc[tr_idx]
    test_df = reviewed.iloc[te_idx]

    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )
    clf = Pipeline(
        [
            ("prep", pre),
            ("lr", LogisticRegression(max_iter=500, class_weight="balanced", random_state=CONFIG.seed)),
        ]
    )
    clf.fit(train_df[cat_cols + num_cols], train_df["fatigue_label"])
    preds = clf.predict(test_df[cat_cols + num_cols])
    macro_f1 = round(float(f1_score(test_df["fatigue_label"], preds, average="macro")), 4)

    art_dir = ARTIFACT_DOMAINS["followup"]
    joblib.dump(clf, art_dir / "fatigue_classifier.pkl")

    fatigue_config = {
        "version": CONFIG.model_version,
        "prototype_weights": CONFIG.fatigue_weights,
        "prototype_thresholds": {
            "0_29": "continue",
            "30_49": "slow_down",
            "50_69": "value_only",
            "70_84": "pause",
            "85_100": "stop",
        },
        "hard_compliance_rules": {
            "withdrawn_consent": "block",
            "missing_consent": "block",
            "opt_out": "suppress",
            "quiet_hours_ist": f"{CONFIG.quiet_hours_start}:00-{CONFIG.quiet_hours_end}:00",
            "weekly_contact_cap": CONFIG.weekly_contact_cap,
            "owner_approval_required": True,
        },
        "note": "Thresholds are prototype values subject to MSME pilot calibration. Compliance rules cannot be overridden by ML.",
    }
    metadata = {
        "model_name": "followup_fatigue_governor_and_classifier",
        "version": CONFIG.model_version,
        "algorithm": "Deterministic Compliance Guard + Weighted Rule Fatigue Engine + LogisticRegression Classifier",
        "training_timestamp": utc_now_iso(),
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "evaluation_metrics": {"test_fatigue_macro_f1": macro_f1},
        "artifact_path": str(art_dir / "fatigue_classifier.pkl"),
    }

    write_json(art_dir / "fatigue_config.json", fatigue_config)
    write_json(art_dir / "model_metadata.json", metadata)
    write_json(EVALUATION_REPORTS_DIR / "followup_fatigue_evaluation.json", metadata)
    register_model("followup_fatigue", metadata)
    logger.info("Trained Follow-up Fatigue Classifier (Test Macro-F1=%.4f) & saved compliance config.", macro_f1)
    return metadata


if __name__ == "__main__":
    train_fatigue_classifier()
