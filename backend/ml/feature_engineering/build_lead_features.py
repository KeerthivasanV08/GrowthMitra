"""Build leakage-safe lead scoring feature table and temporal+group-aware train/val/test splits."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.manifest import save_feature_schema, update_processed_dataset_manifest
from ml.common.paths import (
    PREPROCESSING_REPORTS_DIR,
    PROCESSED_DOMAINS,
    RAW_SYNTHETIC_DIR,
    ensure_directories,
)
from ml.common.utils import get_logger, utc_now_iso, write_json
from ml.feature_engineering.temporal_features import (
    compute_prior_purchase_history,
    compute_temporal_event_features,
    compute_temporal_interaction_features,
)

logger = get_logger(__name__)

REQUIRED_INPUT_FEATURES: List[str] = [
    "business_industry",
    "business_region",
    "lead_source",
    "lead_budget",
    "product_fit",
    "enquiry_count",
    "price_request_count",
    "quotation_request_count",
    "brochure_request_count",
    "callback_request_count",
    "days_since_last_interaction",
    "average_response_time",
    "median_response_time",
    "reply_rate",
    "engagement_frequency",
    "purchase_history",
    "referral_signal",
    "source_quality",
    "locality_group",
    "language_group",
    "contacted_flag",
]

BANNED_LEAKAGE_COLUMNS = {
    "outcome_date",
    "conversion_value",
    "status",
    "final_status",
    "future_sales_amount",
    "label_timestamp",
    "outcome",
}

SOURCE_QUALITY_PRIOR = {
    "Referral": 0.85,
    "WhatsApp": 0.78,
    "Walk-in": 0.74,
    "Phone": 0.62,
    "Web Form": 0.56,
    "QR": 0.54,
    "Instagram": 0.48,
    "CSV Import": 0.32,
}


def _assign_temporal_group_splits(df: pd.DataFrame) -> pd.Series:
    """Assign 70/15/15 train/val/test splits temporally while preventing customer/group leakage."""
    ordered = df.sort_values("prediction_timestamp").copy()
    # Each customer_id gets the earliest prediction_timestamp of its group so the whole group stays in one split
    group_min_ts = ordered.groupby("customer_id")["prediction_timestamp"].transform("min")
    ordered["_group_order_ts"] = group_min_ts

    unique_groups = (
        ordered[["customer_id", "_group_order_ts"]]
        .drop_duplicates("customer_id")
        .sort_values(["_group_order_ts", "customer_id"])
    )
    n_groups = len(unique_groups)
    train_cut = int(n_groups * CONFIG.train_ratio)
    val_cut = int(n_groups * (CONFIG.train_ratio + CONFIG.val_ratio))

    group_split_map = {}
    for idx, cid in enumerate(unique_groups["customer_id"]):
        if idx < train_cut:
            group_split_map[cid] = "train"
        elif idx < val_cut:
            group_split_map[cid] = "val"
        else:
            group_split_map[cid] = "test"

    return df["customer_id"].map(group_split_map)


def run_leakage_checks(features_df: pd.DataFrame) -> Dict[str, Any]:
    """Automated verification of zero target leakage and zero group overlap across splits."""
    errors: List[str] = []

    present_banned = sorted(BANNED_LEAKAGE_COLUMNS.intersection(features_df.columns))
    if present_banned:
        errors.append(f"Banned future/target columns present in feature table: {present_banned}")

    missing_reqs = [c for c in REQUIRED_INPUT_FEATURES if c not in features_df.columns]
    if missing_reqs:
        errors.append(f"Missing required feature columns: {missing_reqs}")

    # Check customer_id & identity_match_group overlap across train/val/test
    splits = {}
    for sp in ["train", "val", "test"]:
        sub = features_df[features_df["split"] == sp]
        splits[sp] = {
            "customers": set(sub["customer_id"].unique()),
            "groups": set(sub["identity_match_group"].unique()),
        }

    overlap_cust_tv = len(splits["train"]["customers"].intersection(splits["val"]["customers"]))
    overlap_cust_tt = len(splits["train"]["customers"].intersection(splits["test"]["customers"]))
    overlap_cust_vt = len(splits["val"]["customers"].intersection(splits["test"]["customers"]))
    overlap_grp_tt = len(splits["train"]["groups"].intersection(splits["test"]["groups"]))

    if overlap_cust_tv + overlap_cust_tt + overlap_cust_vt + overlap_grp_tt > 0:
        errors.append(
            f"Group leakage detected across splits: tv={overlap_cust_tv}, tt={overlap_cust_tt}, vt={overlap_cust_vt}"
        )

    # Check target values strictly binary {0, 1}
    bad_targets = set(features_df["converted"].unique()) - {0, 1}
    if bad_targets:
        errors.append(f"Invalid target values in converted (pending must be excluded): {bad_targets}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "customer_overlap_train_val": overlap_cust_tv,
        "customer_overlap_train_test": overlap_cust_tt,
        "customer_overlap_val_test": overlap_cust_vt,
        "identity_group_overlap_train_test": overlap_grp_tt,
    }


def build_lead_scoring_features() -> Dict[str, Any]:
    ensure_directories()
    leads = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    businesses = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")
    identity = pd.read_csv(RAW_SYNTHETIC_DIR / "customer_identity.csv")
    events = pd.read_csv(RAW_SYNTHETIC_DIR / "lead_events.csv")
    interactions = pd.read_csv(RAW_SYNTHETIC_DIR / "interactions.csv")
    outcomes = pd.read_csv(RAW_SYNTHETIC_DIR / "outcomes.csv")
    sales = pd.read_csv(RAW_SYNTHETIC_DIR / "sales.csv")

    # Exclude pending outcomes from supervised binary dataset
    confirmed = outcomes[outcomes["outcome"].isin(["won", "lost"])].copy()
    confirmed["converted"] = (confirmed["outcome"] == "won").astype(int)

    base = leads.merge(
        confirmed[["lead_id", "converted", "contacted_flag"]],
        on="lead_id",
        how="inner",
        suffixes=("", "_out"),
    )
    base = base.merge(
        businesses[["tenant_id", "industry", "state", "average_order_value"]],
        on="tenant_id",
        how="left",
        suffixes=("", "_biz"),
    )
    base = base.merge(identity[["lead_id", "identity_match_group"]], on="lead_id", how="left")

    # Prediction timestamp = lead created_at + 72 hours (early qualification window; strictly prior to outcome)
    lead_created = pd.to_datetime(base["created_at"], utc=True)
    base["prediction_timestamp"] = (lead_created + pd.Timedelta(hours=72)).dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    ev_feats = compute_temporal_event_features(base, events, "prediction_timestamp")
    int_feats = compute_temporal_interaction_features(base, interactions, "prediction_timestamp")
    hist_feats = compute_prior_purchase_history(base, sales, "prediction_timestamp")

    feat_df = base[
        ["lead_id", "tenant_id", "customer_id", "identity_match_group", "prediction_timestamp", "converted", "data_source"]
    ].copy()

    feat_df["business_industry"] = base["industry_biz"].fillna(base["industry"])
    feat_df["business_region"] = base["state_biz"].fillna(base["state"])
    feat_df["lead_source"] = base["source"]
    feat_df["lead_budget"] = np.round(0.5 * (base["budget_min"] + base["budget_max"]), 2)
    aov = np.maximum(base["average_order_value"].to_numpy(dtype=float), 1.0)
    # Product fit score (0..1) measuring alignment between lead budget and business AOV
    ratio = feat_df["lead_budget"].to_numpy(dtype=float) / aov
    feat_df["product_fit"] = np.round(np.clip(1.0 - np.abs(np.log(np.clip(ratio, 0.2, 5.0))) / 1.8, 0.1, 1.0), 4)

    feat_df = (
        feat_df.merge(ev_feats, on="lead_id", how="left")
        .merge(int_feats, on="lead_id", how="left")
        .merge(hist_feats, on="lead_id", how="left")
    )

    feat_df["source_quality"] = feat_df["lead_source"].map(SOURCE_QUALITY_PRIOR).fillna(0.5)
    feat_df["locality_group"] = base["state"].astype(str) + "_" + base["locality"].astype(str)
    feat_df["language_group"] = base["language"]
    feat_df["contacted_flag"] = base["contacted_flag_out"].astype(int)

    # Temporal + group-aware 70/15/15 split
    feat_df["split"] = _assign_temporal_group_splits(feat_df)

    ordered_cols = [
        "lead_id",
        "tenant_id",
        "customer_id",
        "identity_match_group",
        "prediction_timestamp",
        *REQUIRED_INPUT_FEATURES,
        "converted",
        "split",
        "data_source",
    ]
    feat_df = feat_df[ordered_cols]

    leakage_report = run_leakage_checks(feat_df)
    if leakage_report["status"] != "PASS":
        raise RuntimeError(f"Target leakage check failed: {leakage_report['errors']}")

    out_path = PROCESSED_DOMAINS["lead_scoring"] / "lead_features.csv"
    feat_df.to_csv(out_path, index=False)

    # Split diagnostics report
    split_stats = {}
    for sp in ["train", "val", "test"]:
        sub = feat_df[feat_df["split"] == sp]
        split_stats[sp] = {
            "row_count": int(len(sub)),
            "positive_class_count": int((sub["converted"] == 1).sum()),
            "negative_class_count": int((sub["converted"] == 0).sum()),
            "positive_rate": round(float(sub["converted"].mean()), 4),
            "date_min": str(sub["prediction_timestamp"].min()),
            "date_max": str(sub["prediction_timestamp"].max()),
            "data_source_distribution": sub["data_source"].value_counts().to_dict(),
        }

    split_report = {
        "generated_at": utc_now_iso(),
        "output_path": str(out_path),
        "total_confirmed_rows": int(len(feat_df)),
        "pending_excluded_rows": int((outcomes["outcome"] == "pending").sum()),
        "leakage_checks": leakage_report,
        "splits": split_stats,
    }
    write_json(PREPROCESSING_REPORTS_DIR / "lead_scoring_split_report.json", split_report)
    save_feature_schema(
        {
            "lead_scoring_features": REQUIRED_INPUT_FEATURES,
            "target": "converted",
            "excluded_from_features": sorted(BANNED_LEAKAGE_COLUMNS),
            "total_rows": int(len(feat_df)),
        }
    )
    update_processed_dataset_manifest(
        "lead_features",
        {
            "path": str(out_path),
            "row_count": int(len(feat_df)),
            "features": REQUIRED_INPUT_FEATURES,
            "target": "converted",
            "updated_at": utc_now_iso(),
        },
    )
    logger.info("Built lead_features.csv (%d confirmed rows, leakage check PASS).", len(feat_df))
    return split_report


if __name__ == "__main__":
    build_lead_scoring_features()
