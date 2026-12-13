"""Model 2: LightGBM Lead Conversion Prediction with Calibration, SHAP & Baseline Comparisons (Challenge C1)."""

from __future__ import annotations

from typing import Any, Dict, List

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
import shap
from sklearn.calibration import calibration_curve
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.preprocessing import OrdinalEncoder

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, read_json, utc_now_iso, write_json
from ml.feature_engineering.build_lead_features import REQUIRED_INPUT_FEATURES

logger = get_logger(__name__)

CATEGORICAL_COLS = [
    "business_industry",
    "business_region",
    "lead_source",
    "locality_group",
    "language_group",
]
NUMERIC_COLS = [c for c in REQUIRED_INPUT_FEATURES if c not in CATEGORICAL_COLS]


def _precision_recall_at_k(y_true: np.ndarray, y_prob: np.ndarray, frac: float) -> Dict[str, float]:
    k = max(1, int(len(y_true) * frac))
    order = np.argsort(-y_prob)[:k]
    hits = int(y_true[order].sum())
    total_pos = max(int(y_true.sum()), 1)
    return {
        f"precision_at_{int(frac*100)}pct": round(hits / k, 4),
        f"recall_at_{int(frac*100)}pct": round(hits / total_pos, 4),
    }


def _rules_only_baseline(df: pd.DataFrame) -> np.ndarray:
    """Transparent heuristic baseline combining budget fit, high-intent events, and source quality."""
    score = (
        0.30 * df["product_fit"].to_numpy(dtype=float)
        + 0.25 * df["source_quality"].to_numpy(dtype=float)
        + 0.15 * np.minimum(1.0, df["quotation_request_count"].to_numpy(dtype=float) / 2.0)
        + 0.15 * np.minimum(1.0, df["price_request_count"].to_numpy(dtype=float) / 2.0)
        + 0.15 * df["reply_rate"].to_numpy(dtype=float)
    )
    return np.clip(score, 0.01, 0.99)


def _compute_metrics(y_true: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
    roc = float(roc_auc_score(y_true, y_prob))
    pr = float(average_precision_score(y_true, y_prob))
    brier = float(brier_score_loss(y_true, y_prob))
    base_rate = max(float(y_true.mean()), 1e-6)
    p10 = _precision_recall_at_k(y_true, y_prob, 0.10)
    p20 = _precision_recall_at_k(y_true, y_prob, 0.20)
    top_decile_lift = round(p10["precision_at_10pct"] / base_rate, 4)

    y_pred = (y_prob >= 0.5).astype(int)
    cm = confusion_matrix(y_true, y_pred).tolist()
    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=8, strategy="quantile")

    return {
        "roc_auc": round(roc, 4),
        "pr_auc": round(pr, 4),
        "brier_score": round(brier, 4),
        **p10,
        **p20,
        "top_decile_lift": top_decile_lift,
        "confusion_matrix_at_0_5": cm,
        "calibration_curve": {
            "fraction_of_positives": [round(float(x), 4) for x in prob_true],
            "mean_predicted_value": [round(float(x), 4) for x in prob_pred],
        },
    }


