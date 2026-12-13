"""Generator for relationships.csv (first-party consented entity relationships)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, RELATIONSHIP_TYPES


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 10,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    total_leads = len(leads_df)

    # Prefer pairing leads within the same tenant where possible, else adjacent leads
    src_idx = rng.integers(0, total_leads, size=n)
    offset = rng.integers(1, min(15, max(total_leads - 1, 2)), size=n)
    tgt_idx = (src_idx + offset) % total_leads

    src_leads = leads_df.iloc[src_idx].reset_index(drop=True)
    tgt_leads = leads_df.iloc[tgt_idx].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    rel_ids = [f"REL_{i:06d}" for i in idx]

    rel_types = rng.choice(RELATIONSHIP_TYPES, size=n, p=[0.32, 0.16, 0.16, 0.14, 0.12, 0.10])
    evidence_map = {
        "referred_by": "first_party_referral_code",
        "member_of": "business_group_directory",
        "same_household": "explicit_family_order_link",
        "associated_with": "shared_gst_billing_entity",
        "shared_link": "tracked_referral_whatsapp_link",
        "organisation_member": "b2b_account_contact_roster",
    }
    ev_sources = [evidence_map[rt] for rt in rel_types]

    src_ts = pd.to_datetime(src_leads["created_at"])
    tgt_ts = pd.to_datetime(tgt_leads["created_at"])
    ev_ts = pd.Series(np.maximum(src_ts.values, tgt_ts.values)) + pd.to_timedelta(
        rng.integers(60, 14 * 86400, size=n), unit="s"
    )
    confidence = np.round(rng.uniform(0.68, 0.99, size=n), 3)

    df = pd.DataFrame(
        {
            "relationship_id": rel_ids,
            "tenant_id": src_leads["tenant_id"].to_numpy(),
            "source_entity_id": src_leads["lead_id"].to_numpy(),
            "target_entity_id": tgt_leads["lead_id"].to_numpy(),
            "relationship_type": rel_types,
            "evidence_source": ev_sources,
            "evidence_timestamp": ev_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "confidence": confidence,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["relationships"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "relationships.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
