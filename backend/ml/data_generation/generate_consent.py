"""Generator for consent.csv (authoritative consent ledger with withdrawals)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CONSENT_PURPOSES, DATASET_SCHEMAS


def generate(
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 4,
) -> pd.DataFrame:
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    df_src = leads_df.iloc[:num_rows].copy() if len(leads_df) >= num_rows else leads_df.copy()
    n = len(df_src)

    idx = np.arange(1, n + 1)
    consent_ids = [f"CON_{i:06d}" for i in idx]

    purposes = rng.choice(CONSENT_PURPOSES, size=n, p=[0.62, 0.16, 0.12, 0.10])
    source_to_channel = {
        "WhatsApp": "WhatsApp",
        "Instagram": "Instagram",
        "Web Form": "Web",
        "QR": "WhatsApp",
        "Phone": "Phone",
        "Walk-in": "SMS",
        "Referral": "WhatsApp",
        "CSV Import": "Email",
    }
    channels = np.array([source_to_channel.get(s, "WhatsApp") for s in df_src["source"].to_numpy()], dtype=object)
    statuses = df_src["consent_status"].to_numpy()

    lead_created = pd.to_datetime(df_src["created_at"])
    consent_ts = lead_created + pd.to_timedelta(rng.integers(0, 3600, size=n), unit="s")
    methods = np.where(
        statuses == "not_granted",
        "no_opt_in_recorded",
        rng.choice(["whatsapp_double_optin", "webform_checkbox", "qr_scan_optin", "verbal_recorded_ivr"], size=n),
    )
    evidences = [f"EVD_{cid}_{m[:6].upper()}" for cid, m in zip(consent_ids, methods)]

    # Withdrawal timestamp populated strictly when status == withdrawn and >= consent_ts
    withdrawal_ts = np.empty(n, dtype=object)
    withdrawal_ts[:] = ""
    w_mask = statuses == "withdrawn"
    if w_mask.any():
        w_offsets = rng.integers(3600, 45 * 86400, size=int(w_mask.sum()))
        w_dt = consent_ts[w_mask] + pd.to_timedelta(w_offsets, unit="s")
        withdrawal_ts[w_mask] = w_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ").to_numpy()

    df = pd.DataFrame(
        {
            "consent_id": consent_ids,
            "tenant_id": df_src["tenant_id"].to_numpy(),
            "lead_id": df_src["lead_id"].to_numpy(),
            "purpose": purposes,
            "channel": channels,
            "consent_status": statuses,
            "consent_timestamp": consent_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "consent_method": methods,
            "evidence_reference": evidences,
            "withdrawal_timestamp": withdrawal_ts,
            "policy_version": "dpdp_india_v1.2",
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["consent"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "consent.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
