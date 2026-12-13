"""Generator for lead_events.csv linked to leads and campaigns."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, EVENT_TYPES


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 7,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    tenant_camp = campaigns_df.drop_duplicates("tenant_id").set_index("tenant_id")["campaign_id"]

    # Ensure every lead has at least 1 event if n >= len(leads_df)
    if n >= len(leads_df):
        base_idx = np.arange(len(leads_df))
        extra_idx = rng.integers(0, len(leads_df), size=n - len(leads_df))
        l_idx = np.concatenate([base_idx, extra_idx])
    else:
        l_idx = rng.integers(0, len(leads_df), size=n)

    l_sample = leads_df.iloc[l_idx].reset_index(drop=True)
    idx = np.arange(1, n + 1)
    event_ids = [f"LEV_{i:06d}" for i in idx]

    statuses = l_sample["status"].to_numpy()
    event_types = np.empty(n, dtype=object)

    won_mask = statuses == "won"
    lost_mask = statuses == "lost"
    pend_mask = ~(won_mask | lost_mask)

    if won_mask.any():
        event_types[won_mask] = rng.choice(
            EVENT_TYPES,
            size=int(won_mask.sum()),
            p=[0.14, 0.10, 0.18, 0.16, 0.08, 0.10, 0.08, 0.04, 0.10, 0.02],
        )
    if lost_mask.any():
        event_types[lost_mask] = rng.choice(
            EVENT_TYPES,
            size=int(lost_mask.sum()),
            p=[0.24, 0.24, 0.16, 0.08, 0.10, 0.05, 0.04, 0.02, 0.00, 0.07],
        )
    if pend_mask.any():
        event_types[pend_mask] = rng.choice(
            EVENT_TYPES,
            size=int(pend_mask.sum()),
            p=[0.26, 0.22, 0.15, 0.10, 0.09, 0.07, 0.05, 0.02, 0.00, 0.04],
        )

    lead_created = pd.to_datetime(l_sample["created_at"])
    ev_ts = lead_created + pd.to_timedelta(rng.integers(30, 21 * 86400, size=n), unit="s")

    ev_values = np.where(
        np.isin(event_types, ["purchase", "quotation_request", "price_request"]),
        np.round(l_sample["budget_max"].to_numpy() * rng.uniform(0.6, 1.05, size=n), 2),
        0.0,
    )
    camp_ids = tenant_camp.loc[l_sample["tenant_id"].to_numpy()].to_numpy()
    # 30% organic (no campaign attribution)
    organic_mask = rng.random(n) < 0.30
    camp_ids = np.where(organic_mask, "", camp_ids)

    metadata = [f'{{"channel":"{src}","event":"{et}"}}' for src, et in zip(l_sample["source"].to_numpy(), event_types)]

    df = pd.DataFrame(
        {
            "event_id": event_ids,
            "tenant_id": l_sample["tenant_id"].to_numpy(),
            "lead_id": l_sample["lead_id"].to_numpy(),
            "event_type": event_types,
            "event_source": l_sample["source"].to_numpy(),
            "event_timestamp": ev_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event_value": ev_values,
            "campaign_id": camp_ids,
            "event_metadata": metadata,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["lead_events"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "lead_events.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
