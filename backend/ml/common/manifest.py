"""Metadata manifest and registry helpers for datasets, features, and models."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from ml.common.config import CONFIG
from ml.common.paths import METADATA_DIR
from ml.common.utils import read_json, utc_now_iso, write_json

DATASET_MANIFEST_PATH: Path = METADATA_DIR / "dataset_manifest.json"
FEATURE_SCHEMA_PATH: Path = METADATA_DIR / "feature_schema.json"
MODEL_REGISTRY_PATH: Path = METADATA_DIR / "model_registry.json"
DATA_QUALITY_REPORT_PATH: Path = METADATA_DIR / "data_quality_report.json"


def load_manifest() -> Dict[str, Any]:
    return read_json(
        DATASET_MANIFEST_PATH,
        default={
            "schema_version": CONFIG.dataset_version,
            "updated_at": utc_now_iso(),
            "public_datasets": {},
            "synthetic_datasets": {},
            "processed_datasets": {},
        },
    )


def save_manifest(manifest: Dict[str, Any]) -> None:
    manifest["updated_at"] = utc_now_iso()
    write_json(DATASET_MANIFEST_PATH, manifest)


def update_public_dataset_manifest(name: str, entry: Dict[str, Any]) -> None:
    manifest = load_manifest()
    manifest.setdefault("public_datasets", {})[name] = entry
    save_manifest(manifest)


def update_synthetic_dataset_manifest(name: str, entry: Dict[str, Any]) -> None:
    manifest = load_manifest()
    manifest.setdefault("synthetic_datasets", {})[name] = entry
    save_manifest(manifest)


def update_processed_dataset_manifest(name: str, entry: Dict[str, Any]) -> None:
    manifest = load_manifest()
    manifest.setdefault("processed_datasets", {})[name] = entry
    save_manifest(manifest)


def register_model(model_key: str, metadata: Dict[str, Any]) -> None:
    registry = read_json(
        MODEL_REGISTRY_PATH,
        default={"registry_version": "1.0.0", "updated_at": utc_now_iso(), "models": {}},
    )
    registry.setdefault("models", {})[model_key] = metadata
    registry["updated_at"] = utc_now_iso()
    write_json(MODEL_REGISTRY_PATH, registry)


def save_feature_schema(schema_dict: Dict[str, Any]) -> None:
    payload = {
        "feature_version": CONFIG.feature_version,
        "updated_at": utc_now_iso(),
        **schema_dict,
    }
    write_json(FEATURE_SCHEMA_PATH, payload)
