"""Generator for social_calendar.csv combining authentic Indian festivals & clearly labeled synthetic local MSME events."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import CONTENT_PILLARS, DATASET_SCHEMAS, INDUSTRIES, LANGUAGES
from ml.data_generation.corpora import INDIA_REGIONS, OFFICIAL_INDIAN_FESTIVALS_2025_2026

SYNTHETIC_EVENT_TEMPLATES = [
    "Weekend Local Craft & Pop-Up Showcase",
    "Neighborhood MSME Appreciation Day",
    "Monthly Customer Loyalty & Referral Week",
    "Seasonal Stock Refresh & Care Workshop",
    "Smart Buyer Education Live Session",
    "Local Chamber Small-Business Fair",
    "Back-to-Campus Community Market",
    "Monsoon Readiness Checkup Camp",
    "Wedding & Festive Pre-Booking Drive",
    "Artisan Behind-the-Scenes Open House",
]


def generate(
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 16,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = num_rows
    states = list(INDIA_REGIONS.keys())

    records = []
    # First include authentic official Indian festivals across states/languages
    idx_counter = 1
    for name, dt_str, ev_type, region, st, rel, pillar, lang in OFFICIAL_INDIAN_FESTIVALS_2025_2026:
        records.append(
            {
                "calendar_id": f"CAL_{idx_counter:06d}",
                "event_name": name,
                "event_date": dt_str,
                "event_type": ev_type,
                "region": region,
                "state": st,
                "business_relevance": rel,
                "recommended_content_pillar": pillar,
                "language": lang,
                "source_reference": "official_indian_calendar_2026",
                "data_source": "curated_public_calendar",
                "record_version": CONFIG.record_version,
            }
        )
        idx_counter += 1

    # Generate remaining clearly labeled synthetic local MSME calendar events
    rem = max(n - len(records), 0)
    if rem > 0:
        st_arr = rng.choice(states, size=rem)
        ind_arr = rng.choice(INDUSTRIES, size=rem)
        tmpl_arr = rng.choice(SYNTHETIC_EVENT_TEMPLATES, size=rem)
        pillars = rng.choice(CONTENT_PILLARS, size=rem, p=[0.25, 0.22, 0.15, 0.23, 0.15])
        langs = rng.choice(LANGUAGES, size=rem)
        rel_arr = np.round(rng.uniform(0.45, 0.92, size=rem), 2)

        base_dt = pd.Timestamp("2026-01-01")
        dates = (base_dt + pd.to_timedelta(rng.integers(0, 365, size=rem), unit="D")).strftime("%Y-%m-%d")

        cities = np.empty(rem, dtype=object)
        for st in states:
            m = st_arr == st
            if m.any():
                cities[m] = rng.choice(INDIA_REGIONS[st]["cities"], size=int(m.sum()))

        for i in range(rem):
            records.append(
                {
                    "calendar_id": f"CAL_{idx_counter:06d}",
                    "event_name": f"[Synthetic] {cities[i]} {ind_arr[i]} {tmpl_arr[i]}",
                    "event_date": dates[i],
                    "event_type": "synthetic_local_msme_event",
                    "region": cities[i],
                    "state": st_arr[i],
                    "business_relevance": float(rel_arr[i]),
                    "recommended_content_pillar": pillars[i],
                    "language": langs[i],
                    "source_reference": "synthetic_local_msme_calendar_generator",
                    "data_source": "synthetic",
                    "record_version": CONFIG.record_version,
                }
            )
            idx_counter += 1

    df = pd.DataFrame(records)
    return df[DATASET_SCHEMAS["social_calendar"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "social_calendar.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
