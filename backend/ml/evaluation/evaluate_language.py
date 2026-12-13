"""Evaluation runner for Language, Intent, Sentiment, and Tanglish/Hinglish code-mixed processing."""

from __future__ import annotations

from typing import Any, Dict

import joblib
import pandas as pd
from sklearn.metrics import f1_score

from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS
from ml.common.utils import read_json, utc_now_iso, write_json
from ml.inference.language_pipeline import normalize_code_mixed_text


def run_evaluation() -> Dict[str, Any]:
    df = pd.read_csv(PROCESSED_DOMAINS["language"] / "language_clean.csv")
    test_df = df[df["split"] == "test"].copy()

    intent_model = joblib.load(ARTIFACT_DOMAINS["followup"] / "intent_classifier.pkl")
    sent_model = joblib.load(ARTIFACT_DOMAINS["followup"] / "sentiment_classifier.pkl")

    X_test = test_df["normalized_text"].astype(str) + " [LANG=" + test_df["language"].astype(str) + "]"
    intent_preds = intent_model.predict(X_test)
    sent_preds = sent_model.predict(X_test)

    tanglish_test = test_df[test_df["language"] == "Tanglish"]
    tanglish_intent_f1 = round(
        float(f1_score(tanglish_test["intent"], intent_model.predict(X_test.loc[tanglish_test.index]), average="macro", zero_division=0)),
        4,
    )

    sample_norm = normalize_code_mixed_text("Sir silk saree price evlo varum? Discount irukka?")
    summary = {
        "evaluated_at": utc_now_iso(),
        "test_rows": int(len(test_df)),
        "intent_macro_f1": round(float(f1_score(test_df["intent"], intent_preds, average="macro")), 4),
        "sentiment_macro_f1": round(float(f1_score(test_df["sentiment"], sent_preds, average="macro")), 4),
        "tanglish_independent_test_rows": int(len(tanglish_test)),
        "tanglish_intent_macro_f1": tanglish_intent_f1,
        "code_mixed_normalization_probe": sample_norm,
        "intent_report": read_json(EVALUATION_REPORTS_DIR / "intent_evaluation.json", default={}),
        "sentiment_report": read_json(EVALUATION_REPORTS_DIR / "sentiment_evaluation.json", default={}),
    }
    write_json(EVALUATION_REPORTS_DIR / "language_full_evaluation.json", summary)
    return summary


if __name__ == "__main__":
    run_evaluation()
