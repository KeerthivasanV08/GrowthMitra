"""Generator for interactions.csv linked to leads with realistic response latencies & consent respect."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CHANNELS, DATASET_SCHEMAS, INTENT_LABELS, SENTIMENT_LABELS


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 8,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    if n >= len(leads_df):
        base_idx = np.arange(len(leads_df))
        extra_idx = rng.integers(0, len(leads_df), size=n - len(leads_df))
        l_idx = np.concatenate([base_idx, extra_idx])
    else:
        l_idx = rng.integers(0, len(leads_df), size=n)

    l_sample = leads_df.iloc[l_idx].reset_index(drop=True)
    idx = np.arange(1, n + 1)
    interaction_ids = [f"INT_{i:06d}" for i in idx]

    consent_granted = l_sample["consent_status"].to_numpy() == "granted"
    # Outbound interactions only occur when consent is granted; non-granted leads only have inbound interactions
    directions = np.where(
        consent_granted & (rng.random(n) < 0.48),
        "outbound",
        "inbound",
    )

    int_types = np.where(
        directions == "inbound",
        rng.choice(["whatsapp_message", "web_enquiry", "incoming_call", "walkin_visit"], size=n, p=[0.55, 0.18, 0.17, 0.10]),
        rng.choice(["whatsapp_followup", "quotation_sent", "callback_made", "appointment_reminder"], size=n, p=[0.45, 0.25, 0.18, 0.12]),
    )

    lead_created = pd.to_datetime(l_sample["created_at"])
    int_ts = lead_created + pd.to_timedelta(rng.integers(60, 18 * 86400, size=n), unit="s")

    statuses = l_sample["status"].to_numpy()
    won_mask = statuses == "won"
    resp_time = np.where(
        won_mask,
        np.round(rng.lognormal(mean=5.8, sigma=0.9, size=n), 1),
        np.round(rng.lognormal(mean=7.3, sigma=1.1, size=n), 1),
    )
    resp_time = np.clip(resp_time, 15.0, 172800.0)

    intents = np.empty(n, dtype=object)
    sentiments = np.empty(n, dtype=object)
    if won_mask.any():
        intents[won_mask] = rng.choice(
            INTENT_LABELS, size=int(won_mask.sum()), p=[0.18, 0.22, 0.34, 0.12, 0.04, 0.02, 0.00, 0.08]
        )
        sentiments[won_mask] = rng.choice(SENTIMENT_LABELS, size=int(won_mask.sum()), p=[0.65, 0.30, 0.05])
    non_won = ~won_mask
    if non_won.any():
        intents[non_won] = rng.choice(
            INTENT_LABELS, size=int(non_won.sum()), p=[0.22, 0.20, 0.06, 0.10, 0.12, 0.14, 0.06, 0.10]
        )
        sentiments[non_won] = rng.choice(SENTIMENT_LABELS, size=int(non_won.sum()), p=[0.25, 0.48, 0.27])

    channels = rng.choice(CHANNELS, size=n, p=[0.55, 0.08, 0.07, 0.16, 0.08, 0.06])

    df = pd.DataFrame(
        {
            "interaction_id": interaction_ids,
            "tenant_id": l_sample["tenant_id"].to_numpy(),
            "lead_id": l_sample["lead_id"].to_numpy(),
            "interaction_type": int_types,
            "direction": directions,
            "interaction_timestamp": int_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "response_time_seconds": resp_time,
            "message_language": l_sample["language"].to_numpy(),
            "intent_label": intents,
            "sentiment_label": sentiments,
            "owner_id": l_sample["assigned_to"].to_numpy(),
            "channel": channels,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["interactions"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "interactions.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
