# GrowthMitra ML Model Documentation

All metrics below reflect actual observed outputs from `master_evaluation_summary.json`.

## Model 1: Hierarchical Bayesian Prior-Transfer Engine (C1)
- **Problem**: Cold-start conversion probability estimation for MSMEs with sparse history.
- **Formula**: `p | D ~ Beta(alpha_0 + W, beta_0 + L)`, `E[p | D] = (alpha_0 + W) / (alpha_0 + beta_0 + W + L)` with hierarchical industry/region pooling.
- **Observed Test Metrics**: ROC-AUC=0.5194, PR-AUC=0.5052, Brier=0.2506.
- **Limitations**: Prototype priors estimated on synthetic training data; not empirical real-world benchmarks.

## Model 2: LightGBM Lead Conversion Prediction (C1)
- **Algorithm**: LightGBM Binary Classifier + Isotonic Calibration + TreeSHAP explanations.
- **Target**: `converted` (`1=won`, `0=lost`, `pending` excluded) on temporal+group-split `lead_features.csv`.
- **LightGBM Test Metrics**: {'roc_auc': 0.6764, 'pr_auc': 0.6382, 'brier_score': 0.2223, 'precision_at_10pct': 0.7444, 'recall_at_10pct': 0.1512, 'precision_at_20pct': 0.6713, 'recall_at_20pct': 0.2727, 'top_decile_lift': 1.5117, 'confusion_matrix_at_0_5': [[895, 912], [372, 1381]], 'calibration_curve': {'fraction_of_positives': [0.2512, 0.3409, 0.5235, 0.5887, 0.5878, 0.7574], 'mean_predicted_value': [0.2136, 0.3707, 0.5113, 0.5811, 0.621, 0.7818]}}
- **Industry-Prior Baseline Test Metrics**: {'roc_auc': 0.4951, 'pr_auc': 0.4876, 'brier_score': 0.2504, 'precision_at_10pct': 0.4635, 'recall_at_10pct': 0.0941, 'precision_at_20pct': 0.4817, 'recall_at_20pct': 0.1957, 'top_decile_lift': 0.9413, 'confusion_matrix_at_0_5': [[1807, 0], [1753, 0]], 'calibration_curve': {'fraction_of_positives': [0.5108, 0.4836, 0.4889, 0.4381, 0.5255, 0.4958, 0.4937, 0.4632], 'mean_predicted_value': [0.4604, 0.4653, 0.4662, 0.4799, 0.4835, 0.4856, 0.4888, 0.4904]}}
- **Rules-Only Baseline Test Metrics**: {'roc_auc': 0.5608, 'pr_auc': 0.5307, 'brier_score': 0.2504, 'precision_at_10pct': 0.514, 'recall_at_10pct': 0.1044, 'precision_at_20pct': 0.5407, 'recall_at_20pct': 0.2196, 'top_decile_lift': 1.0438, 'confusion_matrix_at_0_5': [[1553, 254], [1483, 270]], 'calibration_curve': {'fraction_of_positives': [0.4067, 0.3933, 0.4664, 0.5315, 0.5056, 0.5348, 0.591, 0.5101], 'mean_predicted_value': [0.3662, 0.3976, 0.4176, 0.4367, 0.454, 0.4716, 0.4922, 0.5867]}}
- **Artifact**: `data/artifacts/lead_scoring/lightgbm_model.pkl`

## Model 3: Fit, Intent & Confidence Engine (C1, C2)
- **Formula**: `LeadScore = 0.45*Fit + 0.55*Intent`; `Confidence_data = 1 - exp(-n_eff / 2.5)`.
- **Tiers**: `Hot`, `Warm`, `Cold`, `Unclear` (insufficient evidence produces `Unclear`).
- **Validation Tier Calibration**: {'Cold': {'count': 160, 'conversion_rate': 0.4938, 'avg_confidence': 58.7725}, 'Hot': {'count': 9, 'conversion_rate': 0.5556, 'avg_confidence': 77.6033}, 'Unclear': {'count': 3048, 'conversion_rate': 0.4751, 'avg_confidence': 24.3349}, 'Warm': {'count': 526, 'conversion_rate': 0.5057, 'avg_confidence': 63.8361}}

## Model 4: Neo4j Account-Graph Intent Engine (C2)
- **Formula**: `G_i = sum(w_ij * I_j(0) * exp(-lambda * t))` over consented first-party edges only.
- **Observed Graph Stats**: Consented edges=16766, Nodes=18117, Boosted leads=8451.
- **Deployment**: Includes Neo4j Cypher import/query templates plus NetworkX parity fallback when Neo4j is unconfigured.

