"""Pipeline Stage 4: Train all ML models & build engine artifacts (skips if valid versioned artifacts exist unless --force-retrain)."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

from ml.common.config import CONFIG
from ml.common.manifest import MODEL_REGISTRY_PATH
from ml.common.paths import ARTIFACT_DOMAINS, ensure_directories
from ml.common.utils import get_logger, read_json
from ml.inference.content_novelty_engine import train_and_evaluate_novelty_engine
from ml.inference.language_pipeline import save_language_artifacts
from ml.inference.lead_scoring_engine import calibrate_and_save_fit_intent_outputs
from ml.inference.social_planner import save_planner_artifacts
from ml.training.train_bayesian_priors import train_bayesian_priors
from ml.training.train_fatigue_classifier import train_fatigue_classifier
from ml.training.train_intent_classifier import train_intent_classifier
from ml.training.train_lead_scoring import train_lead_scoring_model
from ml.training.train_propensity_ipw import train_propensity_ipw
from ml.training.train_sentiment_classifier import train_sentiment_classifier

logger = get_logger(__name__)

EXPECTED_ARTIFACTS: List[Path] = [
    ARTIFACT_DOMAINS["lead_scoring"] / "bayesian_priors.json",
    ARTIFACT_DOMAINS["lead_scoring"] / "lightgbm_model.pkl",
    ARTIFACT_DOMAINS["lead_scoring"] / "feature_encoder.pkl",
    ARTIFACT_DOMAINS["lead_scoring"] / "calibration_model.pkl",
    ARTIFACT_DOMAINS["lead_scoring"] / "propensity_model.pkl",
    ARTIFACT_DOMAINS["lead_scoring"] / "fit_intent_config.json",
    ARTIFACT_DOMAINS["followup"] / "intent_classifier.pkl",
    ARTIFACT_DOMAINS["followup"] / "sentiment_classifier.pkl",
    ARTIFACT_DOMAINS["followup"] / "fatigue_classifier.pkl",
    ARTIFACT_DOMAINS["followup"] / "fatigue_config.json",
    ARTIFACT_DOMAINS["language"] / "language_config.json",
    ARTIFACT_DOMAINS["content"] / "content_embedder.pkl",
    ARTIFACT_DOMAINS["social_planner"] / "planner_config.json",
]


def _artifacts_are_valid() -> bool:
    if not all(p.exists() and p.stat().st_size > 0 for p in EXPECTED_ARTIFACTS):
        return False
    reg = read_json(MODEL_REGISTRY_PATH, default={})
    models = reg.get("models", {})
    if not models:
        return False
    return all(m.get("version") == CONFIG.model_version for m in models.values())


def run_training(force_retrain: bool = False) -> None:
    ensure_directories()
    if not force_retrain and _artifacts_are_valid():
        logger.info("Valid versioned artifacts (%s) already exist. Skipping training (use --force-retrain to override).", CONFIG.model_version)
        return

    train_bayesian_priors()
    train_lead_scoring_model()
    calibrate_and_save_fit_intent_outputs()
    train_propensity_ipw()
    train_intent_classifier()
    train_sentiment_classifier()
    train_fatigue_classifier()
    save_language_artifacts()
    train_and_evaluate_novelty_engine()
    save_planner_artifacts()
    logger.info("All ML models trained and artifacts saved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train GrowthMitra ML models.")
    parser.add_argument("--force-retrain", action="store_true", help="Force retraining even if versioned artifacts exist.")
    args = parser.parse_args()
    run_training(force_retrain=args.force_retrain)
