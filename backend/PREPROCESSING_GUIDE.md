# GrowthMitra Preprocessing & Feature Engineering Guide

## 1. Pipeline Overview

All preprocessing and feature engineering scripts follow the leakage-safe sequence:

`Raw Data -> Schema Validation -> Cleaning -> Entity Resolution -> Temporal Feature Engineering -> Label Generation -> Temporal+Group Splitting -> Processed Data`

All paths resolve relative to `backend/` via `pathlib.Path` in `ml/common/paths.py`.

## 2. Cleaning & Missingness Handling (`ml/preprocessing/cleaning.py`)

- **No blind row deletion**: Missing values are analyzed via `analyze_missingness()` and preserved using missingness indicator columns (`<col>_is_missing`) plus median/mode/`unknown` imputation (`add_missingness_indicators_and_impute()`).
- **Outlier checks**: Numeric fields (`budget_min`, `budget_max`) are audited via robust MAD z-scores (`z > 4.5`) without dropping legitimate high-value MSME B2B/festive orders.
- **Timestamp & text normalization**: Timestamps are normalized to UTC ISO-8601; multilingual texts undergo Unicode NFKC normalization and deterministic Unicode block script detection (`Latin`, `Devanagari`, `Tamil`, `Mixed_Tamil_Latin`, `Mixed_Devanagari_Latin`).

## 3. Privacy-Preserving Entity Resolution (`ml/preprocessing/entity_resolution.py`)

- Raw mobile numbers and personal emails are **never** stored in ML tables.
- Identity matching uses deterministic SHA-256 `pseudonymous_identity_key` values and exact CRM/hash IDs.
- Transliteration-aware fuzzy matching (`normalize_indic_transliteration()`) assists name/token normalization, while uncertain matches (`match_confidence < 0.88`) are flagged (`needs_manual_review = True`).
- Two individuals are **never** merged solely on name or locality similarity.

## 4. Temporal Feature Engineering & Target Leakage Prevention (`ml/feature_engineering/`)

- Every lead in `lead_features.csv` is evaluated at `prediction_timestamp = created_at + 72 hours`.
- Event counts (`enquiry_count`, `price_request_count`, `quotation_request_count`, `brochure_request_count`, `callback_request_count`, `referral_signal`) and interaction metrics (`days_since_last_interaction`, `average_response_time`, `median_response_time`, `reply_rate`, `engagement_frequency`) filter strictly to records with `timestamp <= prediction_timestamp`.
- `purchase_history` counts only verified sales for the same `customer_id` occurring strictly **before** `lead.created_at`.
- **Banned future columns** (`outcome_date`, `conversion_value`, `status`, `final_status`, `future_sales_amount`, `label_timestamp`, `outcome`) are explicitly verified absent by `run_leakage_checks()`.

## 5. Label Generation & Dataset Splitting

- **Lead Scoring**: Confirmed `won` -> `1`, confirmed `lost` -> `0`. All `pending` outcomes are excluded from binary supervised training.
- **Temporal + Group-Aware Split**: `70% train / 15% val / 15% test` sorted by earliest `customer_id` prediction timestamp, guaranteeing **zero** `customer_id` or `identity_match_group` overlap across splits (`lead_scoring_split_report.json`).
- **Language Models**: `language_samples.csv` partitions templates, items, and cities strictly across `train` / `val` / `test`, including an independent `native_speaker_reviewed_synthetic` Tanglish/Hinglish test slice.
- **Campaign Experiments**: Pre-existing randomized `treatment` / `control` / `ineligible` assignments are preserved verbatim without re-randomization.
