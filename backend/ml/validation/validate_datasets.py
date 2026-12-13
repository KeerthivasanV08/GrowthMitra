"""Comprehensive data validation engine for all 21 GrowthMitra synthetic datasets.

Verifies minimum row counts (>= 30,000), schema completeness, unique primary keys,
non-null constraints, allowed enum values, timestamps, foreign keys, exact duplicate
detection, data provenance, and compliance invariants (e.g., no opt-out marketing sends).
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from ml.common.config import CONFIG
from ml.common.manifest import DATA_QUALITY_REPORT_PATH
from ml.common.paths import DATASET_REPORTS_DIR, RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS, DatasetSchema
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)

VALIDATION_REPORT_PATH: Path = DATASET_REPORTS_DIR / "dataset_validation_report.json"


def _load_tables(data_dir: Path) -> Dict[str, pd.DataFrame]:
    tables: Dict[str, pd.DataFrame] = {}
    for name, schema in DATASET_SCHEMAS.items():
        path = data_dir / schema.filename
        if path.exists():
            tables[name] = pd.read_csv(path, keep_default_na=False)
    return tables


def validate_single_dataset(
    schema: DatasetSchema,
    df: pd.DataFrame,
    all_tables: Dict[str, pd.DataFrame],
    min_rows: int = CONFIG.min_synthetic_rows,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    row_count = int(len(df))
    col_count = int(len(df.columns))

    if row_count < min_rows:
        errors.append(f"Row count {row_count} is below required minimum {min_rows}.")

    missing_cols = [c for c in schema.columns if c not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")

    # Primary key uniqueness & non-null
    invalid_id_count = 0
    if schema.primary_key in df.columns:
        pk_series = df[schema.primary_key].astype(str)
        null_pks = int((pk_series.str.strip() == "").sum())
        dup_pks = int(pk_series.duplicated().sum())
        invalid_id_count = null_pks + dup_pks
        if null_pks > 0:
            errors.append(f"Found {null_pks} empty primary keys in {schema.primary_key}.")
        if dup_pks > 0:
            errors.append(f"Found {dup_pks} duplicate primary keys in {schema.primary_key}.")

    # Duplicate full rows
    dup_rows = int(df.duplicated().sum())
    if dup_rows > 0:
        errors.append(f"Found {dup_rows} exact duplicate rows.")

    # Missing value statistics (treat "" as missing for non-nullable check)
    missing_stats: Dict[str, float] = {}
    for col in df.columns:
        miss = int((df[col].astype(str).str.strip() == "").sum())
        missing_stats[col] = round(miss / max(row_count, 1), 6)
        if col in schema.non_nullable and miss > 0:
            errors.append(f"Non-nullable column '{col}' has {miss} missing values.")

    # Allowed categorical checks
    for col, allowed in schema.allowed_values.items():
        if col in df.columns:
            vals = set(df[col].astype(str).unique())
            invalid_vals = sorted(vals - set(allowed))
            if invalid_vals:
                errors.append(f"Column '{col}' contains disallowed values: {invalid_vals[:10]}")

    # Foreign key validation
    fk_errors: Dict[str, int] = {}
    for fk_col, (ref_table, ref_col) in schema.foreign_keys.items():
        if fk_col in df.columns and ref_table in all_tables:
            ref_vals = set(all_tables[ref_table][ref_col].astype(str).unique())
            fk_vals = df[fk_col].astype(str)
            # Optional campaign_id in lead_events/conversations/sales may be "" for organic
            if fk_col == "campaign_id":
                fk_vals = fk_vals[fk_vals.str.strip() != ""]
            bad = int((~fk_vals.isin(ref_vals)).sum())
            fk_errors[f"{fk_col}->{ref_table}.{ref_col}"] = bad
            if bad > 0:
                errors.append(f"Foreign key '{fk_col}->{ref_table}.{ref_col}' has {bad} broken references.")

    # Timestamp checks
    for col, dtype in schema.dtypes.items():
        if dtype in {"datetime", "date"} and col in df.columns:
            non_empty = df[col].astype(str)
            non_empty = non_empty[non_empty.str.strip() != ""]
            if len(non_empty) > 0:
                parsed = pd.to_datetime(non_empty, errors="coerce")
                bad_ts = int(parsed.isna().sum())
                if bad_ts > 0:
                    errors.append(f"Timestamp column '{col}' has {bad_ts} unparseable values.")

    # Provenance & target distributions
    data_source_dist = (
        df["data_source"].value_counts(dropna=False).to_dict() if "data_source" in df.columns else {}
    )
    target_dist: Dict[str, Any] = {}
    for t_col in ["outcome", "status", "intent", "sentiment", "fatigue_label", "recommended_action", "group_assignment"]:
        if t_col in df.columns:
            target_dist[t_col] = df[t_col].value_counts(dropna=False).to_dict()

    status = "PASS" if not errors else "FAIL"
    return {
        "dataset_name": schema.name,
        "filename": schema.filename,
        "row_count": row_count,
        "column_count": col_count,
        "duplicate_count": dup_rows,
        "missing_value_ratios": missing_stats,
        "invalid_id_count": invalid_id_count,
        "foreign_key_errors": fk_errors,
        "data_source_distribution": data_source_dist,
        "target_distribution": target_dist,
        "errors": errors,
        "warnings": warnings,
        "validation_status": status,
    }


def validate_cross_dataset_invariants(all_tables: Dict[str, pd.DataFrame]) -> List[str]:
    """Check logical and compliance invariants across tables."""
    issues: List[str] = []

    if {"campaign_assignments", "consent"}.issubset(all_tables.keys()):
        ca = all_tables["campaign_assignments"]
        con = all_tables["consent"].drop_duplicates("lead_id").set_index("lead_id")["consent_status"].to_dict()
        treat = ca[ca["group_assignment"] == "treatment"]
        non_consented_treat = sum(1 for lid in treat["lead_id"] if con.get(lid) != "granted")
        if non_consented_treat > 0:
            issues.append(f"Compliance violation: {non_consented_treat} non-consented leads assigned to treatment.")

    if {"campaign_events", "campaign_assignments"}.issubset(all_tables.keys()):
        ce = all_tables["campaign_events"]
        ca = all_tables["campaign_assignments"]
        inelig_leads = set(ca[ca["group_assignment"] == "ineligible"]["lead_id"])
        bad_deliv = ce[(ce["lead_id"].isin(inelig_leads)) & (ce["event_type"] == "delivered")]
        if len(bad_deliv) > 0:
            issues.append(f"Compliance violation: {len(bad_deliv)} marketing deliveries to ineligible leads.")

    if {"leads", "outcomes"}.issubset(all_tables.keys()):
        leads = all_tables["leads"].set_index("lead_id")["status"]
        outcomes = all_tables["outcomes"].set_index("lead_id")["outcome"]
        common = leads.index.intersection(outcomes.index)
        won_mismatch = int(((leads.loc[common] == "won") != (outcomes.loc[common] == "won")).sum())
        if won_mismatch > 0:
            issues.append(f"Integrity violation: {won_mismatch} leads have mismatched won status vs outcomes.")

    if {"relationships"}.issubset(all_tables.keys()):
        rel = all_tables["relationships"]
        self_loops = int((rel["source_entity_id"] == rel["target_entity_id"]).sum())
        if self_loops > 0:
            issues.append(f"Relationship integrity: {self_loops} self-referential loops found.")

    return issues


def run_validation(
    data_dir: Path = RAW_SYNTHETIC_DIR,
    min_rows: int = CONFIG.min_synthetic_rows,
) -> Dict[str, Any]:
    ensure_directories()
    all_tables = _load_tables(data_dir)
    dataset_reports: Dict[str, Any] = {}
    all_passed = True

    for name, schema in DATASET_SCHEMAS.items():
        if name not in all_tables:
            all_passed = False
            dataset_reports[name] = {
                "dataset_name": name,
                "filename": schema.filename,
                "row_count": 0,
                "validation_status": "FAIL",
                "errors": [f"Missing file: {data_dir / schema.filename}"],
            }
            continue
        rep = validate_single_dataset(schema, all_tables[name], all_tables, min_rows=min_rows)
        dataset_reports[name] = rep
        if rep["validation_status"] != "PASS":
            all_passed = False

    cross_issues = validate_cross_dataset_invariants(all_tables)
    if cross_issues:
        all_passed = False

    summary = {
        "generated_at": utc_now_iso(),
        "data_directory": str(data_dir),
        "min_rows_required": min_rows,
        "total_datasets_expected": len(DATASET_SCHEMAS),
        "total_datasets_present": len(all_tables),
        "overall_status": "PASS" if all_passed else "FAIL",
        "cross_dataset_invariant_errors": cross_issues,
        "datasets": dataset_reports,
    }
    write_json(VALIDATION_REPORT_PATH, summary)
    write_json(DATA_QUALITY_REPORT_PATH, summary)
    logger.info(
        "Dataset validation finished: overall_status=%s (%d/%d datasets present)",
        summary["overall_status"],
        summary["total_datasets_present"],
        summary["total_datasets_expected"],
    )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate GrowthMitra synthetic CSV datasets.")
    parser.add_argument("--min-rows", type=int, default=CONFIG.min_synthetic_rows)
    args = parser.parse_args()
    report = run_validation(min_rows=args.min_rows)
    if report["overall_status"] != "PASS":
        raise SystemExit(1)
