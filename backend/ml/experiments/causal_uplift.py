"""Model 14: Lightweight Causal Uplift & Offline-to-Online Attribution Analytics (Challenge C7)."""

from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd
from scipy.stats import norm

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR, PROCESSED_DOMAINS, RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def _newcombe_wilson_diff_ci(k_t: int, n_t: int, k_c: int, n_c: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson-Newcombe score interval for difference of two proportions (safe for small samples/low counts)."""
    def _wilson(k: int, n: int) -> tuple[float, float]:
        if n == 0:
            return (0.0, 0.0)
        p = k / n
        denom = 1.0 + (z ** 2) / n
        center = (p + (z ** 2) / (2.0 * n)) / denom
        half = (z / denom) * np.sqrt((p * (1.0 - p) / n) + (z ** 2) / (4.0 * n ** 2))
        return (max(0.0, center - half), min(1.0, center + half))

    l_t, u_t = _wilson(k_t, n_t)
    l_c, u_c = _wilson(k_c, n_c)
    p_t = k_t / max(n_t, 1)
    p_c = k_c / max(n_c, 1)
    diff = p_t - p_c
    low = diff - np.sqrt((p_t - l_t) ** 2 + (u_c - p_c) ** 2)
    high = diff + np.sqrt((u_t - p_t) ** 2 + (p_c - l_c) ** 2)
    return (float(low), float(high))


def evaluate_causal_uplift() -> Dict[str, Any]:
    ensure_directories()
    assignments = pd.read_csv(PROCESSED_DOMAINS["campaigns"] / "assignments_clean.csv")
    events = pd.read_csv(PROCESSED_DOMAINS["campaigns"] / "campaign_events_clean.csv")
    leads = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")

    exp_df = assignments[assignments["group_assignment"].isin(["treatment", "control"])].copy()

    # Conversion events include both online purchase and offline_conversion
    conv_events = events[events["event_type"].isin(["purchase", "offline_conversion"])].copy()
    lead_conv = (
        conv_events.groupby(["campaign_id", "lead_id"])
        .agg(
            converted=("event_id", lambda s: 1),
            online_conv=("event_type", lambda s: int((s == "purchase").any())),
            offline_conv=("event_type", lambda s: int((s == "offline_conversion").any())),
            revenue=("attributed_revenue", "sum"),
        )
        .reset_index()
    )

    merged = exp_df.merge(lead_conv, on=["campaign_id", "lead_id"], how="left")
    merged["converted"] = merged["converted"].fillna(0).astype(int)
    merged["online_conv"] = merged["online_conv"].fillna(0).astype(int)
    merged["offline_conv"] = merged["offline_conv"].fillna(0).astype(int)
    merged["revenue"] = merged["revenue"].fillna(0.0).astype(float)

    # Randomization balance check across lead source and consent
    merged = merged.merge(leads[["lead_id", "source", "budget_max"]], on="lead_id", how="left")
    treat = merged[merged["group_assignment"] == "treatment"]
    ctrl = merged[merged["group_assignment"] == "control"]

    n_t, n_c = int(len(treat)), int(len(ctrl))
    conv_t, conv_c = int(treat["converted"].sum()), int(ctrl["converted"].sum())
    cr_t = conv_t / max(n_t, 1)
    cr_c = conv_c / max(n_c, 1)
    lift = cr_t - cr_c

    se = float(np.sqrt((cr_t * (1.0 - cr_t) / max(n_t, 1)) + (cr_c * (1.0 - cr_c) / max(n_c, 1))))
    wald_ci = [round(lift - 1.96 * se, 4), round(lift + 1.96 * se, 4)]
    nw_low, nw_high = _newcombe_wilson_diff_ci(conv_t, n_t, conv_c, n_c)
    p_value = float(2.0 * (1.0 - norm.cdf(abs(lift) / max(se, 1e-9))))

    rev_t = float(treat["revenue"].sum())
    rev_c = float(ctrl["revenue"].sum())
    incremental_rev = rev_t - (n_t / max(n_c, 1)) * rev_c

    # Balance check on mean budget_max & WhatsApp share
    t_budget = float(treat["budget_max"].mean())
    c_budget = float(ctrl["budget_max"].mean())
    t_wa = float((treat["source"] == "WhatsApp").mean())
    c_wa = float((ctrl["source"] == "WhatsApp").mean())

    inelig_cnt = int((assignments["group_assignment"] == "ineligible").sum())

    report = {
        "evaluated_at": utc_now_iso(),
        "causal_methodology": "Randomized Holdout Experiment (Seeded Treatment vs Control)",
        "sample_sizes": {
            "eligible_treatment_n": n_t,
            "eligible_control_n": n_c,
            "ineligible_excluded_n": inelig_cnt,
        },
        "conversion_uplift": {
            "treatment_conversions": conv_t,
            "control_conversions": conv_c,
            "treatment_cr": round(cr_t, 4),
            "control_cr": round(cr_c, 4),
            "incremental_lift": round(lift, 4),
            "relative_lift_pct": round((lift / max(cr_c, 1e-6)) * 100.0, 2),
            "standard_error": round(se, 5),
            "wald_95_ci": wald_ci,
            "newcombe_wilson_95_ci": [round(nw_low, 4), round(nw_high, 4)],
            "two_sided_p_value": round(p_value, 6),
        },
        "revenue_uplift_inr": {
            "treatment_total_revenue": round(rev_t, 2),
            "control_total_revenue": round(rev_c, 2),
            "incremental_revenue_inr": round(incremental_rev, 2),
        },
        "offline_to_online_attribution": {
            "treatment_online_conversions": int(treat["online_conv"].sum()),
            "treatment_offline_conversions": int(treat["offline_conv"].sum()),
            "control_online_conversions": int(ctrl["online_conv"].sum()),
            "control_offline_conversions": int(ctrl["offline_conv"].sum()),
        },
        "randomization_balance_check": {
            "treatment_mean_budget": round(t_budget, 2),
            "control_mean_budget": round(c_budget, 2),
            "treatment_whatsapp_share": round(t_wa, 4),
            "control_whatsapp_share": round(c_wa, 4),
            "balanced": abs(t_wa - c_wa) < 0.03,
        },
        "attribution_epistemology": {
            "randomized_incremental_lift": "Measured exclusively via treatment vs control holdout difference.",
            "observed_attribution": "Direct tracking code / coupon matches (does not imply causality on its own).",
            "correlation": "Non-randomized engagement trends (never reported as causal uplift).",
        },
        "limitations": [
            "Offline conversions without tracking codes or coupon redemptions remain partially unobserved.",
            "Results reflect synthetic holdout simulation; real MSME campaigns require minimum sample size power calculations.",
        ],
    }

    art_dir = ARTIFACT_DOMAINS["analytics"]
    exp_cfg = {
        "version": CONFIG.model_version,
        "default_holdout_percentage": 0.20,
        "interval_methods": ["wald_1.96_se", "newcombe_wilson_score"],
        "requires_consent_preflight": True,
    }
    meta = {
        "model_name": "causal_uplift_and_attribution_engine",
        "version": CONFIG.model_version,
        "algorithm": "Randomized Holdout Uplift + Newcombe-Wilson CI + Offline-to-Online Attribution",
        "training_timestamp": utc_now_iso(),
        "evaluation_metrics": report["conversion_uplift"],
        "artifact_path": str(art_dir / "experiment_config.json"),
    }

    write_json(art_dir / "experiment_config.json", exp_cfg)
    write_json(art_dir / "model_metadata.json", meta)
    write_json(EVALUATION_REPORTS_DIR / "campaign_uplift_evaluation.json", report)
    register_model("causal_uplift_analytics", meta)
    logger.info(
        "Evaluated Causal Uplift -> CR_T=%.4f vs CR_C=%.4f, Lift=+%.4f (95%% CI %s, IncRev=INR %.2f)",
        cr_t,
        cr_c,
        lift,
        report["conversion_uplift"]["newcombe_wilson_95_ci"],
        incremental_rev,
    )
    return report


if __name__ == "__main__":
    evaluate_causal_uplift()
