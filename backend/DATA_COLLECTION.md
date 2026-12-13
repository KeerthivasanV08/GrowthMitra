# GrowthMitra Data Collection & Provenance Guide

## 1. Public Datasets Attempted

| Key | Dataset Name | Status | Original Rows | Licence | Notes / Manual Acquisition |
|---|---|---|---:|---|---|
| `bank_marketing` | UCI Bank Marketing Dataset | `downloaded` | 45,211 | CC BY 4.0 | Download bank+marketing.zip from https://archive.ics.uci.edu/dataset/222/bank+marketing and extract into data/raw/public/bank_marketing/. |
| `online_retail` | UCI Online Retail Dataset | `download_failed` | N/A | CC BY 4.0 | Download exceeded 25s wall-clock cap (0.39 MB received). |
| `dakshina` | Google Dakshina Dataset | `skipped_oversized_for_repo` | N/A | CC BY-SA 4.0 | Remote archive is 1915.3 MB (> 150 MB auto-download cap for Render/Git hygiene). |
| `indiclid` | AI4Bharat IndicLID | `download_failed` | N/A | MIT License | HTTP 404 from https://raw.githubusercontent.com/AI4Bharat/IndicLID/main/README.md |
| `sentimix` | SemEval-2020 Task 9 SentiMix (Hinglish) | `download_failed` | N/A | Research / Competition Terms (SemEval-2020 Task 9) | HTTP 404 from https://raw.githubusercontent.com/SentiMix/SentiMix/master/README.md |
| `other_approved_sources` | AI4Bharat IndicNLP / IndicTrans2 / BHASHINI References | `manual_or_api_required` | N/A | IndicNLP/IndicTrans2: MIT; BHASHINI: Government of India API Terms (API Key Required) | External API credentials or manual installation required (not auto-downloaded). |

## 2. Provenance & Separation Policy

- Public datasets are **never** inflated, duplicated, or disguised as synthetic MSME records.
- Every table carries an explicit `data_source` provenance column (`uci_bank_marketing`, `curated_public_calendar`, or `synthetic`).
- UCI Bank Marketing (`45,211` rows) is preprocessed independently (`data/processed/campaigns/bank_marketing_clean.csv`) with `duration` excluded from pre-call prediction.
- Google Dakshina (`1,915.3 MB`) exceeds the 150 MB repository/Render auto-download cap and is documented for optional offline acquisition.
- UCI Online Retail timed out against the UCI CDN during automated acquisition; manual placement instructions are recorded in `dataset_manifest.json`.
- BHASHINI ASR/TTS requires valid API credentials (`BHASHINI_USER_ID`, `BHASHINI_API_KEY`) in `.env`.

## 3. Synthetic MSME Generation Strategy

- Deterministic seed: `42` across 21 interconnected tables (`>= 30,000` rows each).
- Generated datasets tracked: **21**.
- Preserves cross-table referential integrity, temporal ordering (`created_at` -> events -> outcomes -> sales), and hard DPDP consent rules (no non-consented lead assigned to marketing treatment).
- **Limitations**: Synthetic records model realistic Indian MSME distributions and code-mixed Tamil/Hindi/Tanglish/Hinglish phrasing, but require calibration on live tenant outcomes during pilot deployment.
