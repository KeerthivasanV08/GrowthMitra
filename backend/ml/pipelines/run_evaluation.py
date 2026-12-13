"""Pipeline Stage 5: Comprehensive evaluation & fairness auditing across all models."""

from __future__ import annotations

from typing import Any, Dict

from ml.common.paths import EVALUATION_REPORTS_DIR
from ml.common.utils import get_logger, utc_now_iso, write_json
from ml.evaluation import (
    evaluate_campaign_lift,
    evaluate_fairness,
    evaluate_followup,
    evaluate_language,
    evaluate_lead_scoring,
    evaluate_novelty,
)

logger = get_logger(__name__)


def run_all_evaluations() -> Dict[str, Any]:
    results = {
        "evaluated_at": utc_now_iso(),
        "lead_scoring": evaluate_lead_scoring.run_evaluation(),
        "language": evaluate_language.run_evaluation(),
        "followup": evaluate_followup.run_evaluation(),
        "novelty_and_rag": evaluate_novelty.run_evaluation(),
        "fairness": evaluate_fairness.run_fairness_evaluation(),
        "campaign_uplift": evaluate_campaign_lift.run_evaluation(),
    }
    write_json(EVALUATION_REPORTS_DIR / "master_evaluation_summary.json", results)
    logger.info("Completed all model & fairness evaluations.")
    return results


if __name__ == "__main__":
    run_all_evaluations()
