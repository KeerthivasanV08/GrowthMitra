"""Automated integration & guardrail tests for GrowthMitra Data & ML Foundation."""

from __future__ import annotations

import pandas as pd

from ml.common.config import CONFIG
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS, RAW_SYNTHETIC_DIR
from ml.common.schemas import DATASET_SCHEMAS
from ml.feature_engineering.build_lead_features import REQUIRED_INPUT_FEATURES, run_leakage_checks
from ml.inference.brand_rag_verifier import BrandRAGVerifier
from ml.inference.language_pipeline import normalize_code_mixed_text
from ml.inference.lead_scoring_engine import compute_fit_intent_confidence
from ml.inference.social_planner import generate_social_plan
from ml.training.train_fatigue_classifier import compute_rule_fatigue_score, enforce_compliance_guardrails
from ml.training.train_intent_classifier import check_deterministic_unsubscribe


def test_all_21_synthetic_datasets_meet_30k_minimum() -> None:
    assert len(DATASET_SCHEMAS) == 21
    for name, schema in DATASET_SCHEMAS.items():
        path = RAW_SYNTHETIC_DIR / schema.filename
        assert path.exists(), f"Missing synthetic CSV: {path}"
        df = pd.read_csv(path, usecols=[schema.primary_key, "data_source"])
        assert len(df) >= CONFIG.min_synthetic_rows, f"{name} has {len(df)} < {CONFIG.min_synthetic_rows}"
        assert df[schema.primary_key].is_unique, f"{name} primary key {schema.primary_key} is not unique"


def test_lead_features_zero_leakage_and_group_isolation() -> None:
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv")
    for col in REQUIRED_INPUT_FEATURES:
        assert col in df.columns
    rep = run_leakage_checks(df)
    assert rep["status"] == "PASS", f"Leakage checks failed: {rep}"


def test_consent_guardrails_cannot_be_overridden_by_ml() -> None:
    res = enforce_compliance_guardrails(
        consent_status="withdrawn",
        opt_out_flag=False,
        local_hour_ist=14,
        weekly_contacts=0,
        owner_approved=True,
        ml_recommended_action="continue",
    )
    assert res["send_allowed"] is False
    assert res["final_action"] == "blocked"
    assert "withdrawn_consent_block" in res["hard_blocks"]


def test_deterministic_unsubscribe_override() -> None:
    res = check_deterministic_unsubscribe("Please STOP sending messages, band karo", "general_information")
    assert res["suppress_marketing"] is True


def test_fit_intent_confidence_separates_unclear() -> None:
    df = pd.read_csv(PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv").head(50).copy()
    # Zero out evidence on row 0 to verify Unclear tier when confidence < 35
    for col in ["enquiry_count", "price_request_count", "quotation_request_count", "brochure_request_count", "callback_request_count", "reply_rate", "purchase_history", "contacted_flag"]:
        df.loc[df.index[0], col] = 0
    scored = compute_fit_intent_confidence(df)
    assert scored.loc[0, "confidence_score"] < 35.0
    assert scored.loc[0, "lead_tier"] == "Unclear"


def test_fatigue_formula_bounds() -> None:
    low = compute_rule_fatigue_score(120, 1, 0, 0.0, 0.0)
    high = compute_rule_fatigue_score(100000, 8, 4, 1.0, 1.0)
    assert low["recommended_action"] == "continue"
    assert high["recommended_action"] == "stop"
    assert 0.0 <= low["fatigue_score"] <= 100.0
    assert 0.0 <= high["fatigue_score"] <= 100.0


def test_code_mixed_language_normalization() -> None:
    out = normalize_code_mixed_text("Silk saree price evlo irukku sir?")
    assert out["detected_language"] == "Tanglish"
    assert out["code_mixed_flag"] is True
    assert "price_how_much" in out["transliteration_intent_hints"]


def test_rag_claim_verifier_flags_unauthorized_discount() -> None:
    products = pd.read_csv(PROCESSED_DOMAINS["content"] / "products_clean.csv")
    row = products[products["available_stock"] > 0].iloc[0]
    verifier = BrandRAGVerifier()
    bad = verifier.verify_draft_claims(
        tenant_id=str(row["tenant_id"]),
        product_id=str(row["product_id"]),
        draft_text="Special 90% off today!",
        offered_discount_pct=90.0,
    )
    assert bad.passed is False
    assert bad.claim_check_status == "flagged_unverified"


def test_social_planner_produces_diverse_plan() -> None:
    plan = generate_social_plan("TEN_000001", "Boutique", "Tamil", horizon_days=14, max_posts_per_week=4)
    assert len(plan) >= 6
    assert len({p["recommended_pillar"] for p in plan}) >= 3


def test_required_model_artifacts_non_empty() -> None:
    required = [
        ARTIFACT_DOMAINS["lead_scoring"] / "lightgbm_model.pkl",
        ARTIFACT_DOMAINS["lead_scoring"] / "bayesian_priors.json",
        ARTIFACT_DOMAINS["lead_scoring"] / "propensity_model.pkl",
        ARTIFACT_DOMAINS["followup"] / "intent_classifier.pkl",
        ARTIFACT_DOMAINS["followup"] / "sentiment_classifier.pkl",
        ARTIFACT_DOMAINS["followup"] / "fatigue_classifier.pkl",
        ARTIFACT_DOMAINS["content"] / "content_embedder.pkl",
    ]
    for path in required:
        assert path.exists() and path.stat().st_size > 0
