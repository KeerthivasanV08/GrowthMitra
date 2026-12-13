"""Model 7: Multilingual & Code-Mixed Sentiment Classification (Challenges C3 & C5)."""

from __future__ import annotations

from typing import Any, Dict

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.pipeline import FeatureUnion, Pipeline

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def train_sentiment_classifier() -> Dict[str, Any]:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DOMAINS["language"] / "language_clean.csv")

    train_df = df[df["split"] == "train"].copy()
    val_df = df[df["split"] == "val"].copy()
    test_df = df[df["split"] == "test"].copy()

    X_train = train_df["normalized_text"].astype(str) + " [LANG=" + train_df["language"].astype(str) + "]"
    y_train = train_df["sentiment"].astype(str)
    X_val = val_df["normalized_text"].astype(str) + " [LANG=" + val_df["language"].astype(str) + "]"
    y_val = val_df["sentiment"].astype(str)
    X_test = test_df["normalized_text"].astype(str) + " [LANG=" + test_df["language"].astype(str) + "]"
    y_test = test_df["sentiment"].astype(str)

    pipe = Pipeline(
        [
            (
                "features",
                FeatureUnion(
                    [
                        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
                        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True)),
                    ]
                ),
            ),
            ("clf", LogisticRegression(max_iter=600, C=1.5, class_weight="balanced", random_state=CONFIG.seed)),
        ]
    )
    pipe.fit(X_train, y_train)

    val_pred = pipe.predict(X_val)
    test_pred = pipe.predict(X_test)
    labels = sorted(y_train.unique().tolist())

    val_f1 = round(float(f1_score(y_val, val_pred, average="macro")), 4)
    test_f1 = round(float(f1_score(y_test, test_pred, average="macro")), 4)
    cls_rep = classification_report(y_test, test_pred, labels=labels, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_test, test_pred, labels=labels).tolist()

    per_lang_f1 = {}
    for lang, grp in test_df.groupby("language"):
        preds = pipe.predict(X_test.loc[grp.index])
        per_lang_f1[str(lang)] = round(float(f1_score(grp["sentiment"].astype(str), preds, average="macro", zero_division=0)), 4)

    # Error analysis samples (up to 10 misclassifications)
    mismatches = test_df[test_pred != y_test].head(10)
    error_examples = [
        {
            "sample_id": row["sample_id"],
            "language": row["language"],
            "text": row["text"],
            "true_sentiment": row["sentiment"],
            "predicted_sentiment": str(pipe.predict([row["normalized_text"] + f" [LANG={row['language']}]"])[0]),
        }
        for _, row in mismatches.iterrows()
    ]

    art_dir = ARTIFACT_DOMAINS["followup"]
    joblib.dump(pipe, art_dir / "sentiment_classifier.pkl")

    eval_report = {
        "evaluated_at": utc_now_iso(),
        "labels": labels,
        "val_macro_f1": val_f1,
        "test_macro_f1": test_f1,
        "per_language_macro_f1": per_lang_f1,
        "per_class_metrics": {k: v for k, v in cls_rep.items() if k in labels},
        "confusion_matrix": cm,
        "error_analysis_samples": error_examples,
    }
    metadata = {
        "model_name": "multilingual_sentiment_classifier",
        "version": CONFIG.model_version,
        "algorithm": "Word+Char TF-IDF + LogisticRegression",
        "dataset_version": CONFIG.dataset_version,
        "training_timestamp": utc_now_iso(),
        "target": "sentiment",
        "classes": labels,
        "evaluation_metrics": {"val_macro_f1": val_f1, "test_macro_f1": test_f1, "per_language_macro_f1": per_lang_f1},
        "artifact_path": str(art_dir / "sentiment_classifier.pkl"),
        "limitations": [
            "Sarcasm or implicit polite deferral in Tamil/Hindi code-mixed text may require contextual transformer fine-tuning.",
        ],
    }

    write_json(EVALUATION_REPORTS_DIR / "sentiment_evaluation.json", eval_report)
    register_model("sentiment_classifier", metadata)
    logger.info("Trained Sentiment Classifier (Val Macro-F1=%.4f, Test Macro-F1=%.4f)", val_f1, test_f1)
    return eval_report


if __name__ == "__main__":
    train_sentiment_classifier()
