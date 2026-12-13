"""Generator for campaigns.csv linked to businesses.csv."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CAMPAIGN_OBJECTIVES, CHANNELS, DATASET_SCHEMAS


def generate(
    businesses_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 5,
) -> pd.DataFrame:
    if businesses_df is None:
        businesses_df = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    # Ensure every tenant gets at least one campaign when n == len(businesses_df)
    if n >= len(businesses_df):
        base_idx = np.arange(len(businesses_df))
        extra_idx = rng.integers(0, len(businesses_df), size=n - len(businesses_df))
        b_idx = np.concatenate([base_idx, extra_idx])
    else:
        b_idx = rng.integers(0, len(businesses_df), size=n)

    b_sample = businesses_df.iloc[b_idx].reset_index(drop=True)
    idx = np.arange(1, n + 1)
    campaign_ids = [f"CAM_{i:06d}" for i in idx]

    objectives = rng.choice(CAMPAIGN_OBJECTIVES, size=n, p=[0.35, 0.28, 0.12, 0.13, 0.12])
    channels = rng.choice(CHANNELS, size=n, p=[0.52, 0.14, 0.08, 0.06, 0.14, 0.06])
    target_langs = b_sample["preferred_language"].to_numpy()
    budgets = np.round(np.clip(b_sample["monthly_marketing_budget"].to_numpy() * rng.uniform(0.3, 1.2, size=n), 500.0, 75000.0), 2)

    b_created = pd.to_datetime(b_sample["created_at"])
    start_dt = b_created + pd.to_timedelta(rng.integers(2, 180, size=n), unit="D")
    duration_days = rng.integers(7, 45, size=n)
    end_dt = start_dt + pd.to_timedelta(duration_days, unit="D")

    holdout_pct = rng.choice([0.10, 0.15, 0.20, 0.25], size=n, p=[0.20, 0.35, 0.35, 0.10])
    statuses = rng.choice(["completed", "active", "scheduled", "paused"], size=n, p=[0.55, 0.25, 0.10, 0.10])

    themes = ["Festive", "Monsoon", "New Arrivals", "Neighborhood", "VIP Repeat", "Weekend", "Clearance", "Referral"]
    theme_arr = rng.choice(themes, size=n)
    names = [
        f"{th} {obj.replace('_', ' ').title()} - {ind}"
        for th, obj, ind in zip(theme_arr, objectives, b_sample["industry"].to_numpy())
    ]

    df = pd.DataFrame(
        {
            "campaign_id": campaign_ids,
            "tenant_id": b_sample["tenant_id"].to_numpy(),
            "campaign_name": names,
            "objective": objectives,
            "budget": budgets,
            "start_date": start_dt.dt.strftime("%Y-%m-%d"),
            "end_date": end_dt.dt.strftime("%Y-%m-%d"),
            "channel": channels,
            "target_language": target_langs,
            "holdout_percentage": holdout_pct,
            "campaign_status": statuses,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["campaigns"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "campaigns.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
