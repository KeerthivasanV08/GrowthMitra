"""Generator for customer_identity.csv (pseudonymized identity resolution mapping, no raw PII)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS
from ml.common.utils import stable_hash


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 3,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    df_src = leads_df.iloc[:num_rows].copy() if len(leads_df) >= num_rows else leads_df.copy()
    n = len(df_src)

    cust_ids = df_src["customer_id"].to_numpy()
    pseudo_keys = [stable_hash(f"msme_cust:{cid}") for cid in cust_ids]
    match_groups = [f"IDGRP_{cid.replace('CUST_', '')}" for cid in cust_ids]
    id_sources = rng.choice(
        ["whatsapp_hashed_phone", "crm_exact_id", "webform_hashed_email", "invoice_gst_hash"],
        size=n,
        p=[0.52, 0.24, 0.16, 0.08],
    )
    match_conf = np.where(
        id_sources == "crm_exact_id",
        1.0,
        np.round(rng.uniform(0.76, 0.99, size=n), 3),
    )

    df = pd.DataFrame(
        {
            "customer_id": cust_ids,
            "tenant_id": df_src["tenant_id"].to_numpy(),
            "lead_id": df_src["lead_id"].to_numpy(),
            "pseudonymous_identity_key": pseudo_keys,
            "identity_match_group": match_groups,
            "identity_source": id_sources,
            "match_confidence": match_conf,
            "created_at": df_src["created_at"].to_numpy(),
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["customer_identity"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "customer_identity.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
