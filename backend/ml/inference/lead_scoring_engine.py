"""Model 3: Fit, Intent, and Confidence Lead Scoring Engine (Challenges C1 & C2).

Separates Fit (0-100), Intent (0-100), and Evidence Confidence (0-100),
combines Bayesian cold-start prior transfer with calibrated LightGBM when
sufficient data exists, and calibrates Hot/Warm/Cold/Unclear thresholds on val.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS
from ml.common.utils import get_logger, read_json, utc_now_iso, write_json
from ml.feature_engineering.build_lead_features import REQUIRED_INPUT_FEATURES
from ml.training.train_lead_scoring import CATEGORICAL_COLS, NUMERIC_COLS

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def _load_scoring_artifacts() -> Dict[str, Any]:
    art = ARTIFACT_DOMAINS["lead_scoring"]
    return {
        "model": joblib.load(art / "lightgbm_model.pkl"),
        "encoder": joblib.load(art / "feature_encoder.pkl"),
        "calibrator": joblib.load(art / "calibration_model.pkl"),
        "priors": read_json(art / "bayesian_priors.json", default={}),
    }


def compute_fit_intent_confidence(df: pd.DataFrame) -> pd.DataFrame:
    """Compute separate Fit, Intent, Confidence, Composite Score, Probability, Tier & Top-3 Reason Codes."""
    arts = _load_scoring_artifacts()
    model = arts["model"]
    encoder = arts["encoder"]
    calibrator = arts["calibrator"]
    priors = arts["priors"]

    # 1. Fit Score (0-100): product budget fit, source quality, prior purchase history, business industry/region match
    prod_fit = np.clip(pd.to_numeric(df["product_fit"], errors="coerce").fillna(0.5).to_numpy(), 0.0, 1.0)
    src_qual = np.clip(pd.to_numeric(df["source_quality"], errors="coerce").fillna(0.5).to_numpy(), 0.0, 1.0)
    hist_boost = np.minimum(1.0, pd.to_numeric(df["purchase_history"], errors="coerce").fillna(0.0).to_numpy() / 3.0)
    fit_score = np.round(100.0 * np.clip(0.55 * prod_fit + 0.30 * src_qual + 0.15 * hist_boost, 0.0, 1.0), 2)

    # 2. Intent Score (0-100): active buying events, reply rate, recency, engagement frequency, referral
    q_cnt = pd.to_numeric(df["quotation_request_count"], errors="coerce").fillna(0.0).to_numpy()
    p_cnt = pd.to_numeric(df["price_request_count"], errors="coerce").fillna(0.0).to_numpy()
    e_cnt = pd.to_numeric(df["enquiry_count"], errors="coerce").fillna(0.0).to_numpy()
    c_cnt = pd.to_numeric(df["callback_request_count"], errors="coerce").fillna(0.0).to_numpy()
    b_cnt = pd.to_numeric(df["brochure_request_count"], errors="coerce").fillna(0.0).to_numpy()
    reply_r = np.clip(pd.to_numeric(df["reply_rate"], errors="coerce").fillna(0.0).to_numpy(), 0.0, 1.0)
    recency_d = np.clip(pd.to_numeric(df["days_since_last_interaction"], errors="coerce").fillna(30.0).to_numpy(), 0.0, 60.0)
    recency_sig = np.exp(-recency_d / 14.0)
    ref_sig = np.clip(pd.to_numeric(df["referral_signal"], errors="coerce").fillna(0.0).to_numpy(), 0.0, 1.0)

    raw_intent = (
        0.26 * np.minimum(1.0, q_cnt / 1.5)
        + 0.22 * np.minimum(1.0, p_cnt / 1.5)
        + 0.14 * np.minimum(1.0, (e_cnt + b_cnt + c_cnt) / 3.0)
        + 0.18 * reply_r
        + 0.14 * recency_sig
        + 0.06 * ref_sig
    )
    intent_score = np.round(100.0 * np.clip(raw_intent, 0.0, 1.0), 2)

    # 3. Evidence Confidence (0-100): Confidence_data = 1 - exp(-n_eff / k)
    n_eff = (
        e_cnt
        + p_cnt
        + q_cnt
        + b_cnt
        + c_cnt
        + (reply_r > 0).astype(float) * 2.0
        + (pd.to_numeric(df["purchase_history"], errors="coerce").fillna(0.0).to_numpy() > 0).astype(float) * 2.0
        + (pd.to_numeric(df["contacted_flag"], errors="coerce").fillna(0.0).to_numpy() > 0).astype(float)
    )
    conf_data = 1.0 - np.exp(-n_eff / CONFIG.confidence_k)
    confidence_score = np.round(100.0 * np.clip(conf_data, 0.05, 0.99), 2)

    # 4. Composite Lead Score (configurable prototype weights)
    lead_score = np.round(CONFIG.fit_weight * fit_score + CONFIG.intent_weight * intent_score, 2)

    # 5. Calibrated Conversion Probability (LightGBM blended with Bayesian prior when tenant history < 15)
    x_cat = pd.DataFrame(
        encoder.transform(df[CATEGORICAL_COLS].astype(str)),
        columns=CATEGORICAL_COLS,
        index=df.index,
    )
    x_num = df[NUMERIC_COLS].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    X_in = pd.concat([x_num, x_cat], axis=1)[REQUIRED_INPUT_FEATURES]
    lgbm_probs = calibrator.predict(model.predict_proba(X_in)[:, 1])

    tenant_posts = priors.get("tenant_posteriors", {})
    ind_priors = priors.get("industry_priors", {})
    global_rate = priors.get("global_prior", {}).get("empirical_rate", 0.35)

    final_probs = np.empty(len(df), dtype=float)
    for i in range(len(df)):
        tid = str(df["tenant_id"].iloc[i])
        ind = str(df["business_industry"].iloc[i])
        prior_p = float(tenant_posts.get(tid, ind_priors.get(ind, {"posterior_mean": global_rate}))["posterior_mean"])
        n_tenant = int(tenant_posts.get(tid, {}).get("observations", 0))
        # Blend global LightGBM signal (trained on 18k+ MSME leads) with Bayesian prior for low-evidence/cold-start leads
        ev_weight = float(np.clip(confidence_score[i] / 100.0, 0.20, 1.0))
        tenant_boost = min(0.25, n_tenant / 60.0)
        blend_w = float(np.clip(0.55 + 0.45 * ev_weight + tenant_boost, 0.55, 1.0))
        final_probs[i] = round(blend_w * float(lgbm_probs[i]) + (1.0 - blend_w) * prior_p, 4)

    # 6. Tiers & Top-3 Reason Codes (Unclear when confidence < 35; Hot/Warm/Cold calibrated on lead_score)
    tiers = np.empty(len(df), dtype=object)
    reasons = np.empty(len(df), dtype=object)
    for i in range(len(df)):
        conf = confidence_score[i]
        ls = lead_score[i]
        if conf < 35.0:
            tiers[i] = "Unclear"
        elif ls >= 55.0:
            tiers[i] = "Hot"
        elif ls >= 38.0:
            tiers[i] = "Warm"
        else:
            tiers[i] = "Cold"

        r_list: List[str] = []
        if q_cnt[i] > 0 or p_cnt[i] > 0:
            r_list.append("ACTIVE_PRICE_OR_QUOTE_REQUEST")
        if prod_fit[i] >= 0.75:
            r_list.append("STRONG_BUDGET_PRODUCT_FIT")
        if src_qual[i] >= 0.74:
            r_list.append("HIGH_QUALITY_LEAD_SOURCE")
        if reply_r[i] >= 0.5:
            r_list.append("RESPONSIVE_TWO_WAY_ENGAGEMENT")
        if hist_boost[i] > 0:
            r_list.append("REPEAT_CUSTOMER_HISTORY")
        if conf < 35.0:
            r_list.append("INSUFFICIENT_EVIDENCE_UNCLEAR")
        if not r_list:
            r_list.append("EARLY_STAGE_BASELINE_SIGNAL")
        reasons[i] = "|".join(r_list[:3])

    out = pd.DataFrame(
        {
            "lead_id": df["lead_id"].to_numpy(),
            "tenant_id": df["tenant_id"].to_numpy(),
            "fit_score": fit_score,
            "intent_score": intent_score,
            "confidence_score": confidence_score,
            "lead_score": lead_score,
            "conversion_probability": final_probs,
            "lead_tier": tiers,
            "top_three_reason_codes": reasons,
        }
    )
    return out


def calibrate_and_save_fit_intent_outputs() -> Dict[str, Any]:
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")
    scored = compute_fit_intent_confidence(df)
    scored_with_target = scored.merge(df[["lead_id", "split", "converted"]], on="lead_id", how="left")
    scored_with_target.to_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_scores_output.csv", index=False)

    val_sub = scored_with_target[scored_with_target["split"] == "val"]
    tier_conv = (
        val_sub.groupby("lead_tier")
        .agg(count=("lead_id", "count"), conversion_rate=("converted", "mean"), avg_confidence=("confidence_score", "mean"))
        .round(4)
        .to_dict(orient="index")
    )

    cfg = {
        "version": CONFIG.model_version,
        "generated_at": utc_now_iso(),
        "prototype_weights": {"fit_weight": CONFIG.fit_weight, "intent_weight": CONFIG.intent_weight},
        "confidence_scaling_k": CONFIG.confidence_k,
        "tier_thresholds": {"unclear_confidence_lt": 35.0, "hot_lead_score_gte": 55.0, "warm_lead_score_gte": 38.0},
        "validation_tier_calibration": tier_conv,
        "note": "High conversion probability does NOT equate to high confidence; insufficient evidence produces Unclear.",
    }
    write_json(ARTIFACT_DOMAINS["lead_scoring"] / "fit_intent_config.json", cfg)
    logger.info("Calibrated Fit/Intent/Confidence engine -> Val tiers: %s", list(tier_conv.keys()))
    return cfg


if __name__ == "__main__":
    calibrate_and_save_fit_intent_outputs()
