"""Generator for leads.csv linked to businesses.csv with realistic MSME attributes."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CONSENT_STATUSES, DATASET_SCHEMAS, LEAD_SOURCES
from ml.data_generation.corpora import INDIA_REGIONS, INDUSTRY_PROFILES, OWNER_FIRST_NAMES


def generate(
    businesses_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 2,
) -> pd.DataFrame:
    if businesses_df is None:
        businesses_df = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    b_idx = rng.integers(0, len(businesses_df), size=n)
    b_sample = businesses_df.iloc[b_idx].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    lead_ids = [f"LEAD_{i:06d}" for i in idx]

    # ~84% unique customers, ~16% repeat/shared customer_id for group-aware splitting
    unique_cust_pool = max(int(n * 0.84), 1)
    cust_nums = np.arange(1, n + 1)
    repeat_mask = cust_nums > unique_cust_pool
    cust_nums[repeat_mask] = rng.integers(1, unique_cust_pool + 1, size=int(repeat_mask.sum()))
    customer_ids = [f"CUST_{c:06d}" for c in cust_nums]

    sources = rng.choice(LEAD_SOURCES, size=n, p=[0.36, 0.16, 0.12, 0.08, 0.10, 0.07, 0.07, 0.04])
    industries = b_sample["industry"].to_numpy()
    states = b_sample["state"].to_numpy()
    pincodes = b_sample["pincode"].to_numpy()
    langs = b_sample["preferred_language"].to_numpy()

    localities = np.empty(n, dtype=object)
    for st, reg in INDIA_REGIONS.items():
        m = states == st
        if m.any():
            localities[m] = rng.choice(reg["localities"], size=int(m.sum()))

    # Script correlated with language
    script_map = {
        "English": "Latin",
        "Hinglish": "Latin",
        "Tanglish": "Latin",
        "Hindi": "Devanagari",
        "Tamil": "Tamil",
    }
    scripts = np.array([script_map[l] for l in langs], dtype=object)
    # 15% of Hindi/Tamil leads use code-mixed Latin/Native script
    cm_hindi = (langs == "Hindi") & (rng.random(n) < 0.15)
    cm_tamil = (langs == "Tamil") & (rng.random(n) < 0.15)
    scripts[cm_hindi] = "Mixed_Devanagari_Latin"
    scripts[cm_tamil] = "Mixed_Tamil_Latin"

    requirements = np.empty(n, dtype=object)
    for ind, prof in INDUSTRY_PROFILES.items():
        m = industries == ind
        if m.any():
            prods = rng.choice(prof["products"], size=int(m.sum()))
            requirements[m] = [f"Looking for {p} details and quotation" for p in prods]

    aovs = b_sample["average_order_value"].to_numpy()
    budget_min = np.round(np.clip(aovs * rng.uniform(0.55, 1.15, size=n), 250.0, 60000.0), 2)
    budget_max = np.round(budget_min * rng.uniform(1.15, 1.85, size=n), 2)

    owners = rng.choice(OWNER_FIRST_NAMES, size=n)
    assigned_to = [f"OWN_{o.upper()}_{int(t[-3:]):03d}" for o, t in zip(owners, b_sample["tenant_id"].to_numpy())]

    # Timestamps spanning 2025-01-01 to 2026-11-30 strictly after business created_at
    b_created = pd.to_datetime(b_sample["created_at"])
    lead_offsets = rng.integers(1, 320 * 86400, size=n)
    created_ts = b_created + pd.to_timedelta(lead_offsets, unit="s")
    created_at = created_ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    consent_status = rng.choice(CONSENT_STATUSES, size=n, p=[0.74, 0.13, 0.13])

    # Latent quality drives contacted probability and final status realistically
    source_quality = np.where(
        np.isin(sources, ["Referral", "WhatsApp", "Walk-in"]),
        0.72,
        np.where(np.isin(sources, ["Web Form", "Phone", "QR"]), 0.52, 0.35),
    )
    budget_fit = np.clip((budget_max - aovs * 0.7) / np.maximum(aovs, 1.0), -0.3, 0.4)
    latent_propensity = np.clip(source_quality + budget_fit * 0.3 + rng.normal(0, 0.15, size=n), 0.05, 0.95)

    contacted_flag = rng.random(n) < latent_propensity
    # Pending vs resolved outcomes (latest 15% of leads more likely pending)
    max_ts = created_ts.max()
    is_recent = (max_ts - created_ts).dt.days < 35
    is_pending = is_recent | (rng.random(n) < 0.16)

    # Conversion probability higher when contacted & high latent propensity
    conv_prob = np.clip(0.12 + 0.35 * latent_propensity + 0.18 * contacted_flag.astype(float), 0.04, 0.85)
    is_won = rng.random(n) < conv_prob

    statuses = np.empty(n, dtype=object)
    for i in range(n):
        if is_pending.iloc[i]:
            if not contacted_flag[i]:
                statuses[i] = "new" if rng.random() < 0.6 else "pending"
            else:
                statuses[i] = rng.choice(["contacted", "qualified", "pending"], p=[0.4, 0.35, 0.25])
        else:
            statuses[i] = "won" if is_won[i] else "lost"

    df = pd.DataFrame(
        {
            "lead_id": lead_ids,
            "tenant_id": b_sample["tenant_id"].to_numpy(),
            "customer_id": customer_ids,
            "source": sources,
            "industry": industries,
            "locality": localities,
            "state": states,
            "pincode": pincodes,
            "language": langs,
            "script": scripts,
            "requirement": requirements,
            "budget_min": budget_min,
            "budget_max": budget_max,
            "assigned_to": assigned_to,
            "created_at": created_at,
            "status": statuses,
            "consent_status": consent_status,
            "contacted_flag": contacted_flag,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["leads"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "leads.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
