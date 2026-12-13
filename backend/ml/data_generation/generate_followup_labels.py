"""Generator for followup_labels.csv aligned with conversations.csv context."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS


def _infer_intent_from_text(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["unsubscribe", "stop", "opt out", "हटा दें", "बंद करें", "நிறுத்த", "நீக்கவும்", "band karo", "anuppadheenga"]):
        return "unsubscribe"
    if any(k in t for k in ["next month", "busy", "hold", "10 days", "अगले महीने", "व्यस्त", "அடுத்த மாதம்", "பிஸியாக", "kalichu", "baad", "gap vidunga"]):
        return "defer"
    if any(k in t for k in ["confirm", "upi", "book", "invoice", "पक्का", "बुक", "உறுதி", "பில்", "pannanum", "pay panren"]):
        return "purchase_intent"
    if any(k in t for k in ["appointment", "slot", "visit", "अपॉइंटमेंट", "स्लॉट", "அப்பாயின்ட்மென்ட்", "நேரம்", "paaka"]):
        return "appointment"
    if any(k in t for k in ["delayed", "damaged", "warranty", "gst number", "लेट", "खराब", "தாமத", "சேத", "issue", "replacement"]):
        return "support"
    if any(k in t for k in ["price", "cost", "quotation", "rate", "discount", "कीमत", "रेट", "விலை", "evlo", "dhana"]):
        return "price_enquiry"
    if any(k in t for k in ["timings", "sunday", "address", "location", "thanks", "धन्यवाद", "நன்றி", "timing"]):
        return "general_information"
    return "product_enquiry"


def generate(
    conversations_df: Optional[pd.DataFrame] = None,
    num_rows: int = CONFIG.default_synthetic_rows,
    seed: int = CONFIG.seed + 12,
) -> pd.DataFrame:
    if conversations_df is None:
        conversations_df = pd.read_csv(RAW_SYNTHETIC_DIR / "conversations.csv")

    rng = np.random.default_rng(seed)
    c_src = conversations_df.iloc[:num_rows].copy() if len(conversations_df) >= num_rows else conversations_df.copy()
    n = len(c_src)

    idx = np.arange(1, n + 1)
    label_ids = [f"FLB_{i:06d}" for i in idx]

    texts = c_src["message_text"].astype(str).to_numpy()
    delays = c_src["reply_delay_seconds"].to_numpy(dtype=float)

    intents = np.array([_infer_intent_from_text(t) for t in texts], dtype=object)

    fatigue_labels = np.empty(n, dtype=object)
    disengagement = np.zeros(n, dtype=bool)
    actions = np.empty(n, dtype=object)

    for i in range(n):
        intent = intents[i]
        d = delays[i]
        if intent == "unsubscribe":
            fatigue_labels[i] = "high"
            disengagement[i] = True
            actions[i] = "stop"
        elif intent == "defer" or d > 65000:
            fatigue_labels[i] = "high" if d > 86400 else "medium"
            disengagement[i] = True
            actions[i] = "pause" if d > 86400 else "value_only"
        elif d > 25000:
            fatigue_labels[i] = "medium"
            disengagement[i] = bool(rng.random() < 0.25)
            actions[i] = "slow_down" if not disengagement[i] else "value_only"
        else:
            fatigue_labels[i] = "low"
            disengagement[i] = False
            actions[i] = "continue"

    reviewers = rng.choice(["annotator_ta_01", "annotator_hi_02", "annotator_en_03", "qa_lead_04"], size=n)
    ann_sources = rng.choice(["human_qa_reviewed", "rule_verified_synthetic"], size=n, p=[0.45, 0.55])

    df = pd.DataFrame(
        {
            "label_id": label_ids,
            "message_id": c_src["message_id"].to_numpy(),
            "fatigue_label": fatigue_labels,
            "disengagement_label": disengagement,
            "intent_label": intents,
            "recommended_action": actions,
            "reviewer": reviewers,
            "annotation_source": ann_sources,
            "data_source": "synthetic",
            "record_version": CONFIG.record_version,
        }
    )
    return df[DATASET_SCHEMAS["followup_labels"].columns]


if __name__ == "__main__":
    ensure_directories()
    out_df = generate()
    out_path = RAW_SYNTHETIC_DIR / "followup_labels.csv"
    out_df.to_csv(out_path, index=False)
    print(f"Generated {len(out_df)} rows -> {out_path}")
