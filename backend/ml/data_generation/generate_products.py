"""Generator for products.csv linked to businesses.csv."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, INDUSTRIES
from ml.data_generation.corpora import INDUSTRY_PROFILES


def generate(
    businesses_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 1,
) -> pd.DataFrame:
    if businesses_df is None:
        businesses_df = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")

    rng = np.random.default_rng(seed)
    n = num_rows
    b_indices = rng.integers(0, len(businesses_df), size=n)
    b_sample = businesses_df.iloc[b_indices].reset_index(drop=True)

    idx = np.arange(1, n + 1)
    product_ids = [f"PRD_{i:06d}" for i in idx]

    industries = b_sample["industry"].to_numpy()
    langs = b_sample["preferred_language"].to_numpy()
    aovs = b_sample["average_order_value"].to_numpy()

    product_names = np.empty(n, dtype=object)
    descriptions = np.empty(n, dtype=object)
    approved_claims = np.empty(n, dtype=object)
    prohibited_claims = np.empty(n, dtype=object)

    variants = ["Classic", "Premium", "Festive", "Starter", "Pro", "Value", "Artisan", "Signature"]
    var_arr = rng.choice(variants, size=n)

    for ind in INDUSTRIES:
        mask = industries == ind
        cnt = int(mask.sum())
        if cnt == 0:
            continue
        prof = INDUSTRY_PROFILES[ind]
        base_prods = rng.choice(prof["products"], size=cnt)
        v_sub = var_arr[mask]
        product_names[mask] = [f"{v} {p}" for v, p in zip(v_sub, base_prods)]
        descriptions[mask] = [
            f"{v} {p} curated for {prof['target']} under {ind} catalogue standards."
            for v, p in zip(v_sub, base_prods)
        ]
        approved_claims[mask] = rng.choice(prof["claims"], size=cnt)
        prohibited_claims[mask] = rng.choice(prof["prohibited"], size=cnt)

    prices = np.round(np.clip(aovs * rng.uniform(0.55, 1.45, size=n), 150.0, 75000.0), 2)
    discount_allowed = rng.random(n) < 0.72
    max_disc = np.where(discount_allowed, np.round(rng.uniform(5.0, 25.0, size=n), 1), 0.0)
    min_margin = np.round(rng.uniform(12.0, 42.0, size=n), 1)
    stock = rng.integers(0, 350, size=n)
    active = (stock > 0) | (rng.random(n) < 0.15)

    b_created = pd.to_datetime(b_sample["created_at"])
    created_at = (b_created + pd.to_timedelta(rng.integers(0, 30 * 86400, size=n), unit="s")).dt.strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    df = pd.DataFrame(
        {
            "product_id": product_ids,
            "tenant_id": b_sample["tenant_id"].to_numpy(),
            "product_name": product_names,
            "category": industries,
            "description": descriptions,
            "price": prices,
            "discount_allowed": discount_allowed,
            "maximum_discount_percentage": max_disc,
            "minimum_margin": min_margin,
            "available_stock": stock,
            "approved_claims": approved_claims,
            "prohibited_claims": prohibited_claims,
            "product_language": langs,
            "active": active,
            "created_at": created_at,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["products"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "products.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
