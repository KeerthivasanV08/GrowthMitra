"""Evaluation runner for Bayesian Priors, LightGBM, and Fit/Intent/Confidence lead scoring."""

from __future__ import annotations

from typing import Any, Dict

from ml.common.paths import ARTIFACT_DOMAINS, EVALUATION_REPORTS_DIR
from ml.common.utils import read_json, write_json
from ml.inference.lead_scoring_engine import calibrate_and_save_fit_intent_outputs


def run_evaluation() -> Dict[str, Any]:
    fit_cfg = calibrate_and_save_fit_intent_outputs()
    lgbm_eval = read_json(EVALUATION_REPORTS_DIR / "lead_scoring_evaluation.json", default={})
    prior_eval = read_json(ARTIFACT_DOMAINS["lead_scoring"] / "prior_evaluation.json", default={})
    summary = {
        "bayesian_prior_evaluation": prior_eval,
        "lead_scoring_model_comparison": lgbm_eval,
        "fit_intent_confidence_calibration": fit_cfg,
    }
    write_json(EVALUATION_REPORTS_DIR / "lead_scoring_full_report.json", summary)
    return summary


if __name__ == "__main__":
    run_evaluation()
