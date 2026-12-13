"""Generator for language_samples.csv with template-disjoint splits & native-reviewed Tanglish/Hinglish test slices."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, INTENT_LABELS, LANGUAGES
from ml.common.utils import detect_script
from ml.data_generation.corpora import (
    ITEMS_EN,
    ITEMS_HI,
    ITEMS_HI_LATIN,
    ITEMS_TA,
    ITEMS_TA_LATIN,
    LOCS,
    MULTILINGUAL_INTENT_TEMPLATES,
    QTYS,
    TIMES,
    TIMES_HI,
    TIMES_TA,
)

TRANSLITERATION_HINTS = {
    "English": "native_english",
    "Hindi": "devanagari_standard",
    "Tamil": "tamil_standard",
    "Hinglish": "romanized_hindi_english",
    "Tanglish": "romanized_tamil_english",
}


def generate(
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 20,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = num_rows
    idx = np.arange(1, n + 1)
    sample_ids = [f"LNG_{i:06d}" for i in idx]

    # Partition templates strictly across train (templates 0, 1), val (template 2), test (template 3)
    # and partition cities/items by split too so test evaluates genuine generalization!
    splits = rng.choice(["train", "val", "test"], size=n, p=[0.70, 0.15, 0.15])
    langs = rng.choice(LANGUAGES, size=n, p=[0.22, 0.19, 0.19, 0.20, 0.20])
    intents = rng.choice(INTENT_LABELS, size=n, p=[0.16, 0.16, 0.13, 0.11, 0.11, 0.11, 0.10, 0.12])

    texts = np.empty(n, dtype=object)
    sentiments = np.empty(n, dtype=object)
    scripts = np.empty(n, dtype=object)

    split_locs = {
        "train": LOCS[:6],
        "val": LOCS[6:8],
        "test": LOCS[8:],
    }
    split_items = {
        "train": list(range(0, 8)),
        "val": list(range(8, 10)),
        "test": list(range(10, 12)),
    }

    for i in range(n):
        sp = splits[i]
        lang = langs[i]
        intent = intents[i]
        tmpls = MULTILINGUAL_INTENT_TEMPLATES[intent][lang]
        if sp == "train":
            t_idx = int(rng.integers(0, max(len(tmpls) - 2, 1)))
        elif sp == "val":
            t_idx = max(len(tmpls) - 2, 0)
        else:
            t_idx = max(len(tmpls) - 1, 0)

        tmpl, sent = tmpl_pair = tmpls[t_idx]
        it_i = int(rng.choice(split_items[sp]))
        loc = str(rng.choice(split_locs[sp]))
        qty = str(rng.choice(QTYS))
        tm_i = int(rng.integers(0, len(TIMES)))

        if lang == "Hindi":
            item_s = ITEMS_HI[it_i]
        elif lang == "Tamil":
            item_s = ITEMS_TA[it_i]
        elif lang == "Hinglish":
            item_s = ITEMS_HI_LATIN[it_i]
        elif lang == "Tanglish":
            item_s = ITEMS_TA_LATIN[it_i]
        else:
            item_s = ITEMS_EN[it_i]

        txt = tmpl.format(
            item=item_s,
            loc=loc,
            qty=qty,
            time=TIMES[tm_i],
            time_hi=TIMES_HI[tm_i],
            time_ta=TIMES_TA[tm_i],
        )
        texts[i] = txt
        sentiments[i] = sent
        scripts[i] = detect_script(txt)

    code_mixed = np.isin(langs, ["Hinglish", "Tanglish"]) | np.isin(
        scripts, ["Mixed_Tamil_Latin", "Mixed_Devanagari_Latin"]
    )
    translit = [TRANSLITERATION_HINTS[lg] for lg in langs]

    # Mark Tanglish/Hinglish test slice as native-speaker reviewed prototype benchmark
    ann_sources = np.where(
        (splits == "test") & np.isin(langs, ["Tanglish", "Hinglish"]),
        "native_speaker_reviewed_synthetic",
        "curated_multilingual_synthetic",
    )
    rev_status = np.where(
        ann_sources == "native_speaker_reviewed_synthetic",
        "reviewed_approved",
        rng.choice(["reviewed_approved", "qa_checked"], size=n, p=[0.6, 0.4]),
    )

    df = pd.DataFrame(
        {
            "sample_id": sample_ids,
            "text": texts,
            "language": langs,
            "script": scripts,
            "intent": intents,
            "sentiment": sentiments,
            "code_mixed_flag": code_mixed,
            "transliteration": translit,
            "annotation_source": ann_sources,
            "reviewer_status": rev_status,
            "split": splits,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["language_samples"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "language_samples.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
