"""Generator for content_market_reference.csv (synthetic reference corpus for novelty scoring)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, INDUSTRIES, LANGUAGES
from ml.data_generation.corpora import INDIA_REGIONS, INDUSTRY_PROFILES

ANGLES = [
    "craftsmanship_heritage",
    "seasonal_utility",
    "quality_verification",
    "local_community_impact",
    "how_to_care",
    "value_bundle",
    "buyer_faq",
    "behind_the_counter",
]

CITIES = [c for reg in INDIA_REGIONS.values() for c in reg["cities"]]

REF_FRAMES = {
    "English": "How {ind} businesses in {city} highlight {prod} benefits using a {angle} approach for {target}.",
    "Hindi": "{city} के {ind} व्यवसाय {target} के लिए {prod} को {angle} शैली में प्रस्तुत करते हैं।",
    "Tamil": "{city} {ind} வணிகங்கள் {target} வாடிக்கையாளர்களுக்கு {prod} சிறப்பை {angle} முறையில் பகிர்கின்றன.",
    "Hinglish": "{city} ke {ind} sellers {target} ke liye {prod} ko {angle} angle se showcase karte hain.",
    "Tanglish": "{city} {ind} shops {target} kaga {prod} pathi {angle} angle la simple ah explain panraanga.",
}


def generate(
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 15,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = num_rows
    idx = np.arange(1, n + 1)
    ref_ids = [f"REF_{i:06d}" for i in idx]

    industries = rng.choice(INDUSTRIES, size=n)
    languages = rng.choice(LANGUAGES, size=n, p=[0.28, 0.20, 0.16, 0.16, 0.20])
    angles = rng.choice(ANGLES, size=n)
    cities = rng.choice(CITIES, size=n)

    texts = np.empty(n, dtype=object)
    for i in range(n):
        ind = industries[i]
        prof = INDUSTRY_PROFILES[ind]
        prods = prof["products"]
        prod = prods[int(rng.integers(0, len(prods)))]
        claim = prof["claims"][int(rng.integers(0, len(prof["claims"])))]
        frame = REF_FRAMES[languages[i]].format(
            ind=ind,
            city=cities[i],
            prod=prod,
            angle=angles[i].replace("_", " "),
            target=prof["target"],
        )
        texts[i] = f"{frame} Key note: {claim}."

    df = pd.DataFrame(
        {
            "reference_id": ref_ids,
            "industry": industries,
            "content_text": texts,
            "language": languages,
            "content_angle": angles,
            "source_type": "synthetic_reference",
            "licence": "CC0-Synthetic-Prototype",
            "source_reference": "growthmitra_synthetic_market_corpus_v1",
            "embedding_version": "emb_v1.0",
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["content_market_reference"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "content_market_reference.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
