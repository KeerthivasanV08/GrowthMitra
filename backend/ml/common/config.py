"""Centralized configurable settings for GrowthMitra Data & ML pipelines."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict


@dataclass(frozen=True)
class PipelineConfig:
    seed: int = int(os.getenv("GROWTHMITRA_SEED", "42"))
    default_synthetic_rows: int = int(os.getenv("GROWTHMITRA_SYNTHETIC_ROWS", "32000"))
    min_synthetic_rows: int = 30000
    dataset_version: str = "1.0.0"
    record_version: str = "v1.0"
    feature_version: str = "feat_v1.0"
    model_version: str = "model_v1.0"

    # Lead scoring Fit / Intent / Confidence prototype weights (configurable, not hard-coded truths)
    fit_weight: float = 0.45
    intent_weight: float = 0.55
    confidence_k: float = 2.5

    # Fatigue engine prototype weights
    fatigue_weights: Dict[str, float] = field(
        default_factory=lambda: {
            "reply_delay": 0.25,
            "message_volume": 0.20,
            "repeated_unanswered": 0.20,
            "deferral_signal": 0.20,
            "channel_switch": 0.15,
        }
    )

    # Social planner prototype weights
    planner_weights: Dict[str, float] = field(
        default_factory=lambda: {
            "business_relevance": 0.30,
            "angle_diversity": 0.25,
            "festival_relevance": 0.20,
            "historical_slot": 0.15,
            "outcome_quality": 0.10,
        }
    )

    # Compliance guardrails (India IST)
    quiet_hours_start: int = int(os.getenv("QUIET_HOURS_START", "21"))
    quiet_hours_end: int = int(os.getenv("QUIET_HOURS_END", "9"))
    weekly_contact_cap: int = int(os.getenv("WEEKLY_CONTACT_CAP", "3"))

    # Train/Val/Test proportions
    train_ratio: float = 0.70
    val_ratio: float = 0.15
    test_ratio: float = 0.15


CONFIG = PipelineConfig()
