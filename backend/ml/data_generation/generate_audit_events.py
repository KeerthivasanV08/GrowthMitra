"""Generator for audit_events.csv (immutable ML & consent compliance audit log)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import AUDIT_ACTIONS, DATASET_SCHEMAS


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 19,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    l_idx = rng.integers(0, len(leads_df), size=n)
    l_sample = leads_df.iloc[l_idx].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    audit_ids = [f"AUD_{i:06d}" for i in idx]

    actions = rng.choice(AUDIT_ACTIONS, size=n, p=[0.16, 0.14, 0.06, 0.14, 0.12, 0.10, 0.08, 0.10, 0.10])
    actor_types = np.where(
        np.isin(actions, ["approval", "override"]),
        "msme_owner",
        np.where(np.isin(actions, ["opt_out", "consent_change"]), "lead_user", "system_guardrail"),
    )
    actor_ids = np.where(
        actor_types == "msme_owner",
        l_sample["assigned_to"].to_numpy(),
        np.where(actor_types == "lead_user", l_sample["lead_id"].to_numpy(), "POLICY_ENGINE_V1"),
    )
    entity_types = np.where(
        np.isin(actions, ["consent_change", "opt_out"]),
        "consent",
        np.where(actions == "campaign_assignment", "campaign_assignment", "lead"),
    )

    decisions = np.where(
        np.isin(actions, ["send_blocked", "opt_out"]),
        "blocked",
        np.where(actions == "override", "owner_overridden", "allowed"),
    )
    reason_map = {
        "prediction": "fit_intent_confidence_scored",
        "approval": "human_in_the_loop_approved",
        "override": "owner_manual_priority_adjustment",
        "send_attempt": "consent_and_quiet_hours_verified",
        "send_blocked": "consent_missing_or_quiet_hours_or_cap",
        "consent_change": "dpdp_consent_ledger_updated",
        "opt_out": "deterministic_unsubscribe_suppression",
        "model_inference": "lightgbm_bayesian_inference_logged",
        "campaign_assignment": "seeded_holdout_randomization_logged",
    }
    reasons = [reason_map[a] for a in actions]

    lead_ts = pd.to_datetime(l_sample["created_at"])
    ev_ts = lead_ts + pd.to_timedelta(rng.integers(30, 30 * 86400, size=n), unit="s")

    df = pd.DataFrame(
        {
            "audit_id": audit_ids,
            "tenant_id": l_sample["tenant_id"].to_numpy(),
            "actor_id": actor_ids,
            "actor_type": actor_types,
            "action": actions,
            "entity_type": entity_types,
            "entity_id": l_sample["lead_id"].to_numpy(),
            "model_version": CONFIG.model_version,
            "reason_codes": reasons,
            "decision": decisions,
            "timestamp": ev_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["audit_events"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "audit_events.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
