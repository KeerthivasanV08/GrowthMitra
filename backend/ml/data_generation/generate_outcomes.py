"""Generator for outcomes.csv aligned with leads.csv and realistic contact propensities."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 9,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    l_src = leads_df.iloc[:num_rows].copy() if len(leads_df) >= num_rows else leads_df.copy()
    n = len(l_src)

    idx = np.arange(1, n + 1)
    outcome_ids = [f"OUT_{i:06d}" for i in idx]

    statuses = l_src["status"].to_numpy()
    outcomes = np.where(statuses == "won", "won", np.where(statuses == "lost", "lost", "pending"))

    # Conversion value strictly > 0 for won, 0 for lost/pending
    budget_mid = 0.5 * (l_src["budget_min"].to_numpy() + l_src["budget_max"].to_numpy())
    conv_val = np.where(outcomes == "won", np.round(budget_mid * rng.uniform(0.85, 1.15, size=n), 2), 0.0)

    lead_created = pd.to_datetime(l_src["created_at"])
    out_dt = lead_created + pd.to_timedelta(rng.integers(2, 32, size=n), unit="D")
    label_dt = out_dt + pd.to_timedelta(rng.integers(1, 72, size=n), unit="h")

    # Propensity score reflecting observable lead covariates (source + budget + consent)
    src = l_src["source"].to_numpy()
    base_p = np.where(
        np.isin(src, ["Referral", "WhatsApp", "Walk-in"]),
        0.70,
        np.where(np.isin(src, ["Web Form", "Phone", "QR"]), 0.50, 0.34),
    )
    consent_adj = np.where(l_src["consent_status"].to_numpy() == "granted", 0.08, -0.10)
    contact_prob = np.round(np.clip(base_p + consent_adj + rng.normal(0, 0.07, size=n), 0.08, 0.92), 4)

    outcome_sources = np.where(
        outcomes == "won",
        rng.choice(["pos_invoice", "upi_settlement", "crm_owner_confirmed"], size=n, p=[0.35, 0.40, 0.25]),
        np.where(outcomes == "lost", "crm_closed_lost", "pipeline_open"),
    )

    df = pd.DataFrame(
        {
            "outcome_id": outcome_ids,
            "tenant_id": l_src["tenant_id"].to_numpy(),
            "lead_id": l_src["lead_id"].to_numpy(),
            "outcome": outcomes,
            "conversion_value": conv_val,
            "outcome_date": out_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "contacted_flag": l_src["contacted_flag"].to_numpy(),
            "contact_probability": contact_prob,
            "outcome_source": outcome_sources,
            "label_timestamp": label_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["outcomes"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "outcomes.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
