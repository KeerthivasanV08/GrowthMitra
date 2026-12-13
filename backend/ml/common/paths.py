"""Path resolution utilities relative to the GrowthMitra backend root."""

from __future__ import annotations

import os
from pathlib import Path

# Resolve backend root deterministically regardless of working directory
BACKEND_ROOT: Path = Path(__file__).resolve().parents[2]
ML_ROOT: Path = BACKEND_ROOT / "ml"


def get_data_dir() -> Path:
    env_dir = os.getenv("GROWTHMITRA_DATA_DIR", "").strip()
    if env_dir:
        return Path(env_dir).resolve()
    return BACKEND_ROOT / "data"


def get_artifacts_dir() -> Path:
    env_dir = os.getenv("GROWTHMITRA_ARTIFACTS_DIR", "").strip()
    if env_dir:
        return Path(env_dir).resolve()
    return get_data_dir() / "artifacts"


DATA_DIR: Path = get_data_dir()
RAW_DIR: Path = DATA_DIR / "raw"
RAW_PUBLIC_DIR: Path = RAW_DIR / "public"
RAW_SYNTHETIC_DIR: Path = RAW_DIR / "synthetic"
RAW_IMPORTED_DIR: Path = RAW_DIR / "imported"

INTERIM_DIR: Path = DATA_DIR / "interim"
PROCESSED_DIR: Path = DATA_DIR / "processed"
ARTIFACTS_DIR: Path = get_artifacts_dir()
METADATA_DIR: Path = DATA_DIR / "metadata"
REPORTS_DIR: Path = DATA_DIR / "reports"

DATASET_REPORTS_DIR: Path = REPORTS_DIR / "dataset_reports"
PREPROCESSING_REPORTS_DIR: Path = REPORTS_DIR / "preprocessing_reports"
EVALUATION_REPORTS_DIR: Path = REPORTS_DIR / "model_evaluation"

# Public dataset subdirectories
PUBLIC_DATASETS_DIRS = {
    "bank_marketing": RAW_PUBLIC_DIR / "bank_marketing",
    "online_retail": RAW_PUBLIC_DIR / "online_retail",
    "sentimix": RAW_PUBLIC_DIR / "sentimix",
    "dakshina": RAW_PUBLIC_DIR / "dakshina",
    "indiclid": RAW_PUBLIC_DIR / "indiclid",
    "other_approved_sources": RAW_PUBLIC_DIR / "other_approved_sources",
}

# Processed domain subdirectories
PROCESSED_DOMAINS = {
    "lead_scoring": PROCESSED_DIR / "lead_scoring",
    "account_graph": PROCESSED_DIR / "account_graph",
    "followup": PROCESSED_DIR / "followup",
    "language": PROCESSED_DIR / "language",
    "content": PROCESSED_DIR / "content",
    "social_planner": PROCESSED_DIR / "social_planner",
    "campaigns": PROCESSED_DIR / "campaigns",
    "analytics": PROCESSED_DIR / "analytics",
}

# Artifact subdirectories
ARTIFACT_DOMAINS = {
    "lead_scoring": ARTIFACTS_DIR / "lead_scoring",
    "followup": ARTIFACTS_DIR / "followup",
    "language": ARTIFACTS_DIR / "language",
    "content": ARTIFACTS_DIR / "content",
    "social_planner": ARTIFACTS_DIR / "social_planner",
    "analytics": ARTIFACTS_DIR / "analytics",
}


def ensure_directories() -> None:
    """Create all expected data, metadata, report, and artifact directories."""
    base_dirs = [
        RAW_DIR,
        RAW_PUBLIC_DIR,
        RAW_SYNTHETIC_DIR,
        RAW_IMPORTED_DIR,
        INTERIM_DIR,
        PROCESSED_DIR,
        ARTIFACTS_DIR,
        METADATA_DIR,
        REPORTS_DIR,
        DATASET_REPORTS_DIR,
        PREPROCESSING_REPORTS_DIR,
        EVALUATION_REPORTS_DIR,
        *PUBLIC_DATASETS_DIRS.values(),
        *PROCESSED_DOMAINS.values(),
        *ARTIFACT_DOMAINS.values(),
    ]
    for directory in base_dirs:
        directory.mkdir(parents=True, exist_ok=True)
