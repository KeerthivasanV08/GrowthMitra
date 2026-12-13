"""Fairness & slice parity evaluation across language, region, lead source, and locality."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from ml.common.paths import EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def _slice_metrics(df: pd.DataFrame, group_col: str, min_count: int = 30) -> Dict[str, Any]:
    slices: Dict[str, Any] = {}
    for val, grp in df.groupby(group_col):
        if len(grp) < min_count:
            continue
        y_true = grp["converted"].to_numpy(dtype=int)
        y_prob = grp["conversion_probability"].to_numpy(dtype=float)
        auc = float(roc_auc_score(y_true, y_prob)) if len(np.unique(y_true)) == 2 else None
        hot_rate = float((grp["lead_tier"] == "Hot").mean())
        slices[str(val)] = {
            "count": int(len(grp)),
            "actual_conversion_rate": round(float(y_true.mean()), 4),
            "mean_predicted_prob": round(float(y_prob.mean()), 4),
            "calibration_gap": round(float(abs(y_prob.mean() - y_true.mean())), 4),
            "hot_tier_rate": round(hot_rate, 4),
            "roc_auc": round(auc, 4) if auc is not None else None,
        }
    aucs = [v["roc_auc"] for v in slices.values() if v["roc_auc"] is not None]
    cal_gaps = [v["calibration_gap"] for v in slices.values()]
    return {
        "slices": slices,
        "max_calibration_gap": round(max(cal_gaps), 4) if cal_gaps else None,
        "roc_auc_range": [min(aucs), max(aucs)] if aucs else None,
        "roc_auc_disparity": round(max(aucs) - min(aucs), 4) if aucs else None,
    }


def run_fairness_evaluation() -> Dict[str, Any]:
    feats = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")
    scores = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_scores_output.csv")

    merged = feats[feats["split"] == "test"].merge(
        scores[["lead_id", "conversion_probability", "lead_tier", "confidence_score"]],
        on="lead_id",
        how="inner",
    )

    report = {
        "evaluated_at": utc_now_iso(),
        "test_rows": int(len(merged)),
        "protected_attribute_policy": "No sensitive personal attributes (caste, religion, gender) collected or used in ranking.",
        "by_language": _slice_metrics(merged, "language_group", min_count=30),
        "by_region": _slice_metrics(merged, "business_region", min_count=30),
        "by_source": _slice_metrics(merged, "lead_source", min_count=30),
        "by_locality_top20": _slice_metrics(merged, "locality_group", min_count=35),
    }
    write_json(EVALUATION_REPORTS_DIR / "fairness_evaluation.json", report)
    logger.info(
        "Fairness Evaluation -> Language AUC disparity=%s, Region AUC disparity=%s",
        report["by_language"]["roc_auc_disparity"],
        report["by_region"]["roc_auc_disparity"],
    )
    return report


if __name__ == "__main__":
    run_fairness_evaluation()
