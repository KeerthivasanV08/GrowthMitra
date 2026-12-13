"""Evaluation runner for Campaign Causal Uplift & Experimentation."""

from __future__ import annotations

from typing import Any, Dict

from ml.experiments.causal_uplift import evaluate_causal_uplift


def run_evaluation() -> Dict[str, Any]:
    return evaluate_causal_uplift()


if __name__ == "__main__":
    run_evaluation()
