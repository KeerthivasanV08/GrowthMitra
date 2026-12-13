"""Pipeline Stage 3: Leakage-safe feature engineering & split generation."""

from __future__ import annotations

from ml.feature_engineering.build_lead_features import build_lead_scoring_features
from ml.graph.account_graph import compute_graph_intent_scores


def main() -> None:
    split_rep = build_lead_scoring_features()
    if split_rep["leakage_checks"]["status"] != "PASS":
        raise SystemExit(1)
    compute_graph_intent_scores()


if __name__ == "__main__":
    main()
