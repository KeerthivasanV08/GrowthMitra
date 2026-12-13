"""Central orchestrator for generating all 21 GrowthMitra synthetic datasets in dependency order."""

from __future__ import annotations

import argparse
from typing import Any, Dict

import pandas as pd

from ml.common.config import CONFIG
from ml.common.manifest import update_synthetic_dataset_manifest
from ml.common.paths import DATASET_REPORTS_DIR, RAW_SYNTHETIC_DIR, ensure_directories
from ml.common.schemas import DATASET_SCHEMAS
from ml.common.utils import get_logger, utc_now_iso, write_json
from ml.data_generation import (
    generate_audit_events,
    generate_brand_stories,
    generate_businesses,
    generate_campaign_assignments,
    generate_campaign_events,
    generate_campaigns,
    generate_consent,
    generate_content_posts,
    generate_conversations,
    generate_customer_identity,
    generate_followup_labels,
    generate_interactions,
    generate_language_samples,
    generate_lead_events,
    generate_leads,
    generate_market_reference,
    generate_outcomes,
    generate_products,
    generate_relationships,
    generate_sales,
    generate_social_calendar,
)
from ml.validation.validate_datasets import run_validation

logger = get_logger(__name__)


def _save_and_record(name: str, df: pd.DataFrame, seed: int) -> pd.DataFrame:
    schema = DATASET_SCHEMAS[name]
    out_path = RAW_SYNTHETIC_DIR / schema.filename
    df.to_csv(out_path, index=False)
    update_synthetic_dataset_manifest(
        name,
        {
            "filename": schema.filename,
            "path": str(out_path),
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
            "columns": list(df.columns),
            "schema_version": CONFIG.dataset_version,
            "seed": seed,
            "data_source": "synthetic" if name != "social_calendar" else "curated_public_calendar + synthetic",
            "generated_at": utc_now_iso(),
        },
    )
    logger.info("Saved %-26s -> %d rows", schema.filename, len(df))
    return df


def run_all_generation(num_rows: int = CONFIG.default_synthetic_rows, seed: int = CONFIG.seed) -> Dict[str, Any]:
    ensure_directories()
    logger.info("Starting synthetic dataset generation (target >= %d rows per CSV, seed=%d)...", num_rows, seed)

    businesses = _save_and_record("businesses", generate_businesses.generate(num_rows=num_rows, seed=seed), seed)
    products = _save_and_record("products", generate_products.generate(businesses, num_rows=num_rows, seed=seed + 1), seed + 1)
    leads = _save_and_record("leads", generate_leads.generate(businesses, num_rows=num_rows, seed=seed + 2), seed + 2)
    _save_and_record("customer_identity", generate_customer_identity.generate(leads, num_rows=num_rows, seed=seed + 3), seed + 3)
    consent = _save_and_record("consent", generate_consent.generate(leads, num_rows=num_rows, seed=seed + 4), seed + 4)
    campaigns = _save_and_record("campaigns", generate_campaigns.generate(businesses, num_rows=num_rows, seed=seed + 5), seed + 5)
    assignments = _save_and_record(
        "campaign_assignments",
        generate_campaign_assignments.generate(leads, campaigns, consent, num_rows=num_rows, seed=seed + 6),
        seed + 6,
    )
    _save_and_record("lead_events", generate_lead_events.generate(leads, campaigns, num_rows=num_rows, seed=seed + 7), seed + 7)
    _save_and_record("interactions", generate_interactions.generate(leads, num_rows=num_rows, seed=seed + 8), seed + 8)
    outcomes = _save_and_record("outcomes", generate_outcomes.generate(leads, num_rows=num_rows, seed=seed + 9), seed + 9)
    _save_and_record("relationships", generate_relationships.generate(leads, num_rows=num_rows, seed=seed + 10), seed + 10)
    conversations = _save_and_record(
        "conversations", generate_conversations.generate(leads, campaigns, num_rows=num_rows, seed=seed + 11), seed + 11
    )
    _save_and_record(
        "followup_labels", generate_followup_labels.generate(conversations, num_rows=num_rows, seed=seed + 12), seed + 12
    )
    _save_and_record("brand_stories", generate_brand_stories.generate(businesses, num_rows=num_rows, seed=seed + 13), seed + 13)
    _save_and_record(
        "content_posts", generate_content_posts.generate(businesses, campaigns, num_rows=num_rows, seed=seed + 14), seed + 14
    )
    _save_and_record(
        "content_market_reference", generate_market_reference.generate(num_rows=num_rows, seed=seed + 15), seed + 15
    )
    _save_and_record("social_calendar", generate_social_calendar.generate(num_rows=num_rows, seed=seed + 16), seed + 16)
    _save_and_record(
        "campaign_events",
        generate_campaign_events.generate(assignments, campaigns, leads, num_rows=num_rows, seed=seed + 17),
        seed + 17,
    )
    _save_and_record("sales", generate_sales.generate(outcomes, campaigns, leads, num_rows=num_rows, seed=seed + 18), seed + 18)
    _save_and_record("audit_events", generate_audit_events.generate(leads, num_rows=num_rows, seed=seed + 19), seed + 19)
    _save_and_record("language_samples", generate_language_samples.generate(num_rows=num_rows, seed=seed + 20), seed + 20)

    # Free intermediate refs after validating
    del products
    val_report = run_validation(RAW_SYNTHETIC_DIR, min_rows=min(num_rows, CONFIG.min_synthetic_rows) if num_rows < CONFIG.min_synthetic_rows else CONFIG.min_synthetic_rows)

    gen_report = {
        "generated_at": utc_now_iso(),
        "seed": seed,
        "requested_rows": num_rows,
        "validation_status": val_report["overall_status"],
        "row_counts": {k: v["row_count"] for k, v in val_report["datasets"].items()},
        "cross_dataset_invariant_errors": val_report["cross_dataset_invariant_errors"],
    }
    write_json(DATASET_REPORTS_DIR / "generation_report.json", gen_report)
    if val_report["overall_status"] != "PASS":
        raise RuntimeError(f"Generated datasets failed validation: {val_report['cross_dataset_invariant_errors']}")
    return gen_report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate all 21 GrowthMitra synthetic datasets.")
    parser.add_argument("--rows", type=int, default=CONFIG.default_synthetic_rows)
    parser.add_argument("--seed", type=int, default=CONFIG.seed)
    args = parser.parse_args()
    rep = run_all_generation(num_rows=args.rows, seed=args.seed)
    print(f"Generation & validation {rep['validation_status']}: {len(rep['row_counts'])} datasets generated.")
