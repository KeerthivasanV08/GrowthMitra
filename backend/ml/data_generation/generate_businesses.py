"""Generator for businesses.csv (synthetic Indian MSME profiles)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, INDUSTRIES
from ml.data_generation.corpora import BUSINESS_PREFIXES, INDIA_REGIONS, INDUSTRY_PROFILES

STATES = list(INDIA_REGIONS.keys())
BUSINESS_TYPES = ["Sole Proprietorship", "Partnership", "Private Limited", "LLP", "Home-Based D2C", "Family Retail"]


def generate(num_rows: int = CONFIG.default_synthetic_rows, seed: int = CONFIG.seed) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = max(num_rows, CONFIG.min_synthetic_rows) if num_rows >= CONFIG.min_synthetic_rows else num_rows

    idx = np.arange(1, n + 1)
    business_ids = [f"BIZ_{i:06d}" for i in idx]
    tenant_ids = [f"TEN_{i:06d}" for i in idx]

    state_arr = rng.choice(STATES, size=n, p=[0.18, 0.17, 0.14, 0.12, 0.12, 0.10, 0.09, 0.08])
    industry_arr = rng.choice(INDUSTRIES, size=n)

    cities = np.empty(n, dtype=object)
    pincodes = np.empty(n, dtype=object)
    pref_langs = np.empty(n, dtype=object)
    sec_langs = np.empty(n, dtype=object)

    for state in STATES:
        mask = state_arr == state
        cnt = int(mask.sum())
        if cnt == 0:
            continue
        reg = INDIA_REGIONS[state]
        cities[mask] = rng.choice(reg["cities"], size=cnt)
        pin_suffix = rng.integers(1000, 9999, size=cnt)
        pincodes[mask] = [f"{reg['pin_prefix']}{s:04d}" for s in pin_suffix]
        pref_langs[mask] = rng.choice(reg["pref_langs"], size=cnt, p=[0.45, 0.35, 0.20])
        sec_langs[mask] = rng.choice(reg["sec_langs"], size=cnt)

    prefixes = rng.choice(BUSINESS_PREFIXES, size=n)
    b_types = rng.choice(BUSINESS_TYPES, size=n, p=[0.42, 0.18, 0.14, 0.06, 0.12, 0.08])

    business_names = np.empty(n, dtype=object)
    target_customers = np.empty(n, dtype=object)
    aovs = np.empty(n, dtype=float)

    for ind in INDUSTRIES:
        mask = industry_arr == ind
        cnt = int(mask.sum())
        if cnt == 0:
            continue
        prof = INDUSTRY_PROFILES[ind]
        suffixes = rng.choice(prof["name_suffixes"], size=cnt)
        city_sub = cities[mask]
        pref_sub = prefixes[mask]
        business_names[mask] = [f"{p} {c} {s}" for p, c, s in zip(pref_sub, city_sub, suffixes)]
        target_customers[mask] = prof["target"]
        low, high = prof["aov"]
        aovs[mask] = np.round(rng.uniform(low, high, size=cnt), 2)

    monthly_lead_vol = rng.integers(18, 420, size=n)
    monthly_budget = np.round(np.clip(monthly_lead_vol * rng.uniform(25.0, 120.0, size=n), 1500.0, 85000.0), 2)
    age_months = rng.integers(3, 240, size=n)

    base_ts = pd.Timestamp("2024-01-01T00:00:00Z")
    offsets_sec = rng.integers(0, 540 * 86400, size=n)
    created_at = (base_ts + pd.to_timedelta(offsets_sec, unit="s")).strftime("%Y-%m-%dT%H:%M:%SZ")

    df = pd.DataFrame(
        {
            "business_id": business_ids,
            "tenant_id": tenant_ids,
            "business_name": business_names,
            "industry": industry_arr,
            "business_type": b_types,
            "state": state_arr,
            "city": cities,
            "pincode": pincodes,
            "preferred_language": pref_langs,
            "secondary_language": sec_langs,
            "target_customer": target_customers,
            "average_order_value": aovs,
            "monthly_lead_volume": monthly_lead_vol,
            "monthly_marketing_budget": monthly_budget,
            "business_age_months": age_months,
            "created_at": created_at,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["businesses"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "businesses.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
