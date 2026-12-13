"""Domain-specific preprocessing pipelines across all 8 GrowthMitra ML domains."""

from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd

from ml.common.manifest import update_processed_dataset_manifest
from ml.common.paths import (
    PREPROCESSING_REPORTS_DIR,
    PROCESSED_DOMAINS,
    RAW_SYNTHETIC_DIR,
    ensure_directories,
)
from ml.common.utils import detect_script, get_logger, normalize_unicode, utc_now_iso, write_json
from ml.preprocessing.cleaning import (
    add_missingness_indicators_and_impute,
    analyze_missingness,
    flag_numeric_outliers,
)
from ml.preprocessing.entity_resolution import resolve_customer_entities
from ml.preprocessing.preprocess_public import run_public_preprocessing

logger = get_logger(__name__)


def preprocess_all_domains() -> Dict[str, Any]:
    ensure_directories()
    report: Dict[str, Any] = {"generated_at": utc_now_iso(), "domains": {}}

    businesses = pd.read_csv(RAW_SYNTHETIC_DIR / "businesses.csv")
    products = pd.read_csv(RAW_SYNTHETIC_DIR / "products.csv")
    leads = pd.read_csv(RAW_SYNTHETIC_DIR / "leads.csv")
    identity = pd.read_csv(RAW_SYNTHETIC_DIR / "customer_identity.csv")
    consent = pd.read_csv(RAW_SYNTHETIC_DIR / "consent.csv")
    outcomes = pd.read_csv(RAW_SYNTHETIC_DIR / "outcomes.csv")
    relationships = pd.read_csv(RAW_SYNTHETIC_DIR / "relationships.csv")
    conversations = pd.read_csv(RAW_SYNTHETIC_DIR / "conversations.csv")
    followup_labels = pd.read_csv(RAW_SYNTHETIC_DIR / "followup_labels.csv")
    brand_stories = pd.read_csv(RAW_SYNTHETIC_DIR / "brand_stories.csv")
    content_posts = pd.read_csv(RAW_SYNTHETIC_DIR / "content_posts.csv")
    market_ref = pd.read_csv(RAW_SYNTHETIC_DIR / "content_market_reference.csv")
    social_cal = pd.read_csv(RAW_SYNTHETIC_DIR / "social_calendar.csv")
    campaigns = pd.read_csv(RAW_SYNTHETIC_DIR / "campaigns.csv")
    assignments = pd.read_csv(RAW_SYNTHETIC_DIR / "campaign_assignments.csv")
    campaign_events = pd.read_csv(RAW_SYNTHETIC_DIR / "campaign_events.csv")
    sales = pd.read_csv(RAW_SYNTHETIC_DIR / "sales.csv")
    lang_samples = pd.read_csv(RAW_SYNTHETIC_DIR / "language_samples.csv")

    # 1. Lead scoring & entity resolution base
    leads_clean = add_missingness_indicators_and_impute(
        leads,
        numeric_cols=["budget_min", "budget_max"],
        categorical_cols=["source", "industry", "locality", "state", "language", "script", "consent_status"],
    )
    res_out = resolve_customer_entities(leads_clean, identity)
    resolved_df = res_out["resolved_df"]
    resolved_df.to_csv(PROCESSED_DOMAINS["lead_scoring"] / "leads_resolved.csv", index=False)
    businesses_clean = add_missingness_indicators_and_impute(
        businesses,
        numeric_cols=["average_order_value", "monthly_lead_volume", "monthly_marketing_budget", "business_age_months"],
        categorical_cols=["industry", "state", "city", "preferred_language"],
    )
    businesses_clean.to_csv(PROCESSED_DOMAINS["lead_scoring"] / "businesses_clean.csv", index=False)
    report["domains"]["lead_scoring_prep"] = {
        "leads_missingness": analyze_missingness(leads),
        "lead_budget_outliers": flag_numeric_outliers(leads_clean, ["budget_min", "budget_max"]),
        "entity_resolution": res_out["summary"],
    }

    # 2. Account graph (consented first-party relationships only)
    con_map = consent.drop_duplicates("lead_id").set_index("lead_id")["consent_status"].to_dict()
    rel_clean = relationships.copy()
    rel_clean["source_consent"] = rel_clean["source_entity_id"].map(con_map).fillna("not_granted")
    rel_clean["target_consent"] = rel_clean["target_entity_id"].map(con_map).fillna("not_granted")
    rel_clean["eligible_for_graph"] = (rel_clean["source_consent"] == "granted") & (
        rel_clean["target_consent"] == "granted"
    )
    rel_clean.to_csv(PROCESSED_DOMAINS["account_graph"] / "relationships_clean.csv", index=False)
    report["domains"]["account_graph"] = {
        "total_relationships": int(len(rel_clean)),
        "consented_eligible_edges": int(rel_clean["eligible_for_graph"].sum()),
    }

    # 3. Follow-up domain
    fu_merged = followup_labels.merge(
        conversations[
            [
                "message_id",
                "conversation_id",
                "tenant_id",
                "lead_id",
                "sender_type",
                "message_text",
                "language",
                "script",
                "timestamp",
                "reply_delay_seconds",
                "channel",
            ]
        ],
        on="message_id",
        how="inner",
    )
    fu_merged["normalized_text"] = fu_merged["message_text"].astype(str).map(normalize_unicode)
    fu_merged["consent_status"] = fu_merged["lead_id"].map(con_map).fillna("not_granted")
    fu_merged.to_csv(PROCESSED_DOMAINS["followup"] / "followup_dataset.csv", index=False)
    report["domains"]["followup"] = {"rows": int(len(fu_merged))}

    # 4. Language domain
    lang_clean = lang_samples.copy()
    lang_clean["normalized_text"] = lang_clean["text"].astype(str).map(normalize_unicode)
    lang_clean["detected_script"] = lang_clean["normalized_text"].map(detect_script)
    lang_clean.to_csv(PROCESSED_DOMAINS["language"] / "language_clean.csv", index=False)
    report["domains"]["language"] = {
        "rows": int(len(lang_clean)),
        "splits": lang_clean["split"].value_counts().to_dict(),
        "languages": lang_clean["language"].value_counts().to_dict(),
    }

    # 5. Content domain (RAG corpus + posts + market reference)
    products_clean = add_missingness_indicators_and_impute(
        products, numeric_cols=["price", "maximum_discount_percentage", "minimum_margin", "available_stock"], categorical_cols=["category", "product_language"]
    )
    products_clean.to_csv(PROCESSED_DOMAINS["content"] / "products_clean.csv", index=False)
    brand_stories[brand_stories["approved_flag"] == True].to_csv(
        PROCESSED_DOMAINS["content"] / "approved_brand_stories.csv", index=False
    )
    content_posts.to_csv(PROCESSED_DOMAINS["content"] / "content_posts_clean.csv", index=False)
    market_ref.to_csv(PROCESSED_DOMAINS["content"] / "market_reference_clean.csv", index=False)
    report["domains"]["content"] = {
        "products": int(len(products_clean)),
        "approved_brand_stories": int((brand_stories["approved_flag"] == True).sum()),
        "content_posts": int(len(content_posts)),
        "market_reference": int(len(market_ref)),
    }

    # 6. Social planner domain
    cal_clean = social_cal.copy()
    cal_clean["event_date"] = pd.to_datetime(cal_clean["event_date"], errors="coerce")
    cal_clean = cal_clean.dropna(subset=["event_date"]).sort_values("event_date")
    cal_clean["event_date"] = cal_clean["event_date"].dt.strftime("%Y-%m-%d")
    cal_clean.to_csv(PROCESSED_DOMAINS["social_planner"] / "calendar_clean.csv", index=False)
    report["domains"]["social_planner"] = {"calendar_events": int(len(cal_clean))}

    # 7. Campaigns domain (preserve exact randomized assignments!)
    campaigns.to_csv(PROCESSED_DOMAINS["campaigns"] / "campaigns_clean.csv", index=False)
    assignments.to_csv(PROCESSED_DOMAINS["campaigns"] / "assignments_clean.csv", index=False)
    campaign_events.to_csv(PROCESSED_DOMAINS["campaigns"] / "campaign_events_clean.csv", index=False)
    report["domains"]["campaigns"] = {
        "campaigns": int(len(campaigns)),
        "assignments": int(len(assignments)),
        "group_distribution": assignments["group_assignment"].value_counts().to_dict(),
    }

    # 8. Analytics domain
    sales_clean = add_missingness_indicators_and_impute(
        sales, numeric_cols=["amount"], categorical_cols=["attribution_source", "verification_status"]
    )
    sales_clean.to_csv(PROCESSED_DOMAINS["analytics"] / "sales_clean.csv", index=False)
    outcomes.to_csv(PROCESSED_DOMAINS["analytics"] / "outcomes_clean.csv", index=False)
    report["domains"]["analytics"] = {
        "sales_rows": int(len(sales_clean)),
        "total_inr_sales": round(float(sales_clean["amount"].sum()), 2),
        "outcomes_distribution": outcomes["outcome"].value_counts().to_dict(),
    }

    # Public dataset preprocessing
    report["public_datasets"] = run_public_preprocessing()

    write_json(PREPROCESSING_REPORTS_DIR / "preprocessing_report.json", report)
    update_processed_dataset_manifest(
        "domain_preprocessing",
        {"status": "completed", "domains": list(report["domains"].keys()), "updated_at": utc_now_iso()},
    )
    logger.info("Completed preprocessing across all 8 domains.")
    return report


if __name__ == "__main__":
    preprocess_all_domains()
