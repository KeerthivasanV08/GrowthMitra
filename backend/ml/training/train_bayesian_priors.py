"""Model 1: Hierarchical Bayesian Prior-Transfer Engine (Challenge C1).

Provides Beta-Binomial posterior conversion estimates with industry & region
hierarchical pooling for cold-start MSMEs with limited historical outcomes.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd
from scipy.stats import beta as beta_dist
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def beta_posterior_stats(
    wins: int,
    losses: int,
    alpha_0: float,
    beta_0: float,
) -> Dict[str, Any]:
    post_a = float(alpha_0 + wins)
    post_b = float(beta_0 + losses)
    n_obs = int(wins + losses)
    mean = post_a / (post_a + post_b)
    ci_low, ci_high = beta_dist.ppf([0.025, 0.975], post_a, post_b)
    prior_strength = float(alpha_0 + beta_0)
    prior_contribution = prior_strength / (prior_strength + n_obs)
    if n_obs < 15:
        status = "cold_start_prior_dominated"
    elif n_obs < 60:
        status = "warming_hierarchical_blend"
    else:
        status = "calibrated_data_dominated"

    return {
        "alpha_posterior": round(post_a, 4),
        "beta_posterior": round(post_b, 4),
        "posterior_mean": round(float(mean), 6),
        "credible_interval_95": [round(float(ci_low), 6), round(float(ci_high), 6)],
        "observations": n_obs,
        "wins": int(wins),
        "losses": int(losses),
        "prior_contribution": round(float(prior_contribution), 4),
        "learning_status": status,
    }


def _fit_empirical_beta(rate: float, pseudo_count: float) -> Tuple[float, float]:
    rate = float(np.clip(rate, 0.02, 0.98))
    return round(rate * pseudo_count, 4), round((1.0 - rate) * pseudo_count, 4)


def train_bayesian_priors() -> Dict[str, Any]:
    ensure_directories()
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")
    train_df = df[df["split"] == "train"].copy()
    val_df = df[df["split"] == "val"].copy()
    test_df = df[df["split"] == "test"].copy()

    # Global prototype Beta prior estimated conservatively from training set (strength k=20)
    global_rate = float(train_df["converted"].mean())
    g_alpha, g_beta = _fit_empirical_beta(global_rate, pseudo_count=20.0)

    # Industry-level hierarchical priors (shrinkage toward global prior)
    industry_priors: Dict[str, Any] = {}
    for ind, grp in train_df.groupby("business_industry"):
        w = int((grp["converted"] == 1).sum())
        l = int((grp["converted"] == 0).sum())
        stats = beta_posterior_stats(w, l, g_alpha, g_beta)
        # Store compact prior with pseudo-strength 15 for downstream tenant cold-start transfer
        ind_a, ind_b = _fit_empirical_beta(stats["posterior_mean"], pseudo_count=15.0)
        industry_priors[str(ind)] = {
            "alpha_0": ind_a,
            "beta_0": ind_b,
            **stats,
        }

    # Region-level priors
    region_priors: Dict[str, Any] = {}
    for reg, grp in train_df.groupby("business_region"):
        w = int((grp["converted"] == 1).sum())
        l = int((grp["converted"] == 0).sum())
        stats = beta_posterior_stats(w, l, g_alpha, g_beta)
        reg_a, reg_b = _fit_empirical_beta(stats["posterior_mean"], pseudo_count=12.0)
        region_priors[str(reg)] = {"alpha_0": reg_a, "beta_0": reg_b, **stats}

    # Industry x Region hierarchical priors when cell n >= 30
    cell_priors: Dict[str, Any] = {}
    for (ind, reg), grp in train_df.groupby(["business_industry", "business_region"]):
        if len(grp) < 30:
            continue
        ind_p = industry_priors[str(ind)]
        w = int((grp["converted"] == 1).sum())
        l = int((grp["converted"] == 0).sum())
        stats = beta_posterior_stats(w, l, ind_p["alpha_0"], ind_p["beta_0"])
        cell_a, cell_b = _fit_empirical_beta(stats["posterior_mean"], pseudo_count=10.0)
        cell_priors[f"{ind}||{reg}"] = {"alpha_0": cell_a, "beta_0": cell_b, **stats}

    # Tenant-level posteriors observed in training data
    tenant_posteriors: Dict[str, Any] = {}
    for tid, grp in train_df.groupby("tenant_id"):
        ind = str(grp["business_industry"].iloc[0])
        reg = str(grp["business_region"].iloc[0])
        base = cell_priors.get(f"{ind}||{reg}", industry_priors.get(ind, {"alpha_0": g_alpha, "beta_0": g_beta}))
        w = int((grp["converted"] == 1).sum())
        l = int((grp["converted"] == 0).sum())
        tenant_posteriors[str(tid)] = beta_posterior_stats(w, l, base["alpha_0"], base["beta_0"])

    def _predict_probs(eval_df: pd.DataFrame) -> np.ndarray:
        probs = np.empty(len(eval_df), dtype=float)
        for i, row in enumerate(eval_df.itertuples(index=False)):
            tid = str(row.tenant_id)
            if tid in tenant_posteriors:
                probs[i] = tenant_posteriors[tid]["posterior_mean"]
            else:
                key = f"{row.business_industry}||{row.business_region}"
                if key in cell_priors:
                    probs[i] = cell_priors[key]["posterior_mean"]
                elif str(row.business_industry) in industry_priors:
                    probs[i] = industry_priors[str(row.business_industry)]["posterior_mean"]
                else:
                    probs[i] = global_rate
        return probs

    val_probs = _predict_probs(val_df)
    test_probs = _predict_probs(test_df)

    eval_report = {
        "evaluated_at": utc_now_iso(),
        "prior_provenance": "prototype_synthetic_priors_from_train_split",
        "disclaimer": "Prototype priors derived from synthetic MSME training split; not real-world empirical market benchmarks.",
        "validation": {
            "n": int(len(val_df)),
            "roc_auc": round(float(roc_auc_score(val_df["converted"], val_probs)), 4),
            "pr_auc": round(float(average_precision_score(val_df["converted"], val_probs)), 4),
            "brier_score": round(float(brier_score_loss(val_df["converted"], val_probs)), 4),
        },
        "test": {
            "n": int(len(test_df)),
            "roc_auc": round(float(roc_auc_score(test_df["converted"], test_probs)), 4),
            "pr_auc": round(float(average_precision_score(test_df["converted"], test_probs)), 4),
            "brier_score": round(float(brier_score_loss(test_df["converted"], test_probs)), 4),
        },
    }

    priors_payload = {
        "model_version": CONFIG.model_version,
        "dataset_version": CONFIG.dataset_version,
        "prior_type": "prototype_hierarchical_beta_binomial",
        "global_prior": {"alpha_0": g_alpha, "beta_0": g_beta, "empirical_rate": round(global_rate, 6)},
        "industry_priors": industry_priors,
        "region_priors": region_priors,
        "industry_region_priors": cell_priors,
        "tenant_posteriors_count": len(tenant_posteriors),
        "tenant_posteriors": tenant_posteriors,
    }
    metadata_payload = {
        "model_name": "hierarchical_bayesian_prior_transfer",
        "version": CONFIG.model_version,
        "algorithm": "Hierarchical Beta-Binomial Conjugate Prior Transfer",
        "dataset_version": CONFIG.dataset_version,
        "feature_version": CONFIG.feature_version,
        "training_timestamp": utc_now_iso(),
        "assumptions": [
            "Prototype priors estimated on synthetic train split with configurable pseudo-counts (global=20, industry=15, region=12, cell=10).",
            "Does not assert real-world industry conversion rates.",
        ],
        "target": "converted",
        "evaluation_metrics": eval_report["test"],
        "limitations": [
            "Cold-start estimates rely on aggregate industry/region priors until >=15 confirmed tenant outcomes are observed.",
        ],
    }

    art_dir = ARTIFACT_DOMAINS["lead_scoring"]
    write_json(art_dir / "bayesian_priors.json", priors_payload)
    write_json(art_dir / "prior_metadata.json", metadata_payload)
    write_json(art_dir / "prior_evaluation.json", eval_report)
    register_model(
        "bayesian_prior_transfer",
        {**metadata_payload, "artifact_path": str(art_dir / "bayesian_priors.json")},
    )
    logger.info(
        "Trained Bayesian Prior-Transfer Engine (Test ROC-AUC=%.4f, PR-AUC=%.4f, Brier=%.4f)",
        eval_report["test"]["roc_auc"],
        eval_report["test"]["pr_auc"],
        eval_report["test"]["brier_score"],
    )
    return eval_report


if __name__ == "__main__":
    train_bayesian_priors()
