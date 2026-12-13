"""Model 12: Social Content Planner & Multi-Objective Optimizer (Challenges C4 & C5)."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

from ml.common.config import CONFIG
from ml.common.manifest import register_model
from ml.common.paths import ARTIFACT_DOMAINS, PROCESSED_DOMAINS, ensure_directories
from ml.common.schemas import CONTENT_PILLARS
from ml.common.utils import get_logger, utc_now_iso, write_json

logger = get_logger(__name__)


def generate_social_plan(
    tenant_id: str,
    industry: str,
    preferred_language: str,
    horizon_days: int = 14,
    max_posts_per_week: int = 4,
    start_date: str = "2026-08-01",
) -> List[Dict[str, Any]]:
    """Select and schedule diverse, calendar-aware content slots optimizing P = 0.30R + 0.25D + 0.20F + 0.15H + 0.10O."""
    cal = pd.read_csv(PROCESSED_DOMAINS["social_planner"] / "calendar_clean.csv")
    posts = pd.read_csv(PROCESSED_DOMAINS["content"] / "content_posts_clean.csv")

    start_dt = pd.Timestamp(start_date)
    end_dt = start_dt + pd.Timedelta(days=horizon_days)
    cal["dt"] = pd.to_datetime(cal["event_date"])
    win_cal = cal[(cal["dt"] >= start_dt) & (cal["dt"] <= end_dt)].copy()

    # Historical outcome quality per pillar (leads + sales per post, NOT impressions alone)
    tenant_posts = posts[posts["tenant_id"] == tenant_id]
    hist_src = tenant_posts if len(tenant_posts) >= 5 else posts.head(1000)
    pillar_outcome = (
        hist_src.groupby("content_pillar")
        .agg(
            avg_leads=("leads_generated", "mean"),
            avg_sales=("sales_generated", "mean"),
            avg_clicks=("clicks", "mean"),
        )
        .reset_index()
    )
    p_map = {}
    max_q = max(float((pillar_outcome["avg_leads"] + 3.0 * pillar_outcome["avg_sales"]).max()), 1e-6)
    for _, r in pillar_outcome.iterrows():
        q = (float(r["avg_leads"]) + 3.0 * float(r["avg_sales"])) / max_q
        p_map[str(r["content_pillar"])] = min(1.0, q)

    w = CONFIG.planner_weights
    total_slots = max(1, int((horizon_days / 7.0) * max_posts_per_week))
    step_days = max(1, horizon_days // total_slots)

    plan: List[Dict[str, Any]] = []
    recent_pillars: List[str] = []

    for slot_idx in range(total_slots):
        slot_dt = start_dt + pd.Timedelta(days=slot_idx * step_days)
        # Check nearby festival/event relevance within +-2 days
        near = win_cal[(win_cal["dt"] >= slot_dt - pd.Timedelta(days=2)) & (win_cal["dt"] <= slot_dt + pd.Timedelta(days=2))]
        fest_event = near.sort_values("business_relevance", ascending=False).iloc[0] if not near.empty else None
        f_score = float(fest_event["business_relevance"]) if fest_event is not None else 0.25
        fest_pillar = str(fest_event["recommended_content_pillar"]) if fest_event is not None else None

        best_choice = None
        best_score = -1.0
        for pillar in CONTENT_PILLARS:
            r_score = 0.85 if pillar in {"product", "education", "proof"} else 0.75
            # Enforce angle/pillar diversity vs last 2 posts
            d_score = 1.0 if pillar not in recent_pillars[-2:] else 0.20
            f_term = f_score if (fest_pillar is None or pillar == fest_pillar) else f_score * 0.5
            h_score = 0.80 if slot_dt.weekday() in {2, 4, 5} else 0.65
            o_score = p_map.get(pillar, 0.5)

            p_score = (
                w["business_relevance"] * r_score
                + w["angle_diversity"] * d_score
                + w["festival_relevance"] * f_term
                + w["historical_slot"] * h_score
                + w["outcome_quality"] * o_score
            )
            if p_score > best_score:
                best_score = p_score
                best_choice = pillar

        assert best_choice is not None
        recent_pillars.append(best_choice)
        plan.append(
            {
                "slot_date": slot_dt.strftime("%Y-%m-%d"),
                "tenant_id": tenant_id,
                "industry": industry,
                "language": preferred_language,
                "recommended_pillar": best_choice,
                "planning_score": round(best_score, 4),
                "event_hook": str(fest_event["event_name"]) if fest_event is not None else "evergreen_value_slot",
                "event_data_source": str(fest_event["data_source"]) if fest_event is not None else "none",
            }
        )
    return plan


def save_planner_artifacts() -> Dict[str, Any]:
    ensure_directories()
    sample_plan = generate_social_plan(
        tenant_id="TEN_000001",
        industry="Boutique",
        preferred_language="Tamil",
        horizon_days=14,
        max_posts_per_week=4,
        start_date="2026-08-10",
    )
    art_dir = ARTIFACT_DOMAINS["social_planner"]
    cfg = {
        "model_name": "social_content_planner_optimizer",
        "version": CONFIG.model_version,
        "formula": "P = 0.30R + 0.25D + 0.20F + 0.15H + 0.10O",
        "weights": CONFIG.planner_weights,
        "constraints": ["posting_frequency_cap", "angle_pillar_diversity", "language_preference", "downstream_outcome_weighted"],
        "generated_at": utc_now_iso(),
        "sample_14day_plan": sample_plan,
    }
    write_json(art_dir / "planner_config.json", cfg)
    register_model(
        "social_content_planner",
        {
            "model_name": "social_content_planner_optimizer",
            "version": CONFIG.model_version,
            "algorithm": "Constrained Multi-Objective Calendar & Pillar Optimizer",
            "training_timestamp": utc_now_iso(),
            "artifact_path": str(art_dir / "planner_config.json"),
            "evaluation_metrics": {"sample_plan_slots": len(sample_plan), "unique_pillars": len({p["recommended_pillar"] for p in sample_plan})},
        },
    )
    logger.info("Saved Social Content Planner config (%d sample slots).", len(sample_plan))
    return cfg


if __name__ == "__main__":
    save_planner_artifacts()
