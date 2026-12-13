"""Model 13: Consent-Verified Campaign Experiment Designer (Challenge C7)."""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List

import pandas as pd

from ml.common.config import CONFIG


def deterministic_assignment_draw(seed: int, campaign_id: str, lead_id: str) -> float:
    digest = hashlib.sha256(f"{seed}:{campaign_id}:{lead_id}".encode("utf-8")).hexdigest()
    return int(digest[:12], 16) / float(16**12)


def design_campaign_experiment(
    campaign_id: str,
    candidates_df: pd.DataFrame,
    consent_df: pd.DataFrame,
    holdout_percentage: float = 0.20,
    seed: int = CONFIG.seed,
    target_language: str | None = None,
) -> Dict[str, Any]:
    """Perform consent pre-flight, eligibility checks, and reproducible treatment/control randomization."""
    con_map = consent_df.drop_duplicates("lead_id").set_index("lead_id")["consent_status"].to_dict()
    assignments: List[Dict[str, Any]] = []

    for _, row in candidates_df.iterrows():
        lid = str(row["lead_id"])
        tid = str(row["tenant_id"])
        c_status = con_map.get(lid, str(row.get("consent_status", "not_granted")))
        lang_ok = True if target_language is None else (str(row.get("language", "")) == target_language)

        if c_status != "granted":
            group = "ineligible"
            reason = f"consent_{c_status}"
            prob = 0.0
        elif not lang_ok:
            group = "ineligible"
            reason = "language_mismatch"
            prob = 0.0
        else:
            u = deterministic_assignment_draw(seed, campaign_id, lid)
            reason = "eligible"
            if u < holdout_percentage:
                group = "control"
                prob = round(holdout_percentage, 4)
            else:
                group = "treatment"
                prob = round(1.0 - holdout_percentage, 4)

        assignments.append(
            {
                "campaign_id": campaign_id,
                "tenant_id": tid,
                "lead_id": lid,
                "group_assignment": group,
                "exclusion_reason": "" if reason == "eligible" else reason,
                "consent_check_status": "passed" if c_status == "granted" else "blocked",
                "assignment_probability": prob,
                "randomization_seed": seed,
                "tracking_code": f"TRK_{campaign_id[-6:]}_{lid[-6:]}" if group != "ineligible" else "",
            }
        )

    res_df = pd.DataFrame(assignments)
    return {
        "campaign_id": campaign_id,
        "randomization_seed": seed,
        "holdout_percentage": holdout_percentage,
        "counts": res_df["group_assignment"].value_counts().to_dict(),
        "assignments_df": res_df,
    }
