"""Central end-to-end pipeline orchestrator (`python -m ml.pipelines.run_all`).

Steps:
1. Check Python dependencies & directories.
2. Generate missing synthetic datasets when configured or absent.
3. Validate all raw synthetic datasets (non-zero exit on critical failure).
4. Optionally run public dataset ingestion (--include-ingestion).
5. Run domain preprocessing.
6. Generate leakage-safe features & account-graph scores.
7. Verify leakage checks & splits.
8. Train eligible models (respects existing versioned artifacts unless --force-retrain).
9. Evaluate all models & fairness slices.
10. Persist artifacts, metadata, and master reports.
"""

from __future__ import annotations

import argparse
import importlib
import sys

from ml.common.config import CONFIG
from ml.common.paths import RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS
from ml.common.utils import get_logger
from ml.data_generation.run_generation import run_all_generation
from ml.feature_engineering.build_lead_features import build_lead_scoring_features
from ml.graph.account_graph import compute_graph_intent_scores
from ml.ingestion.ingest_public_datasets import run_public_ingestion
from ml.pipelines.run_evaluation import run_all_evaluations
from ml.pipelines.run_training import run_training
from ml.preprocessing.preprocess_domains import preprocess_all_domains
from ml.validation.validate_datasets import run_validation

logger = get_logger(__name__)

REQUIRED_LIBS = ["numpy", "pandas", "scipy", "sklearn", "lightgbm", "shap", "joblib", "networkx", "pydantic"]


def check_dependencies() -> None:
    missing = []
    for lib in REQUIRED_LIBS:
        try:
            importlib.import_module(lib)
        except Exception:
            missing.append(lib)
    if missing:
        raise RuntimeError(f"Missing required libraries: {missing}")


def synthetic_data_missing() -> bool:
    return any(not (RAW_SYNTHETIC_DIR / s.filename).exists() for s in DATASET_SCHEMAS.values())


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full GrowthMitra Data & ML pipeline.")
    parser.add_argument("--rows", type=int, default=CONFIG.default_synthetic_rows)
    parser.add_argument("--seed", type=int, default=CONFIG.seed)
    parser.add_argument("--regenerate", action="store_true", help="Regenerate all 21 synthetic CSVs.")
    parser.add_argument("--include-ingestion", action="store_true", help="Attempt public dataset downloads.")
    parser.add_argument("--force-retrain", action="store_true", help="Retrain models even if artifacts exist.")
    args = parser.parse_args()

    try:
        ensure_directories()
        check_dependencies()

        if args.include_ingestion:
            run_public_ingestion()

        if args.regenerate or synthetic_data_missing():
            logger.info("Generating synthetic datasets...")
            run_all_generation(num_rows=args.rows, seed=args.seed)

        val_report = run_validation(
            RAW_SYNTHETIC_DIR,
            min_rows=min(args.rows, CONFIG.min_synthetic_rows) if args.rows < CONFIG.min_synthetic_rows else CONFIG.min_synthetic_rows,
        )
        if val_report["overall_status"] != "PASS":
            logger.error("Dataset validation FAILED! Aborting pipeline.")
            return 1

        preprocess_all_domains()
        split_rep = build_lead_scoring_features()
        if split_rep["leakage_checks"]["status"] != "PASS":
            logger.error("Target leakage checks FAILED! Aborting pipeline.")
            return 1

        compute_graph_intent_scores()
        run_training(force_retrain=args.force_retrain)
        run_all_evaluations()
        logger.info("GrowthMitra Data & ML pipeline completed successfully.")
        return 0
    except Exception as exc:
        logger.exception("Critical pipeline failure: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
