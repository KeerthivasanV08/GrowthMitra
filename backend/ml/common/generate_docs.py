"""Generate DATA_DICTIONARY.md, DATA_COLLECTION.md, and MODEL_DOCUMENTATION.md from live metadata & evaluation reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from ml.common.config import CONFIG
from ml.common.manifest import DATASET_MANIFEST_PATH, MODEL_REGISTRY_PATH
from ml.common.paths import BACKEND_ROOT, EVALUATION_REPORTS_DIR, RAW_SYNTHETIC_DIR
from ml.common.schemas import DATASET_SCHEMAS
from ml.common.utils import read_json


def generate_data_dictionary() -> Path:
    lines = [
        "# GrowthMitra Data Dictionary",
        "",
        "Covers all 21 synthetic primary datasets inside `backend/data/raw/synthetic/`.",
        "",
    ]
    for idx, (name, schema) in enumerate(DATASET_SCHEMAS.items(), start=1):
        csv_path = RAW_SYNTHETIC_DIR / schema.filename
        actual_rows = 0
        sample_row: Dict[str, Any] = {}
        if csv_path.exists():
            df_head = pd.read_csv(csv_path, nrows=3, keep_default_na=False)
            sample_row = df_head.iloc[0].to_dict() if len(df_head) > 0 else {}
            with csv_path.open("r", encoding="utf-8") as f:
                actual_rows = max(sum(1 for _ in f) - 1, 0)

        fk_str = ", ".join(f"`{k}` -> `{v[0]}.{v[1]}`" for k, v in schema.foreign_keys.items()) or "None"
        prov = "Curated Indian 2026 calendar + synthetic local MSME events" if name == "social_calendar" else "Synthetic MSME prototype generator (`data_source=synthetic`)"

        lines.extend(
            [
                f"## {idx}. `{schema.filename}`",
                "",
                f"- **Purpose**: {schema.description}",
                f"- **Minimum Row Count**: {schema.min_rows:,} (Actual generated: **{actual_rows:,}**)",
                f"- **Primary Key**: `{schema.primary_key}`",
                f"- **Foreign Keys**: {fk_str}",
                f"- **Source & Provenance**: {prov}",
                "",
                "| Column | Type | Nullable | Allowed Values / Constraints | Example Value |",
                "|---|---|---|---|---|",
            ]
        )
        for col in schema.columns:
            dtype = schema.dtypes.get(col, "str")
            nullable = "No" if col in schema.non_nullable else "Yes"
            allowed = ", ".join(schema.allowed_values[col]) if col in schema.allowed_values else "-"
            ex = str(sample_row.get(col, "")).replace("|", "\\|")
            if len(ex) > 55:
                ex = ex[:52] + "..."
            lines.append(f"| `{col}` | `{dtype}` | {nullable} | {allowed} | `{ex}` |")
        lines.append("")

    out_path = BACKEND_ROOT / "DATA_DICTIONARY.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def generate_data_collection_doc() -> Path:
    manifest = read_json(DATASET_MANIFEST_PATH, default={})
    pub = manifest.get("public_datasets", {})
    syn = manifest.get("synthetic_datasets", {})

    lines = [
        "# GrowthMitra Data Collection & Provenance Guide",
        "",
        "## 1. Public Datasets Attempted",
        "",
        "| Key | Dataset Name | Status | Original Rows | Licence | Notes / Manual Acquisition |",
        "|---|---|---|---:|---|---|",
    ]
    for key, info in pub.items():
        rows = info.get("original_row_count")
        rows_str = f"{rows:,}" if isinstance(rows, int) else "N/A"
        note = info.get("reason") or info.get("manual_acquisition_instructions") or "Downloaded & verified"
        lines.append(
            f"| `{key}` | {info.get('dataset_name', key)} | `{info.get('status')}` | {rows_str} | {info.get('licence', '')} | {note} |"
        )

    lines.extend(
        [
            "",
            "## 2. Provenance & Separation Policy",
            "",
            "- Public datasets are **never** inflated, duplicated, or disguised as synthetic MSME records.",
            "- Every table carries an explicit `data_source` provenance column (`uci_bank_marketing`, `curated_public_calendar`, or `synthetic`).",
            "- UCI Bank Marketing (`45,211` rows) is preprocessed independently (`data/processed/campaigns/bank_marketing_clean.csv`) with `duration` excluded from pre-call prediction.",
            "- Google Dakshina (`1,915.3 MB`) exceeds the 150 MB repository/Render auto-download cap and is documented for optional offline acquisition.",
            "- UCI Online Retail timed out against the UCI CDN during automated acquisition; manual placement instructions are recorded in `dataset_manifest.json`.",
            "- BHASHINI ASR/TTS requires valid API credentials (`BHASHINI_USER_ID`, `BHASHINI_API_KEY`) in `.env`.",
            "",
            "## 3. Synthetic MSME Generation Strategy",
            "",
            f"- Deterministic seed: `{CONFIG.seed}` across 21 interconnected tables (`>= {CONFIG.min_synthetic_rows:,}` rows each).",
            f"- Generated datasets tracked: **{len(syn)}**.",
            "- Preserves cross-table referential integrity, temporal ordering (`created_at` -> events -> outcomes -> sales), and hard DPDP consent rules (no non-consented lead assigned to marketing treatment).",
            "- **Limitations**: Synthetic records model realistic Indian MSME distributions and code-mixed Tamil/Hindi/Tanglish/Hinglish phrasing, but require calibration on live tenant outcomes during pilot deployment.",
            "",
        ]
    )
    out_path = BACKEND_ROOT / "DATA_COLLECTION.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def generate_model_documentation() -> Path:
    eval_sum = read_json(EVALUATION_REPORTS_DIR / "master_evaluation_summary.json", default={})
    registry = read_json(MODEL_REGISTRY_PATH, default={}).get("models", {})
    ipw_w = read_json(BACKEND_ROOT / "data" / "artifacts" / "lead_scoring" / "weighting_report.json", default={})
    ipw_b = read_json(BACKEND_ROOT / "data" / "artifacts" / "lead_scoring" / "balance_report.json", default={})
    graph_s = read_json(BACKEND_ROOT / "data" / "artifacts" / "lead_scoring" / "graph_intent_summary.json", default={})

    ls_comp = eval_sum.get("lead_scoring", {}).get("lead_scoring_model_comparison", {}).get("models", {})
    bay_test = eval_sum.get("lead_scoring", {}).get("bayesian_prior_evaluation", {}).get("test", {})
    lang_eval = eval_sum.get("language", {})
    fu_eval = eval_sum.get("followup", {})
    nov_eval = eval_sum.get("novelty_and_rag", {}).get("novelty_metrics", {})
    up_eval = eval_sum.get("campaign_uplift", {})
    fair_eval = eval_sum.get("fairness", {})

    lines = [
        "# GrowthMitra ML Model Documentation",
        "",
        "All metrics below reflect actual observed outputs from `master_evaluation_summary.json`.",
        "",
        "## Model 1: Hierarchical Bayesian Prior-Transfer Engine (C1)",
        "- **Problem**: Cold-start conversion probability estimation for MSMEs with sparse history.",
        "- **Formula**: `p | D ~ Beta(alpha_0 + W, beta_0 + L)`, `E[p | D] = (alpha_0 + W) / (alpha_0 + beta_0 + W + L)` with hierarchical industry/region pooling.",
        f"- **Observed Test Metrics**: ROC-AUC={bay_test.get('roc_auc')}, PR-AUC={bay_test.get('pr_auc')}, Brier={bay_test.get('brier_score')}.",
        "- **Limitations**: Prototype priors estimated on synthetic training data; not empirical real-world benchmarks.",
        "",
        "## Model 2: LightGBM Lead Conversion Prediction (C1)",
        "- **Algorithm**: LightGBM Binary Classifier + Isotonic Calibration + TreeSHAP explanations.",
        "- **Target**: `converted` (`1=won`, `0=lost`, `pending` excluded) on temporal+group-split `lead_features.csv`.",
        f"- **LightGBM Test Metrics**: {ls_comp.get('lightgbm_calibrated')}",
        f"- **Industry-Prior Baseline Test Metrics**: {ls_comp.get('industry_prior_baseline')}",
        f"- **Rules-Only Baseline Test Metrics**: {ls_comp.get('rules_only_baseline')}",
        "- **Artifact**: `data/artifacts/lead_scoring/lightgbm_model.pkl`",
        "",
        "## Model 3: Fit, Intent & Confidence Engine (C1, C2)",
        f"- **Formula**: `LeadScore = {CONFIG.fit_weight}*Fit + {CONFIG.intent_weight}*Intent`; `Confidence_data = 1 - exp(-n_eff / {CONFIG.confidence_k})`.",
        "- **Tiers**: `Hot`, `Warm`, `Cold`, `Unclear` (insufficient evidence produces `Unclear`).",
        f"- **Validation Tier Calibration**: {eval_sum.get('lead_scoring', {}).get('fit_intent_confidence_calibration', {}).get('validation_tier_calibration')}",
        "",
        "## Model 4: Neo4j Account-Graph Intent Engine (C2)",
        "- **Formula**: `G_i = sum(w_ij * I_j(0) * exp(-lambda * t))` over consented first-party edges only.",
        f"- **Observed Graph Stats**: Consented edges={graph_s.get('total_consented_edges_used')}, Nodes={graph_s.get('graph_nodes')}, Boosted leads={graph_s.get('leads_with_nonzero_graph_intent')}.",
        "- **Deployment**: Includes Neo4j Cypher import/query templates plus NetworkX parity fallback when Neo4j is unconfigured.",
        "",
        "## Model 5: Treatment-Bias Correction via Stabilized IPW (C2)",
        "- **Treatment**: `contacted_flag` (`T`), Propensity `e(X) = P(T=1|X)` via LogisticRegression, stabilized weights clipped `[0.1, 10.0]`.",
        f"- **Observed Metrics**: Propensity ROC-AUC={ipw_w.get('propensity_roc_auc')}, ESS={ipw_w.get('effective_sample_size')}/{ipw_w.get('total_records')}, All numeric covariates balanced (<0.1 SMD)={ipw_b.get('all_numeric_balanced_lt_0_1')}.",
        "- **Limitation**: Cannot eliminate unobserved confounding without randomized exploration.",
        "",
        "## Model 6 & 7: Multilingual Intent & Sentiment Classifiers (C3, C5)",
        "- **Algorithm**: Word (1-2) + Char_wb (3-5) TF-IDF + Calibrated LogisticRegression + MuRIL adapter interface.",
        f"- **Intent Test Macro-F1**: {lang_eval.get('intent_macro_f1')} | Per-language: {lang_eval.get('intent_report', {}).get('per_language_macro_f1')}",
        f"- **Tanglish Independent Test Macro-F1**: {lang_eval.get('tanglish_intent_macro_f1')}",
        f"- **Sentiment Test Macro-F1**: {lang_eval.get('sentiment_macro_f1')} | Per-language: {lang_eval.get('sentiment_report', {}).get('per_language_macro_f1')}",
        "- **Compliance Guard**: `unsubscribe` keywords and predictions trigger deterministic suppression.",
        "",
        "## Model 8: Follow-Up Fatigue Governor & Classifier (C3, C6)",
        "- **Rule Formula**: `F = 100 * (0.25D + 0.20M + 0.20R + 0.20V + 0.15S)`.",
        f"- **Supervised Fatigue Classifier Test Macro-F1**: {fu_eval.get('classifier_evaluation', {}).get('evaluation_metrics', {}).get('test_fatigue_macro_f1')}",
        f"- **Hard Compliance Checks**: {fu_eval.get('compliance_override_checks')}",
        "",
        "## Model 9: Language & Code-Mixed Processing (C5)",
        "- **Capabilities**: Unicode block script ID, Tamil/Hindi/Tanglish/Hinglish token normalization, BHASHINI ASR adapter.",
        "- **Artifact**: `data/artifacts/language/language_config.json`",
        "",
        "## Model 10 & 11: Content Novelty Engine & Brand RAG Claim Verifier (C4)",
        "- **Formula**: `Novelty(d) = 100 * (1 - max_cosine_similarity)` against market reference and tenant recent posts separately.",
        f"- **Observed Novelty Metrics**: {nov_eval}",
        f"- **Claim Verifier Checks**: {eval_sum.get('novelty_and_rag', {}).get('rag_claim_verification_checks')}",
        "",
        "## Model 12: Social Content Planner Optimizer (C4, C5)",
        "- **Formula**: `P = 0.30R + 0.25D + 0.20F + 0.15H + 0.10O` optimizing downstream leads/sales & angle diversity.",
        "- **Artifact**: `data/artifacts/social_planner/planner_config.json`",
        "",
        "## Model 13 & 14: Campaign Experiment Designer & Causal Uplift Analytics (C7)",
        "- **Design**: Consent pre-flight + SHA-256 seeded treatment/control holdout randomization.",
        f"- **Observed Uplift**: {up_eval.get('conversion_uplift')}",
        f"- **Observed Revenue Uplift (INR)**: {up_eval.get('revenue_uplift_inr')}",
        f"- **Offline-to-Online Attribution**: {up_eval.get('offline_to_online_attribution')}",
        "",
        "## Fairness Evaluation (Language, Region, Lead Source)",
        f"- **Language ROC-AUC Disparity**: {fair_eval.get('by_language', {}).get('roc_auc_disparity')} | Max Calibration Gap: {fair_eval.get('by_language', {}).get('max_calibration_gap')}",
        f"- **Region ROC-AUC Disparity**: {fair_eval.get('by_region', {}).get('roc_auc_disparity')} | Max Calibration Gap: {fair_eval.get('by_region', {}).get('max_calibration_gap')}",
        f"- **Source ROC-AUC Disparity**: {fair_eval.get('by_source', {}).get('roc_auc_disparity')} | Max Calibration Gap: {fair_eval.get('by_source', {}).get('max_calibration_gap')}",
        "",
        f"Total models registered in `model_registry.json`: **{len(registry)}**.",
        "",
    ]
    out_path = BACKEND_ROOT / "MODEL_DOCUMENTATION.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def generate_all_docs() -> None:
    p1 = generate_data_dictionary()
    p2 = generate_data_collection_doc()
    p3 = generate_model_documentation()
    print(f"Generated docs: {p1.name}, {p2.name}, {p3.name}")


if __name__ == "__main__":
    generate_all_docs()
