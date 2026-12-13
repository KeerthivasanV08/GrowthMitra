"""Generator for sales.csv (online & offline INR transactions with hashed payment refs)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS
from ml.common.utils import stable_hash


def generate(
    outcomes_df: Optional[pd.DataFrame] = None,
    campaigns_df: Optional[pd.DataFrame] = None,
    leads_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 18,
) -> pd.DataFrame:
    if outcomes_df is None:
        outcomes_df = pd.read_csv(RAW_SYNTHETIC_DIR / "outcomes.csv")
    if campaigns_df is None:
        campaigns_df = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")
    if leads_df is None:
        leads_df = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    tenant_camp = campaigns_df.drop_duplicates("tenant_id").set_index("tenant_id")["campaign_id"]

    won_outcomes = outcomes_df[outcomes_df["outcome"] == "won"].reset_index(drop=True)
    if len(won_outcomes) == 0:
        won_outcomes = outcomes_df.reset_index(drop=True)

    # First include all won outcomes, then repeat purchases by won leads to reach n rows
    if n >= len(won_outcomes):
        base_idx = np.arange(len(won_outcomes))
        extra_idx = rng.integers(0, len(won_outcomes), size=n - len(won_outcomes))
        sel_idx = np.concatenate([base_idx, extra_idx])
    else:
        sel_idx = rng.integers(0, len(won_outcomes), size=n)

    w_sample = won_outcomes.iloc[sel_idx].reset_index(drop=True)
    idx = np.arange(1, n + 1)
    sale_ids = [f"SAL_{i:06d}" for i in idx]

    # First occurrence uses outcome_date; repeat purchases occur 15-120 days later
    out_dt = pd.to_datetime(w_sample["outcome_date"])
    repeat_offsets = np.where(np.arange(n) < len(won_outcomes), 0, rng.integers(15, 120, size=n))
    tx_dt = out_dt + pd.to_timedelta(repeat_offsets, unit="D")

    base_amt = np.maximum(w_sample["conversion_value"].to_numpy(dtype=float), 350.0)
    amounts = np.where(
        np.arange(n) < len(won_outcomes),
        base_amt,
        np.round(base_amt * rng.uniform(0.6, 1.35, size=n), 2),
    )

    camp_ids = tenant_camp.loc[w_sample["tenant_id"].to_numpy()].to_numpy()
    camp_ids = np.where(rng.random(n) < 0.25, "", camp_ids)

    pay_hashes = [stable_hash(f"pay:{sid}:{lid}:{amt}")[:32] for sid, lid, amt in zip(sale_ids, w_sample["lead_id"].to_numpy(), amounts)]
    attr_sources = rng.choice(
        ["online_upi", "offline_cash_pos", "whatsapp_invoice_link", "offline_coupon_redemption", "bank_neft"],
        size=n,
        p=[0.36, 0.26, 0.18, 0.12, 0.08],
    )
    coupons = np.where(
        attr_sources == "offline_coupon_redemption",
        [f"GM{c[-4:]}" for c in sale_ids],
        np.where(rng.random(n) < 0.25, [f"FEST{rng.integers(10,99)}" for _ in range(n)], ""),
    )
    verif = rng.choice(["verified_settled", "verified_pos_receipt", "pending_reconciliation"], size=n, p=[0.74, 0.21, 0.05])

    df = pd.DataFrame(
        {
            "sale_id": sale_ids,
            "tenant_id": w_sample["tenant_id"].to_numpy(),
            "lead_id": w_sample["lead_id"].to_numpy(),
            "campaign_id": camp_ids,
            "transaction_date": tx_dt.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "amount": amounts,
            "payment_reference_hash": pay_hashes,
            "coupon_code": coupons,
            "attribution_source": attr_sources,
            "verification_status": verif,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["sales"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "sales.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
