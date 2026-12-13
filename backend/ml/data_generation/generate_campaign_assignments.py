"""Generator for campaign_assignments.csv enforcing consent pre-flight & reproducible holdouts."""

from __future__ import annotations

import hashlib
from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS


def _deterministic_u(seed: int, campaign_id: str, lead_id: str) -> float:
    digest = hashlib.sha256(f"{seed}:{campaign_id}:{lead_id}".encode("utf-8")).hexdigest()
    return int(digest[:12], 16) / float(16**12)


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    consent_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 6,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")
    if consent_df is None:
        consent_df = pd.read_csv(RAW_SYNTHETIC_DIR / "consent.csv")

    rng = np.random.default_rng(seed)
    # Build tenant -> first campaign lookup
    tenant_camp = campaigns_df.drop_duplicates("tenant_id").set_index("tenant_id")
    consent_map = consent_df.drop_duplicates("lead_id").set_index("lead_id")["consent_status"].to_dict()

    l_sample = leads_df.iloc[:num_rows].copy() if len(leads_df) >= num_rows else leads_df.copy()
    n = len(l_sample)

    idx = np.arange(1, n + 1)
    assignment_ids = [f"ASN_{i:06d}" for i in idx]

    tenant_ids = l_sample["tenant_id"].to_numpy()
    lead_ids = l_sample["lead_id"].to_numpy()
    camp_ids = tenant_camp.loc[tenant_ids, "campaign_id"].to_numpy()
    holdouts = tenant_camp.loc[tenant_ids, "holdout_percentage"].to_numpy(dtype=float)
    camp_starts = pd.to_datetime(tenant_camp.loc[tenant_ids, "start_date"].to_numpy())
    lead_created = pd.to_datetime(l_sample["created_at"])

    # Assignment happens after both lead creation and campaign start
    assign_dt = pd.Series(np.maximum(camp_starts.values, lead_created.values)) + pd.to_timedelta(
        rng.integers(60, 7 * 86400, size=n), unit="s"
    )

    groups = np.empty(n, dtype=object)
    elig_statuses = np.empty(n, dtype=object)
    consent_checks = np.empty(n, dtype=object)
    assign_probs = np.empty(n, dtype=float)
    rand_seeds = np.full(n, CONFIG.seed, dtype=int)

    for i in range(n):
        lid = lead_ids[i]
        cid = camp_ids[i]
        c_status = consent_map.get(lid, "not_granted")
        h_pct = holdouts[i]
        # Never assign non-consented or withdrawn leads to treatment
        if c_status != "granted":
            groups[i] = "ineligible"
            elig_statuses[i] = f"ineligible_consent_{c_status}"
            consent_checks[i] = "blocked"
            assign_probs[i] = 0.0
        else:
            u = _deterministic_u(CONFIG.seed, cid, lid)
            elig_statuses[i] = "eligible"
            consent_checks[i] = "passed"
            if u < h_pct:
                groups[i] = "control"
                assign_probs[i] = round(h_pct, 4)
            else:
                groups[i] = "treatment"
                assign_probs[i] = round(1.0 - h_pct, 4)

    df = pd.DataFrame(
        {
            "assignment_id": assignment_ids,
            "tenant_id": tenant_ids,
            "campaign_id": camp_ids,
            "lead_id": lead_ids,
            "group_assignment": groups,
            "assignment_timestamp": assign_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "eligibility_status": elig_statuses,
            "consent_check_status": consent_checks,
            "randomization_seed": rand_seeds,
            "assignment_probability": assign_probs,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["campaign_assignments"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "campaign_assignments.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