def train_lead_scoring_model() -> Dict[str, Any]:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")

    train_df = df[df["split"] == "train"].copy()
    val_df = df[df["split"] == "val"].copy()
    test_df = df[df["split"] == "test"].copy()

    encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    encoder.fit(train_df[CATEGORICAL_COLS].astype(str))

    def _transform(sub: pd.DataFrame) -> pd.DataFrame:
        x_cat = pd.DataFrame(
            encoder.transform(sub[CATEGORICAL_COLS].astype(str)),
            columns=CATEGORICAL_COLS,
            index=sub.index,
        )
        x_num = sub[NUMERIC_COLS].apply(pd.to_numeric, errors="coerce").fillna(0.0)
        return pd.concat([x_num, x_cat], axis=1)[REQUIRED_INPUT_FEATURES]

    X_train, y_train = _transform(train_df), train_df["converted"].to_numpy(dtype=int)
    X_val, y_val = _transform(val_df), val_df["converted"].to_numpy(dtype=int)
    X_test, y_test = _transform(test_df), test_df["converted"].to_numpy(dtype=int)

    pos_rate = float(y_train.mean())
    scale_pos_weight = (1.0 - pos_rate) / max(pos_rate, 1e-4)

    # Validation hyperparameter search across 2 compact configurations
    candidates = [
        {"num_leaves": 31, "learning_rate": 0.05, "min_child_samples": 40, "subsample": 0.85, "colsample_bytree": 0.85},
        {"num_leaves": 63, "learning_rate": 0.03, "min_child_samples": 60, "subsample": 0.80, "colsample_bytree": 0.80},
    ]
    best_model = None
    best_val_pr = -1.0
    best_params: Dict[str, Any] = {}

    for params in candidates:
        clf = lgb.LGBMClassifier(
            objective="binary",
            n_estimators=400,
            random_state=CONFIG.seed,
            n_jobs=-1,
            scale_pos_weight=scale_pos_weight,
            verbose=-1,
            **params,
        )
        clf.fit(
            X_train,
            y_train,
            eval_set=[(X_val, y_val)],
            eval_metric="binary_logloss",
            callbacks=[lgb.early_stopping(30, verbose=False)],
        )
        val_raw = clf.predict_proba(X_val)[:, 1]
        val_pr = float(average_precision_score(y_val, val_raw))
        if val_pr > best_val_pr:
            best_val_pr = val_pr
            best_model = clf
            best_params = params

    assert best_model is not None

    # Isotonic probability calibration on validation set (corrects scale_pos_weight shift)
    val_raw_probs = best_model.predict_proba(X_val)[:, 1]
    calibrator = IsotonicRegression(out_of_bounds="clip")
    calibrator.fit(val_raw_probs, y_val)

    test_raw_probs = best_model.predict_proba(X_test)[:, 1]
    test_cal_probs = calibrator.predict(test_raw_probs)

    # SHAP feature importance on test sample (up to 1500 rows for speed)
    shap_sample = X_test.iloc[: min(1500, len(X_test))]
    explainer = shap.TreeExplainer(best_model)
    shap_vals = explainer.shap_values(shap_sample)
    if isinstance(shap_vals, list):
        shap_arr = np.abs(shap_vals[1]).mean(axis=0)
    else:
        shap_arr = np.abs(shap_vals).mean(axis=0)

    imp_df = pd.DataFrame(
        {
            "feature": REQUIRED_INPUT_FEATURES,
            "lgbm_gain_importance": best_model.booster_.feature_importance(importance_type="gain"),
            "lgbm_split_importance": best_model.booster_.feature_importance(importance_type="split"),
            "mean_abs_shap": np.round(shap_arr, 6),
        }
    ).sort_values("mean_abs_shap", ascending=False)

    # Baseline comparisons on identical test split
    rules_probs = _rules_only_baseline(test_df)
    bayesian_eval = read_json(ARTIFACT_DOMAINS["lead_scoring"] / "prior_evaluation.json", default={})
    priors_data = read_json(ARTIFACT_DOMAINS["lead_scoring"] / "bayesian_priors.json", default={})
    ind_priors = priors_data.get("industry_priors", {})
    global_rate = priors_data.get("global_prior", {}).get("empirical_rate", pos_rate)
    prior_probs = np.array(
        [ind_priors.get(str(ind), {}).get("posterior_mean", global_rate) for ind in test_df["business_industry"]],
        dtype=float,
    )

    lgbm_metrics = _compute_metrics(y_test, test_cal_probs)
    rules_metrics = _compute_metrics(y_test, rules_probs)
    prior_metrics = _compute_metrics(y_test, prior_probs)

    art_dir = ARTIFACT_DOMAINS["lead_scoring"]
    joblib.dump(best_model, art_dir / "lightgbm_model.pkl")
    joblib.dump(encoder, art_dir / "feature_encoder.pkl")
    joblib.dump(calibrator, art_dir / "calibration_model.pkl")
    imp_df.to_csv(art_dir / "feature_importance.csv", index=False)

    comparison = {
        "evaluated_at": utc_now_iso(),
        "test_rows": int(len(test_df)),
        "test_positive_rate": round(float(y_test.mean()), 4),
        "models": {
            "industry_prior_baseline": prior_metrics,
            "rules_only_baseline": rules_metrics,
            "lightgbm_calibrated": lgbm_metrics,
        },
        "hierarchical_bayesian_test": bayesian_eval.get("test", {}),
    }

    metadata = {
        "model_name": "lightgbm_lead_conversion",
        "version": CONFIG.model_version,
        "algorithm": "LightGBM Binary Classifier + Isotonic Calibration",
        "dataset_version": CONFIG.dataset_version,
        "feature_version": CONFIG.feature_version,
        "training_timestamp": utc_now_iso(),
        "best_hyperparameters": best_params,
        "input_schema": REQUIRED_INPUT_FEATURES,
        "target": "converted",
        "evaluation_metrics": lgbm_metrics,
        "artifact_path": str(art_dir / "lightgbm_model.pkl"),
        "top_5_features_by_shap": imp_df.head(5)["feature"].tolist(),
        "limitations": [
            "Trained on synthetic MSME lead conversion trajectories; requires local calibration on live tenant outcomes.",
            "Pending outcomes are excluded from binary training.",
        ],
    }

    write_json(art_dir / "model_metadata.json", metadata)
    write_json(EVALUATION_REPORTS_DIR / "lead_scoring_evaluation.json", comparison)
    register_model("lightgbm_lead_conversion", metadata)

    logger.info(
        "Trained LightGBM Lead Scoring -> Test ROC-AUC=%.4f, PR-AUC=%.4f, Brier=%.4f, TopDecileLift=%.2fx",
        lgbm_metrics["roc_auc"],
        lgbm_metrics["pr_auc"],
        lgbm_metrics["brier_score"],
        lgbm_metrics["top_decile_lift"],
    )
    return comparison


if __name__ == "__main__":
    train_lead_scoring_model()
