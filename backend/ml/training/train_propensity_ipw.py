"""Model 5: Treatment-Bias Correction via Stabilized Inverse Propensity Weighting (Challenge C2)."""

from __future__ import annotations

from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)

PROPENSITY_CAT_COLS = ["business_industry", "business_region", "lead_source", "language_group"]
PROPENSITY_NUM_COLS = ["lead_budget", "product_fit", "source_quality", "purchase_history"]


def _standardized_mean_diff(x: np.ndarray, t: np.ndarray, w: np.ndarray | None = None) -> float:
    t1 = t == 1
    t0 = t == 0
    if w is None:
        m1, m0 = x[t1].mean(), x[t0].mean()
        v1, v0 = x[t1].var(), x[t0].var()
    else:
        w1, w0 = w[t1], w[t0]
        m1 = np.average(x[t1], weights=w1)
        m0 = np.average(x[t0], weights=w0)
        v1 = np.average((x[t1] - m1) ** 2, weights=w1)
        v0 = np.average((x[t0] - m0) ** 2, weights=w0)
    pooled_sd = np.sqrt(max(0.5 * (v1 + v0), 1e-8))
    return float(abs(m1 - m0) / pooled_sd)


def train_propensity_ipw() -> Dict[str, Any]:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")

    X = df[PROPENSITY_CAT_COLS + PROPENSITY_NUM_COLS].copy()
    T = df["contacted_flag"].to_numpy(dtype=int)

    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), PROPENSITY_NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"), PROPENSITY_CAT_COLS),
        ]
    )
    pipe = Pipeline(
        [
            ("prep", pre),
            ("clf", LogisticRegression(max_iter=500, random_state=CONFIG.seed)),
        ]
    )
    pipe.fit(X, T)
    e_x = np.clip(pipe.predict_proba(X)[:, 1], 0.02, 0.98)

    p_treat = float(T.mean())
    raw_w = np.where(T == 1, 1.0 / e_x, 1.0 / (1.0 - e_x))
    stab_w = np.where(T == 1, p_treat / e_x, (1.0 - p_treat) / (1.0 - e_x))
    # Cap stabilized weights at 10.0 to avoid extreme variance
    capped_w = np.clip(stab_w, 0.1, 10.0)

    ess = float((capped_w.sum() ** 2) / np.sum(capped_w ** 2))
    positivity_violations = int(((e_x < 0.05) | (e_x > 0.95)).sum())
    extreme_weights = int((stab_w > 10.0).sum())

    # Covariate balance before and after IPW across numeric covariates
    balance: Dict[str, Any] = {}
    for col in PROPENSITY_NUM_COLS:
        vals = pd.to_numeric(df[col], errors="coerce").fillna(0.0).to_numpy(dtype=float)
        smd_before = _standardized_mean_diff(vals, T, None)
        smd_after = _standardized_mean_diff(vals, T, capped_w)
        balance[col] = {
            "smd_before": round(smd_before, 4),
            "smd_after": round(smd_after, 4),
            "balanced_after_ipw": smd_after < 0.10,
        }

    art_dir = ARTIFACT_DOMAINS["lead_scoring"]
    joblib.dump(pipe, art_dir / "propensity_model.pkl")

    weighting_report = {
        "generated_at": utc_now_iso(),
        "total_records": int(len(df)),
        "treated_contacted_rate": round(p_treat, 4),
        "propensity_roc_auc": round(float(roc_auc_score(T, e_x)), 4),
        "propensity_range": [round(float(e_x.min()), 4), round(float(e_x.max()), 4)],
        "overlap_positivity_violations_lt5pct_gt95pct": positivity_violations,
        "extreme_stabilized_weights_gt10": extreme_weights,
        "effective_sample_size": round(ess, 1),
        "ess_ratio": round(ess / max(len(df), 1), 4),
        "stabilized_weight_summary": {
            "min": round(float(capped_w.min()), 4),
            "median": round(float(np.median(capped_w)), 4),
            "max": round(float(capped_w.max()), 4),
        },
        "caveat": "IPW reduces observed selection bias under ignorability; unobserved confounders remain possible without owner-approved exploration samples.",
    }
    balance_report = {
        "generated_at": utc_now_iso(),
        "covariate_balance_smd": balance,
        "all_numeric_balanced_lt_0_1": all(v["balanced_after_ipw"] for v in balance.values()),
    }

    write_json(art_dir / "weighting_report.json", weighting_report)
    write_json(art_dir / "balance_report.json", balance_report)
    register_model(
        "treatment_bias_ipw",
        {
            "model_name": "treatment_bias_ipw_propensity",
            "version": CONFIG.model_version,
            "algorithm": "LogisticRegression Propensity + Stabilized Capped IPW",
            "training_timestamp": utc_now_iso(),
            "artifact_path": str(art_dir / "propensity_model.pkl"),
            "evaluation_metrics": {
                "propensity_roc_auc": weighting_report["propensity_roc_auc"],
                "ess_ratio": weighting_report["ess_ratio"],
                "all_numeric_balanced": balance_report["all_numeric_balanced_lt_0_1"],
            },
        },
    )
    logger.info(
        "Trained IPW Propensity Model (AUC=%.4f, ESS=%.0f/%.0f, Balanced=%s)",
        weighting_report["propensity_roc_auc"],
        ess,
        len(df),
        balance_report["all_numeric_balanced_lt_0_1"],
    )
    return {"weighting_report": weighting_report, "balance_report": balance_report}


if __name__ == "__main__":
    train_propensity_ipw()