## Model 5: Treatment-Bias Correction via Stabilized IPW (C2)
- **Treatment**: `contacted_flag` (`T`), Propensity `e(X) = P(T=1|X)` via LogisticRegression, stabilized weights clipped `[0.1, 10.0]`.
- **Observed Metrics**: Propensity ROC-AUC=0.6791, ESS=24313.0/26766, All numeric covariates balanced (<0.1 SMD)=True.
- **Limitation**: Cannot eliminate unobserved confounding without randomized exploration.

## Model 6 & 7: Multilingual Intent & Sentiment Classifiers (C3, C5)
- **Algorithm**: Word (1-2) + Char_wb (3-5) TF-IDF + Calibrated LogisticRegression + MuRIL adapter interface.
- **Intent Test Macro-F1**: 0.9706 | Per-language: {'English': 1.0, 'Hindi': 0.8178, 'Hinglish': 1.0, 'Tamil': 1.0, 'Tanglish': 1.0}
- **Tanglish Independent Test Macro-F1**: 1.0
- **Sentiment Test Macro-F1**: 0.5403 | Per-language: {'English': 0.4438, 'Hindi': 0.3599, 'Hinglish': 0.8444, 'Tamil': 0.4581, 'Tanglish': 0.6054}
- **Compliance Guard**: `unsubscribe` keywords and predictions trigger deterministic suppression.

## Model 8: Follow-Up Fatigue Governor & Classifier (C3, C6)
- **Rule Formula**: `F = 100 * (0.25D + 0.20M + 0.20R + 0.20V + 0.15S)`.
- **Supervised Fatigue Classifier Test Macro-F1**: 0.9812
- **Hard Compliance Checks**: {'withdrawn_consent_blocked': True, 'quiet_hours_blocked': True, 'deterministic_unsubscribe_suppressed': True}

## Model 9: Language & Code-Mixed Processing (C5)
- **Capabilities**: Unicode block script ID, Tamil/Hindi/Tanglish/Hinglish token normalization, BHASHINI ASR adapter.
- **Artifact**: `data/artifacts/language/language_config.json`

## Model 10 & 11: Content Novelty Engine & Brand RAG Claim Verifier (C4)
- **Formula**: `Novelty(d) = 100 * (1 - max_cosine_similarity)` against market reference and tenant recent posts separately.
- **Observed Novelty Metrics**: {'evaluated_at': '2026-12-13T08:06:18Z', 'evaluated_posts': 4000, 'market_reference_size': 4000, 'mean_novelty_vs_market': 67.85, 'p10_novelty_vs_market': 46.19, 'mean_novelty_vs_own_posts': 96.66, 'low_novelty_flagged_lt_35': 112}
- **Claim Verifier Checks**: {'rag_stories_retrieved': 0, 'valid_draft_passed': True, 'prohibited_draft_flagged': True, 'flagged_violations_sample': ['DISCOUNT_EXCEEDS_MAX_14.4PCT', 'DRAFT_CLAIMS_UNAUTHORIZED_DISCOUNT_95.0PCT', 'PROHIBITED_CLAIM_DETECTED']}

## Model 12: Social Content Planner Optimizer (C4, C5)
- **Formula**: `P = 0.30R + 0.25D + 0.20F + 0.15H + 0.10O` optimizing downstream leads/sales & angle diversity.
- **Artifact**: `data/artifacts/social_planner/planner_config.json`

## Model 13 & 14: Campaign Experiment Designer & Causal Uplift Analytics (C7)
- **Design**: Consent pre-flight + SHA-256 seeded treatment/control holdout randomization.
- **Observed Uplift**: {'treatment_conversions': 2801, 'control_conversions': 301, 'treatment_cr': 0.1422, 'control_cr': 0.0772, 'incremental_lift': 0.065, 'relative_lift_pct': 84.2, 'standard_error': 0.00495, 'wald_95_ci': [0.0553, 0.0747], 'newcombe_wilson_95_ci': [0.055, 0.0744], 'two_sided_p_value': 0.0}
- **Observed Revenue Uplift (INR)**: {'treatment_total_revenue': 23304641.73, 'control_total_revenue': 2346900.17, 'incremental_revenue_inr': 11448552.31}
- **Offline-to-Online Attribution**: {'treatment_online_conversions': 1737, 'treatment_offline_conversions': 1064, 'control_online_conversions': 170, 'control_offline_conversions': 131}

## Fairness Evaluation (Language, Region, Lead Source)
- **Language ROC-AUC Disparity**: 0.0459 | Max Calibration Gap: 0.0602
- **Region ROC-AUC Disparity**: 0.0714 | Max Calibration Gap: 0.0329
- **Source ROC-AUC Disparity**: 0.1041 | Max Calibration Gap: 0.0446

Total models registered in `model_registry.json`: **10**.
