# GrowthMitra Backend

FastAPI REST API, SQLAlchemy 2.0 persistence layer, deterministic DPDP-style consent & compliance guardrails, and Python Machine Learning foundation (`ml/` + `data/`) powering **GrowthMitra**.

> Related documentation: [Root Project README](../README.md) | [Frontend Documentation](../frontend/README.md) | [API Contract](../docs/API_CONTRACT.md) | [Database Schema](../docs/DATABASE_SCHEMA.md) | [ML Run Guide](RUN_GUIDE.md) | [Model Docs](MODEL_DOCUMENTATION.md) | [Data Dictionary](DATA_DICTIONARY.md)

---

## Table of Contents

1. [Backend Overview](#1-backend-overview)
2. [Technology Stack](#2-technology-stack)
3. [Backend Folder Structure](#3-backend-folder-structure)
4. [Application Architecture](#4-application-architecture)
5. [API Documentation](#5-api-documentation)
6. [Module-Wise Backend Implementation](#6-module-wise-backend-implementation)
7. [Database Architecture](#7-database-architecture)
8. [Data and Dataset Documentation](#8-data-and-dataset-documentation)
9. [Machine Learning Architecture](#9-machine-learning-architecture)
10. [External Integrations](#10-external-integrations)
11. [Authentication, Security, and Consent](#11-authentication-security-and-consent)
12. [Environment Variables](#12-environment-variables)
13. [Backend Installation and Setup](#13-backend-installation-and-setup)
14. [API Development and Testing](#14-api-development-and-testing)
15. [Deployment](#15-deployment)
16. [Backend Troubleshooting](#16-backend-troubleshooting)
17. [Backend Implementation Status](#17-backend-implementation-status)

---

## 1. Backend Overview

The Python backend serves two connected roles:
1. **Runtime Transactional API (`app/`)**: Serves 48 versioned `/api/v1` REST endpoints for the React frontend, enforcing Pydantic v2 request validation, SQL database persistence, JWT authentication (`AUTH_REQUIRED` toggleable), non-overridable consent compliance checks, audit logging, and cached ML inference.
2. **Offline Data & ML Pipeline (`ml/` + `data/`)**: Generates deterministic synthetic MSME datasets (`>= 32,000` rows per table), ingests approved public baselines, validates cross-dataset invariants, prevents temporal/group leakage, trains models into `data/artifacts/`, and emits evaluation and fairness reports.

Web API requests **never** train ML models and **never** read operational business rows from synthetic CSVs.

---

## 2. Technology Stack

Derived from [`requirements.txt`](requirements.txt) and inspected runtime environment:

| Category | Packages & Versions | Usage |
|---|---|---|
| **Runtime & Web API** | Python `3.11+` (`3.11.8` verified), `fastapi >=0.135.0` (`0.168.0` installed), `uvicorn >=0.30.0`, `pydantic >=2.8.0,<3.0.0`, `pydantic-settings >=2.4.0` | ASGI server, OpenAPI docs, strict schema validation |
| **Database & ORM** | `SQLAlchemy >=2.0.30`, `psycopg2-binary >=2.9.9` (SQLite built-in dev fallback) | PostgreSQL production ORM + local SQLite dev option |
| **Security & Auth** | Standard library `hashlib` (PBKDF2-HMAC-SHA256) + `hmac` (HS256 JWT) in `app/core/security.py`, `python-dotenv >=1.0.0` | Password hashing, JWT tokens & `.env` loading |
| **Tabular & Statistical ML** | `lightgbm >=4.5.0,<4.7.0`, `scikit-learn >=1.5.0,<1.7.0`, `imbalanced-learn >=0.12.0`, `shap >=0.46.0`, `scipy >=1.13.0,<1.16.0`, `joblib >=1.4.0` | Conversion scoring, isotonic calibration, TreeSHAP, TF-IDF/SVD, Wilson CIs |
| **Data & Generation** | `numpy >=1.26.4,<2.4.0`, `pandas >=2.2.0,<2.4.0`, `pyarrow >=17.0.0`, `Faker >=30.0.0`, `requests >=2.31.0` | Synthetic data generation, cleaning, Parquet/CSV pipelines |
| **Graph & NLP Adapters** | `networkx >=3.3`, `neo4j >=5.24.0`, `sentence-transformers >=3.2.0`, `transformers >=4.45.0`, `faiss-cpu >=1.9.0` | Active NetworkX account graph + optional Neo4j/MuRIL/SentenceTransformer adapters |
| **Testing & HTTP Client** | `pytest >=8.0.0` (`9.0.2` verified), `httpx >=0.27.0` | Automated ML guardrail tests & FastAPI `TestClient` suite |
| **Optional Extensions** | `pgvector`, `openpyxl`, `statsmodels`, `torch` (commented in `requirements.txt`) | Optional DB/notebook extensions |

---

## 3. Backend Folder Structure

```text
backend/
├── .env.example                      # Backend, DB, Neo4j, NLP, compliance & provider template
├── .gitignore                        # Ignores __pycache__/, .venv/, caches, .env*, SQLite DB (preserves data/, ml/, *.pkl)
├── pytest.ini
├── requirements.txt
├── DATA_COLLECTION.md / DATA_DICTIONARY.md / MODEL_DOCUMENTATION.md / PREPROCESSING_GUIDE.md / RUN_GUIDE.md
├── Dockerfile/                       # Empty placeholder directory (no container build script implemented yet)
├── app/
│   ├── main.py                       # FastAPI app factory, CORS, lifespan schema init, seed & ML warm-up
│   ├── core/
│   │   ├── config.py                 # Pydantic BaseSettings (`Settings`) resolving paths via pathlib.Path
│   │   ├── security.py               # PBKDF2-SHA256 hashing, HS256 JWT & `get_current_actor()` dependency
│   │   ├── responses.py              # `success_response()` / `error_response()` envelopes
│   │   └── exceptions.py             # Unified HTTP, RequestValidationError & 500 handlers
│   ├── db/
│   │   └── base.py                   # SQLAlchemy engine, `SessionLocal`, `Base`, `get_db()`
│   ├── models/
│   │   └── entities.py               # 16 SQLAlchemy 2.0 ORM models
│   ├── schemas/
│   │   └── contracts.py              # Pydantic v2 request validation contracts
│   ├── services/
│   │   ├── ml_service.py             # Startup `@lru_cache` model loader, LightGBM scorer, novelty & preflight checks
│   │   └── serializers.py            # ORM -> camelCase frontend API serializers
│   └── api/
│       ├── router.py                 # Aggregates 14 routers under `/api/v1`
│       └── v1/                       # leads, intelligence, followups, content, planner, campaigns,
│                                     # analytics, catalogue, brand, compliance, copilot, settings, auth, health
├── migrations/
│   └── 001_initial_schema.sql        # PostgreSQL 15+ DDL migration script
├── scripts/
│   └── seed_db.py                    # Idempotent schema initialization + MSME sample data seeder
├── tests/
│   ├── conftest.py
│   ├── test_api_integration.py       # 5 end-to-end API, auth, CORS & consent block tests
│   └── test_ml_foundation.py         # 10 dataset, leakage, guardrail & artifact tests
├── ml/                               # Offline ML & data pipelines (common, data_generation, ingestion,
│                                     # validation, preprocessing, feature_engineering, graph, training,
│                                     # evaluation, experiments, inference, pipelines)
└── data/
    ├── raw/                          # 21 synthetic CSVs (>=32k rows each) + public/ (UCI Bank Marketing)
    ├── interim/                      # Public dataset profiles
    ├── processed/                    # Domain-cleaned & leakage-checked CSVs (lead_scoring, content, etc.)
    ├── artifacts/                    # Serialized .pkl models, .json configs, SHAP/balance reports
    ├── metadata/                     # dataset_manifest.json, data_quality_report.json, feature_schema.json, model_registry.json
    └── reports/                      # dataset_reports/, preprocessing_reports/, model_evaluation/
```

*(Note: Direct SQLAlchemy queries reside within `app/api/v1/` and `app/services/`; there is no separate `app/repositories/` directory.)*

---

## 4. Application Architecture

```mermaid
flowchart TB
    Req["HTTP JSON Request (/api/v1/*)"] --> MW["CORSMiddleware + Exception Handlers"]
    MW --> Auth["Actor Dependency (get_current_actor -> Optional / Enforced JWT)"]
    Auth --> Routers["FastAPI v1 Routers (14 modules)"]
    Routers --> Schemas["Pydantic v2 Contracts (app/schemas/contracts.py)"]
    Routers --> Guard["Deterministic Compliance Guard (check_preflight_backend)"]
    Routers --> ML["Cached ML Service (@lru_cache -> app/services/ml_service.py)"]
    Routers --> DB["SQLAlchemy SessionLocal (app/db/base.py)"]
    ML --> Artifacts["Pre-Trained Artifacts (data/artifacts/* & market_reference_clean.csv)"]
    DB --> Store[("PostgreSQL (Production) / SQLite Local Dev")]
    Guard --> Audit["Immutable audit_logs Table"]
```

- **Lifespan Warm-up (`app/main.py`)**: On startup, `lifespan()` calls `init_schema()`, seeds demo workspace records if `AUTO_SEED_DEMO=true` and the database is empty, and warms up `get_loaded_models()` once per worker process.

---

## 5. API Documentation

Interactive OpenAPI / Swagger documentation is served automatically at:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

All 48 implemented endpoints under `/api/v1` (verified against `app/api/v1/*.py` and [docs/API_CONTRACT.md](../docs/API_CONTRACT.md)):

| Module | Method | Endpoint | Purpose | Auth | Status |
|---|---|---|---|---|---|
| **System** | `GET` | `/api/v1/health` | Liveness check (`status`, `service`, `environment`) | Public | Complete |
| **System** | `GET` | `/api/v1/ready` | Readiness check (SQL DB connectivity + ML artifact status) | Public | Complete |
| **Auth** | `POST` | `/api/v1/auth/register` | Create user (PBKDF2 hash) & issue Bearer JWT | Public | Complete |
| **Auth** | `POST` | `/api/v1/auth/login` | Verify password & issue Bearer JWT | Public | Complete |
| **Auth** | `GET` | `/api/v1/auth/me` | Return current actor identity | Optional/JWT | Complete |
| **Leads** | `GET` | `/api/v1/leads` | List leads with filter, search & offset pagination (`meta.total`) | Actor | Complete |
| **Leads** | `POST` | `/api/v1/leads` | Create lead + initial consent record + ML initial score | Actor | Complete |
| **Leads** | `GET` | `/api/v1/leads/{lead_id}` | Fetch lead detail | Actor | Complete |
| **Leads** | `PATCH` | `/api/v1/leads/{lead_id}` | Update status, requirement, budget, consent & owner fields | Actor | Complete |
| **Leads** | `POST` | `/api/v1/leads/{lead_id}/notes` | Append internal note & timeline interaction | Actor | Complete |
| **Leads** | `GET` | `/api/v1/leads/{lead_id}/interactions` | List lead interaction timeline | Actor | Complete |
| **Leads** | `GET` | `/api/v1/leads/{lead_id}/conversation` | List lead conversation history | Actor | Complete |
| **Leads** | `POST` | `/api/v1/leads/{lead_id}/conversation` | Compliance-checked send/save message (`HTTP 403` on block) | Actor | Complete (Sandbox) |
| **Intelligence** | `POST` | `/api/v1/intelligence/leads/{lead_id}/score` | Run LightGBM + Bayesian scoring (`Fit`/`Intent`/`Confidence`) | Actor | Complete |
| **Intelligence** | `GET` | `/api/v1/intelligence/leads/{lead_id}/reasons` | Plain-language explanations for Fit, Intent & Confidence | Actor | Complete |
| **Intelligence** | `GET` | `/api/v1/intelligence/account-graph` | Consented first-party account groups & graph edges | Actor | Complete |
| **Intelligence** | `GET` | `/api/v1/intelligence/fairness` | Cohort performance slices by language, locality & source | Actor | Complete |
| **Follow-ups** | `GET` | `/api/v1/follow-ups` | List follow-up queue items | Actor | Complete |
| **Follow-ups** | `POST` | `/api/v1/follow-ups/{followup_id}/approve` | Approve follow-up after backend consent pre-flight (`403` on block) | Actor | Complete |
| **Follow-ups** | `PATCH` | `/api/v1/follow-ups/{followup_id}/action` | Update fatigue back-off action | Actor | Complete |
| **Follow-ups** | `GET` | `/api/v1/follow-ups/sequences` | Return editable follow-up sequence templates | Actor | Complete |
| **Content** | `GET` | `/api/v1/content` | List generated content drafts | Actor | Complete |
| **Content** | `POST` | `/api/v1/content/generate` | Brand-grounded 3-angle generation + SVD novelty & claim check | Actor | Complete |
| **Content** | `PATCH` | `/api/v1/content/{content_id}` | Edit/approve draft & recompute novelty/claim status | Actor | Complete |
| **Planner** | `GET` | `/api/v1/planner/posts` | List calendar posts | Actor | Complete |
| **Planner** | `POST` | `/api/v1/planner/posts` | Create scheduled post | Actor | Complete |
| **Planner** | `PATCH` | `/api/v1/planner/posts/{post_id}` | Reschedule date, change pillar, approve or mark published | Actor | Complete |
| **Campaigns** | `GET` | `/api/v1/campaigns` | List campaigns | Actor | Complete |
| **Campaigns** | `POST` | `/api/v1/campaigns` | Create campaign with live consent eligibility counts & holdout % | Actor | Complete |
| **Campaigns** | `GET` | `/api/v1/campaigns/{campaign_id}` | Fetch campaign detail | Actor | Complete |
| **Campaigns** | `PATCH` | `/api/v1/campaigns/{campaign_id}` | Update campaign status/spend | Actor | Complete |
| **Analytics** | `GET` | `/api/v1/analytics/dashboard` | Today KPIs, funnel counts, lead/revenue trends | Actor | Complete |
| **Analytics** | `GET` | `/api/v1/analytics/overview` | Windowed (`?days=7\|30\|90`) KPIs, sales, content & compliance summary | Actor | Complete |
| **Analytics** | `GET` | `/api/v1/analytics/sales` | List online & offline sales | Actor | Complete |
| **Analytics** | `POST` | `/api/v1/analytics/sales` | Record attributed sale (`coupon_code`, `upi_ref`, `owner_confirmed`, etc.) | Actor | Complete |
| **Catalogue** | `GET` | `/api/v1/catalogue/products` | List catalogue items | Actor | Complete |
| **Catalogue** | `POST` | `/api/v1/catalogue/products` | Add product with discount limit & approved/prohibited claims | Actor | Complete |
| **Catalogue** | `PATCH` | `/api/v1/catalogue/products/{product_id}` | Edit product metadata / active state | Actor | Complete |
| **Brand** | `GET` | `/api/v1/brand` | Retrieve business profile, stories & brand glossary | Actor | Complete |
| **Brand** | `PATCH` | `/api/v1/brand` | Update business profile & glossary | Actor | Complete |
| **Brand** | `POST` | `/api/v1/brand/stories` | Add approved brand story | Actor | Complete |
| **Compliance** | `GET` | `/api/v1/compliance/consents` | List consent ledger | Actor | Complete |
| **Compliance** | `PATCH` | `/api/v1/compliance/consents/{consent_id}` | Grant/withdraw consent, sync `Lead.consent_status` & write `AuditLog` | Actor | Complete |
| **Compliance** | `POST` | `/api/v1/compliance/preflight` | Execute deterministic pre-flight rules & log result | Actor | Complete |
| **Compliance** | `GET` | `/api/v1/compliance/audit-log` | List immutable audit records | Actor | Complete |
| **Copilot** | `GET` | `/api/v1/copilot/plan` | Build dynamic 5-step onboarding checklist from DB metrics | Actor | Complete |
| **Settings** | `GET` | `/api/v1/settings` | Return workspace compliance/notification settings & non-secret status | Actor | Complete |
| **Settings** | `PATCH` | `/api/v1/settings` | Update quiet hours, frequency caps, notifications & business profile | Actor | Complete |

### Standard JSON Response Envelopes
- **Success (`app/core/responses.py`)**: `{ "success": true, "message": "...", "data": ..., "meta": {...} }`
- **Error (`app/core/exceptions.py`)**: `{ "success": false, "message": "...", "error": { "code": "VALIDATION_ERROR | UNAUTHORIZED | FORBIDDEN | NOT_FOUND | HTTP_ERROR | INTERNAL_SERVER_ERROR", "details": {...} } }`

---

## 6. Module-Wise Backend Implementation

- **Lead Management (`app/api/v1/leads.py`)**: Handles CRUD, query filtering (`status`, `temperature`, `consentStatus`, `language`, `search`), pagination (`limit`, `offset`), initial consent creation, notes, and initial LightGBM scoring on insert.
- **Lead Scoring (`app/api/v1/intelligence.py`, `ml_service.py`)**: Invokes calibrated LightGBM + Bayesian priors, emits separated `fitScore`, `intentScore`, `confidence`, `temperature`, and top reason codes; returns consented account groups/edges and cohort slice aggregations.
- **Follow-up Assistant (`app/api/v1/followups.py`)**: Manages follow-up queues and fatigue back-off updates; enforces `check_preflight_backend()` on approvals and conversation sends (`403` + `AuditLog` on consent blocks).
- **Content Studio (`app/api/v1/content.py`)**: Retrieves `Business`, `BrandStory`, and `Product` rows, synthesizes 3 creative directions (`story`, `offer`, `educational`), evaluates TF-IDF + SVD novelty via `content_embedder.pkl` against `market_reference_clean.csv`, and validates discount caps/prohibited claims.
- **Social Planner (`app/api/v1/planner.py`)**: Persists calendar slots, schedules, platform tags, and status updates (`draft`, `approved`, `published`).
- **Campaigns (`app/api/v1/campaigns.py`)**: Computes eligible vs. blocked/missing-consent contact counts from live `Lead` and `ConsentRecord` tables, assigns configured holdouts, and audits campaign creation.
- **Analytics (`app/api/v1/analytics.py`)**: Aggregates live DB funnel stages, consent coverage, time-windowed sales attribution, and campaign lift metrics.
- **Supporting Modules (`catalogue.py`, `brand.py`, `compliance.py`, `copilot.py`, `settings.py`)**: Full DB persistence, deterministic consent sync (`PATCH /compliance/consents/{id}` updates both `ConsentRecord.status` and linked `Lead.consent_status`), dynamic DB readiness steps (`GET /copilot/plan`), and workspace compliance preferences.

---

## 7. Database Architecture

Defined in [`app/models/entities.py`](app/models/entities.py) and [`migrations/001_initial_schema.sql`](migrations/001_initial_schema.sql):

- **Relational Tables (16)**: `users` (unique indexed `email`), `businesses`, `products` (`FK businesses.id`), `leads` (`FK businesses.id`, indexed `customer_id`, `status`, `consent_status`), `interactions` (`FK leads.id`), `consent_records` (`FK leads.id`, indexed `status`), `follow_ups` (`FK leads.id`), `conversation_messages` (`FK leads.id`), `brand_stories` (`FK businesses.id`), `generated_contents` (`FK businesses.id`), `planner_posts` (`FK businesses.id`), `campaigns` (`FK businesses.id`), `sales` (`FK leads.id`, nullable `FK campaigns.id`), `account_groups`, `account_edges`, and `audit_logs`.
- **Migrations & Seeding**: `001_initial_schema.sql` targets PostgreSQL 15+ (with optional `pgvector` support noted for vector extensions); local development runs seamlessly via SQLAlchemy `init_schema()` + idempotent `seed_db.py` (`growthmitra_local.db` SQLite when PostgreSQL is not configured).
- **Neo4j & pgvector Status**: NetworkX in-process graph logic handles consented edges natively; Neo4j Bolt URI (`NEO4J_URI`) and `pgvector` remain optional production extensions (`Pending` live server configuration).

---

## 8. Data and Dataset Documentation

Full column definitions reside in [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md), provenance in [`DATA_COLLECTION.md`](DATA_COLLECTION.md) + `data/metadata/dataset_manifest.json`, and leakage safeguards in [`PREPROCESSING_GUIDE.md`](PREPROCESSING_GUIDE.md).

### Synthetic Primary Datasets (`backend/data/raw/synthetic/`)
Generated deterministically (`seed=42`)—strictly synthetic MSME data (`data_source=synthetic`), **not** real customer records:

| Dataset File | Rows (`generation_report.json`) | Primary Purpose |
|---|---|---|
| `businesses.csv`, `products.csv` | `32,000` each | MSME profiles & catalogue claim/margin rules |
| `leads.csv`, `customer_identity.csv`, `lead_events.csv`, `interactions.csv`, `outcomes.csv` | `32,000` each | Lead capture, pseudonymous identity hashes, events & outcomes |
| `relationships.csv`, `consent.csv`, `audit_events.csv` | `32,000` each | Consented first-party graph links, consent ledger & audit events |
| `conversations.csv`, `followup_labels.csv` | `32,000` each | Multilingual messages & fatigue/intent/action annotations |
| `brand_stories.csv`, `content_posts.csv`, `content_market_reference.csv`, `social_calendar.csv` | `32,000` each | Brand RAG inputs, post novelty references & calendar slots |
| `campaigns.csv`, `campaign_assignments.csv`, `sales.csv`, `language_samples.csv` | `32,000` each | Holdout campaigns, attribution sales & code-mixed NLP corpus |
| `campaign_events.csv` | `45,650` | Timestamped campaign funnel & offline conversion events |

### Public Datasets (`backend/data/raw/public/`, recorded in `dataset_manifest.json`)
- **UCI Bank Marketing (`bank_marketing/bank/bank-full.csv`, `45,211` rows, CC BY 4.0)**: Downloaded and profiled (`data/interim/bank_marketing_profile.json`, `data/processed/campaigns/bank_marketing_clean.csv`).
- **UCI Online Retail, Google Dakshina (~1.9 GB archive capped), AI4Bharat IndicLID, SemEval-2020 SentiMix**: Logged with manual acquisition instructions in `dataset_manifest.json` and `DATA_COLLECTION.md` after network/size limits during ingestion; not bundled in the repository.

### Leakage Prevention & Splitting (`ml/preprocessing/`, `ml/feature_engineering/`)
- Evaluates lead features strictly at `prediction_timestamp = created_at + 72h`, excludes future columns (`outcome_date`, `conversion_value`, `status`, `label_timestamp`), drops `pending` records from binary conversion targets, and enforces temporal + `customer_id`/`identity_match_group`-isolated 70% / 15% / 15% splits (`lead_scoring_split_report.json`).

---

## 9. Machine Learning Architecture

Registered in `data/metadata/model_registry.json` (`model_v1.0`) and documented with observed evaluation metrics in [`MODEL_DOCUMENTATION.md`](MODEL_DOCUMENTATION.md):

| Model / Component | Training Script (`ml/`) | Artifact (`data/artifacts/`) | Observed Evaluation Highlights | Runtime API Usage |
|---|---|---|---|---|
| **Hierarchical Bayesian Prior Transfer (C1)** | `training/train_bayesian_priors.py` | `lead_scoring/bayesian_priors.json` | Test `ROC-AUC=0.5194`, `PR-AUC=0.5052` (`n=3,560`) | Cold-start prior fallback |
| **LightGBM Conversion + Isotonic Calibration (C1)** | `training/train_lead_scoring.py` | `lead_scoring/lightgbm_model.pkl`, `feature_encoder.pkl`, `calibration_model.pkl` | Test `ROC-AUC=0.6764`, `PR-AUC=0.6382`, `Brier=0.2223`, `Top Decile Lift=1.5117` (vs. Rules baseline `0.5608` ROC-AUC) | Live scoring via `score_lead_features()` |
| **Treatment-Bias Stabilized IPW (C2)** | `training/train_propensity_ipw.py` | `lead_scoring/propensity_model.pkl` | Propensity `ROC-AUC=0.6791`, `ESS=24,313 / 26,766` | Training-time contact bias weighting |
| **Account-Graph Intent (C2)** | `graph/account_graph.py` | `data/processed/account_graph/graph_intent_scores.csv` | `16,766` consented edges, `18,117` nodes | Consented first-party graph API & NetworkX parity |
| **Multilingual Intent & Sentiment (C3, C5)** | `training/train_intent_classifier.py`, `train_sentiment_classifier.py` | `followup/intent_classifier.pkl`, `sentiment_classifier.pkl` | Intent Test Macro-F1 `0.9706`; Sentiment Test Macro-F1 `0.5403` | Startup cached NLP + deterministic unsubscribe suppression |
| **Follow-up Fatigue Governor (C3, C6)** | `training/train_fatigue_classifier.py` | `followup/fatigue_classifier.pkl`, `fatigue_config.json` | Supervised Test Macro-F1 `0.9812` | Weighted back-off & deterministic hard guardrails |
| **Content Novelty & Brand Claim Verifier (C4)** | `inference/content_novelty_engine.py`, `brand_rag_verifier.py` | `content/content_embedder.pkl` | Mean novelty vs. market `67.85` (`4,000` posts vs. `4,000` refs) | `/content/generate` & `/content/{id}` novelty + claim check |
| **Social Planner Optimizer (C4, C5)** | `inference/social_planner.py` | `social_planner/planner_config.json` | Sample 8 slots across 4 unique pillars | Multi-objective planner guidance |
| **Causal Uplift & Attribution (C7)** | `experiments/causal_uplift.py`, `campaign_designer.py` | `analytics/experiment_config.json` | Synthetic test holdout CR `0.0772` vs. Treatment `0.1422` (`+6.5pp`, Wilson CI `[0.055, 0.0744]`) | Statistical CI & holdout logic |

Fairness audits (`evaluate_fairness.py`) track ROC-AUC and calibration disparities across language (`0.0459`), region (`0.0714`), and lead source (`0.1041`), surfaced in `/api/v1/intelligence/fairness`.

---

## 10. External Integrations

| Integration | Config Variable(s) | Current Implementation Status |
|---|---|---|
| **WhatsApp Business Messaging** | `WHATSAPP_PROVIDER`, `WHATSAPP_API_TOKEN` | **Sandbox simulation** (`none`): saves messages to `conversation_messages` + runs consent pre-flight without external webhook calls. |
| **External LLM (Content RAG)** | `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY` | **Local deterministic fallback** (`template_grounded`): external paid LLM HTTP clients are **Pending** API keys. |
| **Social Auto-Publishing** | — | **Not implemented**: planner tracks `draft` / `approved` / `published` states locally without Meta Graph API tokens. |
| **Neo4j Live Graph Sync** | `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` | **Driver installed (`neo4j`) / Sync optional**: uses local SQL/NetworkX graph when Bolt server is not connected. |
| **BHASHINI ASR / TTS** | `BHASHINI_API_URL`, `BHASHINI_USER_ID`, `BHASHINI_API_KEY` | **Adapter interface ready / Keys optional**: live speech calls require Government of India API credentials. |

---

## 11. Authentication, Security, and Consent

- **Auth & Passwords**: `POST /api/v1/auth/register` and `/login` hash credentials with `pbkdf2_sha256` (120,000 iterations) and issue `HS256` Bearer JWTs expiring in `ACCESS_TOKEN_EXPIRE_MINUTES` (`480` min default). Set `AUTH_REQUIRED=true` in production to reject unauthenticated workspace calls (`HTTP 401`).
- **CORS & Error Safety**: `CORSMiddleware` restricts origins via `CORS_ORIGINS`; unhandled errors return standardized `INTERNAL_SERVER_ERROR` JSON without leaking secrets or stack traces.
- **Deterministic Consent Guard (`check_preflight_backend`)**: Evaluates consent status (`granted` required; `withdrawn`/`missing` blocked), quiet hours (`QUIET_HOURS_START`–`QUIET_HOURS_END` in IST), weekly contact caps (`WEEKLY_CONTACT_CAP`), and unsubscribe keywords. Blocked sends raise `HTTP 403` and log an immutable `AuditLog` record.

---

## 12. Environment Variables

Referenced from [`.env.example`](.env.example):

| Variable | Required | Example / Default | Purpose |
|---|---|---|---|
| `GROWTHMITRA_ENV` | Optional | `development` | Runtime environment label |
| `APP_HOST` / `APP_PORT` | Optional | `127.0.0.1` / `8000` | Server bind address/port |
| `CORS_ORIGINS` | Yes (Live FE) | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins |
| `SECRET_KEY` | **Yes (Prod)** | `change-in-production` | HS256 JWT signing key |
| `AUTH_REQUIRED` | Optional | `false` (`true` in prod) | Require Bearer JWT on protected routes |
| `AUTO_SEED_DEMO` | Optional | `true` | Seed sample MSME data if DB is empty |
| `DATABASE_URL` | Optional | `sqlite:///.../growthmitra_local.db` or PostgreSQL URL | SQLAlchemy connection string |
| `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` | Optional | `bolt://localhost:7687` | External Neo4j graph DB connection |
| `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY` | Optional | `template_grounded` / `""` | External LLM adapter configuration |
| `WHATSAPP_PROVIDER`, `WHATSAPP_API_TOKEN` | Optional | `none` / `""` | WhatsApp BSP delivery credentials |
| `BHASHINI_API_URL`, `BHASHINI_USER_ID`, `BHASHINI_API_KEY` | Optional | Empty | BHASHINI speech/translation credentials |
| `QUIET_HOURS_START`, `QUIET_HOURS_END`, `WEEKLY_CONTACT_CAP`, `DEFAULT_TZ` | Optional | `21`, `8` (`9` in `.env.example`), `3`, `Asia/Kolkata` | Compliance guardrail defaults |
| `GROWTHMITRA_SEED`, `GROWTHMITRA_SYNTHETIC_ROWS`, `GROWTHMITRA_DATA_DIR`, `GROWTHMITRA_ARTIFACTS_DIR` | Optional | `42`, `32000`, `""` | Offline ML pipeline overrides |

---

## 13. Backend Installation and Setup

Windows PowerShell commands:

```powershell
# Prerequisite: Python 3.11+
Set-Location d:\GrowthMitra\backend
Copy-Item .env.example .env -Force
# Optional: comment/remove PostgreSQL DATABASE_URL in .env to use local SQLite automatically
pip install -r requirements.txt
python -m scripts.seed_db
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- **PostgreSQL Migration**: Run `migrations/001_initial_schema.sql` against PostgreSQL 15+ before `python -m scripts.seed_db` in production deployments.
- **Offline ML Pipelines**: Model artifacts are already present in `data/artifacts/`. To regenerate datasets, train, or evaluate, follow [`RUN_GUIDE.md`](RUN_GUIDE.md) (`python -m ml.pipelines.run_all`).

---

## 14. API Development and Testing

- **Interactive API Docs**: Open `http://127.0.0.1:8000/docs` while Uvicorn is running.
- **Automated Test Suite (`pytest`)**:

```powershell
Set-Location d:\GrowthMitra\backend
python -m pytest -v
```

- **Test Isolation (`tests/conftest.py`)**: Integration tests run against isolated temporary SQLite test databases via FastAPI `TestClient` (`15 passed`: 5 API workflow tests in `test_api_integration.py` + 10 ML/guardrail tests in `test_ml_foundation.py`).
- **Linting / Formatting**: No dedicated backend linter config (e.g., `ruff.toml`) is checked into `backend/`.

---

## 15. Deployment

1. Provision managed PostgreSQL (`DATABASE_URL=postgresql+psycopg2://...`), run `migrations/001_initial_schema.sql`, and run `python -m scripts.seed_db` only if demo seed records are wanted (`AUTO_SEED_DEMO=false` for multi-tenant production).
2. Set `AUTH_REQUIRED=true`, configure a high-entropy `SECRET_KEY`, and whitelist exact frontend domain(s) in `CORS_ORIGINS`.
3. Ensure `data/artifacts/` and `data/processed/content/market_reference_clean.csv` are mounted/copied alongside `app/` and `ml/` so `get_loaded_models()` initializes at boot.
4. Launch via `uvicorn app.main:app --host 0.0.0.0 --port 8000` (creating a `Dockerfile` if containerized deployment is needed, as `backend/Dockerfile` is currently an empty directory).

---

## 16. Backend Troubleshooting

| Issue | Resolution |
|---|---|
| **`psycopg2` / PostgreSQL connection error on boot** | Verify PostgreSQL service & credentials in `.env`, or comment `DATABASE_URL` to use local SQLite (`growthmitra_local.db`). |
| **ML scoring returns `model_unavailable`** | Verify `data/artifacts/lead_scoring/lightgbm_model.pkl` exists; run `python -m ml.pipelines.run_training`. |
| **Dataset path errors** | Run commands from `d:\GrowthMitra\backend` (`ml/common/paths.py` and `app/core/config.py` resolve relative to `BACKEND_ROOT`). |
| **`HTTP 401` during local testing** | Pass `Authorization: Bearer <token>` from `/api/v1/auth/login`, or set `AUTH_REQUIRED=false`. |
| **`HTTP 403` on follow-up approval or message send** | Expected deterministic block when lead consent is `withdrawn`/`missing`. Grant consent in `/api/v1/compliance/consents/{id}`. |

---

## 17. Backend Implementation Status

| Component | Status | Notes |
|---|---|---|
| FastAPI `/api/v1` Routers (48 endpoints) & Schemas | **Complete** | Verified via `pytest` (`test_api_integration.py`) and live Uvicorn probes |
| SQLAlchemy ORM (16 Tables) & PostgreSQL DDL | **Complete** | Local SQLite verified live; live PostgreSQL server connection `Not verified` in this sandbox |
| JWT Auth & PBKDF2 Security | **Complete** | Verified register/login/invalid-password checks |
| Deterministic Consent Guard & Audit Trail | **Complete** | Blocks withdrawn/missing consent with `HTTP 403` + `AuditLog` |
| Offline ML Pipelines & Pre-Trained Artifacts | **Complete** | 21 synthetic CSVs (`>= 32k` rows), UCI Bank Marketing (`45,211` rows), 10 registered models verified |
| WhatsApp Delivery / Social Auto-Post / External LLMs / Live Neo4j | **Pending** | Isolated behind config boundaries until production credentials/servers are connected |
