# GrowthMitra

**AI-Powered, WhatsApp-First Business Growth and Marketing Automation Platform for Indian MSMEs.**

> Quick links: [Frontend Documentation](frontend/README.md) | [Backend Documentation](backend/README.md) | [API Contract](docs/API_CONTRACT.md) | [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | [Database Schema](docs/DATABASE_SCHEMA.md) | [Integration Status](docs/INTEGRATION_STATUS.md)

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Vision and Objectives](#3-vision-and-objectives)
4. [Complete Feature Documentation (Seven Core Modules)](#4-complete-feature-documentation-seven-core-modules)
5. [Supporting Modules](#5-supporting-modules)
6. [Eight Integrated Innovation Capabilities](#6-eight-integrated-innovation-capabilities)
7. [Core GrowthMitra Workflow](#7-core-growthmitra-workflow)
8. [System Architecture](#8-system-architecture)
9. [Technology Stack](#9-technology-stack)
10. [Repository Structure](#10-repository-structure)
11. [Frontend and Backend Responsibilities](#11-frontend-and-backend-responsibilities)
12. [Database and Data Architecture](#12-database-and-data-architecture)
13. [AI and Machine Learning Architecture](#13-ai-and-machine-learning-architecture)
14. [API Integration](#14-api-integration)
15. [Security, Privacy, and Consent](#15-security-privacy-and-consent)
16. [Installation and Local Setup](#16-installation-and-local-setup)
17. [Running the Complete Application](#17-running-the-complete-application)
18. [Testing](#18-testing)
19. [Deployment](#19-deployment)
20. [Implementation Status and Roadmap](#20-implementation-status-and-roadmap)
21. [Troubleshooting](#21-troubleshooting)
22. [Conclusion](#22-conclusion)

---

## 1. Project Overview

**GrowthMitra** is an integrated business growth and marketing automation MVP designed for Indian micro, small, and medium enterprises (MSMEs) such as boutiques, handicraft sellers, coaching centres, clinics, D2C food brands, and local retailers. Rather than forcing non-technical business owners to juggle separate tools for leads, chat follow-ups, content creation, social scheduling, and analytics, GrowthMitra shares one unified lead, consent, catalogue, and outcome data model across every workspace module.

### Core Capabilities Implemented
- **Unified Lead & Consent Hub**: Captures leads across channels (WhatsApp, Instagram, Web Form, QR, Phone, Walk-in, Referral, CSV Import) alongside an authoritative consent ledger (`consent_records`).
- **Explainable Lead Scoring**: Separates **Fit**, **Intent**, and **Confidence** using Bayesian prior transfer, LightGBM binary conversion scoring, isotonic calibration, and consented first-party buying-group relationships.
- **Consent-First Follow-Up Pacing**: Enforces deterministic compliance pre-flight checks (`HTTP 403` blocks + immutable `audit_logs` on withdrawn/missing consent, quiet hours, or frequency caps) paired with message fatigue detection.
- **Brand-Grounded Multilingual Content & Planning**: Generates story, offer, and educational drafts grounded in the business profile, `brand_stories`, and `products` catalogue, checks claims deterministically against `approved_claims` / `prohibited_claims`, scores lexical/SVD novelty against market references, and schedules posts across Instagram, Facebook, and WhatsApp.
- **Measurable Campaigns & Offline Attribution**: Supports consent-filtered audiences, deterministic holdout percentages, treatment vs. control comparisons, and online/offline revenue tracking (`sales`).

*Disclaimer: Current trained ML metrics and demo workspace records are derived from synthetic MSME prototypes and the public UCI Bank Marketing baseline where noted; no real-world commercial MSME revenue lift claims are asserted prior to live tenant deployment.*

---

## 2. Problem Statement

Based on the project specification and architecture docs, Indian MSMEs commonly face eight connected operational gaps:

| Problem | How GrowthMitra Addresses It |
|---|---|
| **Fragmented lead management** | Consolidates WhatsApp, Instagram, walk-in, phone, referral, and web enquiries into a single SQL `leads` and `interactions` timeline. |
| **Difficulty identifying high-potential customers** | Computes separate **Fit**, **Intent**, and **Confidence** scores with plain-language reason codes instead of an opaque single number. |
| **Manual customer follow-ups** | Provides an inbox, multilingual suggested replies, sequence templates, owner approval gates, and a fatigue back-off governor. |
| **Limited marketing resources** | Offers a curated Product Catalogue, Brand Profile glossary, and Growth Copilot action checklist tailored to small teams. |
| **Challenges creating consistent marketing content** | Grounds content generation in approved brand stories, product margins/claims, and Tamil/Hindi/English/Tanglish/Hinglish styles. |
| **Difficulty managing social media activities** | Provides a Month/Week/List planner balancing pillars (`product`, `brand_story`, `customer_proof`, `education`, `offer`) and calendar events. |
| **Lack of campaign performance visibility** | Separates eligible vs. consent-blocked audience counts, tracks holdout vs. treatment conversions, and logs offline conversions. |
| **Limited access to actionable business analytics** | Surfaces daily "next best actions", funnel counts, consent health, and attribution vs. estimated uplift in one view. |

---

## 3. Vision and Objectives

- **Primary Objective**: Deliver a practical, consent-first, vernacular-ready MSME growth platform connecting React UI workflows with FastAPI REST persistence and pre-trained Python ML inference.
- **Target Users**: Non-technical Indian MSME owners, sales staff, and content managers operating primarily in English, Tamil, Hindi, Tanglish, or Hinglish.
- **Implemented vs. Future Scope**:
  - *Implemented*: Full-stack REST API (`/api/v1`), SQLAlchemy ORM + PostgreSQL DDL migration (`migrations/001_initial_schema.sql`), local SQLite fallback for frictionless dev, all 15 React routes, live/demo mode separation, offline ML pipelines (`32,000+` rows across 21 synthetic CSV tables + 10 registered ML models), and deterministic compliance enforcement.
  - *Pending Live External Integrations*: Production WhatsApp Business API delivery (`WHATSAPP_PROVIDER=none`), automated social publishing to Meta/Instagram, live Neo4j Bolt sync (`NEO4J_URI`), live external LLM APIs (`LLM_PROVIDER=template_grounded`), BHASHINI live ASR/TTS (`BHASHINI_API_KEY`), and frontend unit tests.

---

## 4. Complete Feature Documentation (Seven Core Modules)

### Module 1: Intelligent Lead Management (`/leads`, `/leads/:leadId`)
- **Capabilities**: Lead listing with search, multi-filter controls (status, temperature, consent status, language, source, owner), pagination/sorting, Add Lead modal (requiring explicit consent purpose/channel/status), demo CSV column-mapping import preview, and detail profiles (`/leads/:leadId`).
- **Lifecycle & Activity**: Tracks `status` (`new`, `contacted`, `qualified`, `won`, `lost`), owner notes (`POST /api/v1/leads/{leadId}/notes`), chronological `interactions`, consent updates, and won/lost outcome logging.
- **Persistence**: Stored in PostgreSQL/SQLite tables `leads`, `interactions`, and `consent_records` via `/api/v1/leads*`.

### Module 2: AI Lead Scoring (`/intelligence`, `/leads/:leadId`)
- **Capabilities**: Evaluates leads using three explicit dimensions—**Fit** (industry/budget/requirement alignment), **Intent** (enquiry depth, price/quote requests, reply signals), and **Confidence** (evidence sufficiency)—plus tiers (`hot`, `warm`, `cold`, `unclear`) and top plain-language reasons.
- **Architecture**: `backend/app/services/ml_service.py` loads cached `lightgbm_model.pkl`, `feature_encoder.pkl`, `calibration_model.pkl`, and `bayesian_priors.json` (Hierarchical Beta-Binomial priors for cold-start fallback). Account-graph endpoints expose consented first-party relationships (`account_groups`, `account_edges`) and slice fairness summaries (`/api/v1/intelligence/fairness`).
- **Guardrail**: Scores never act as guaranteed conversion probabilities and never auto-trigger outbound messages without consent and approval rules.

### Module 3: Automated Follow-up Assistant (`/follow-ups`)
- **Capabilities**: Displays pending, awaiting-approval, scheduled, paused, and suppressed follow-up queues; conversation history (`/api/v1/leads/{leadId}/conversation`); multilingual suggested drafts; fatigue scoring (`0–100`); back-off governor actions (`continue`, `slow_down`, `value_only`, `pause_ask`, `stop_suppress`); and editable multi-step sequence templates.
- **Compliance Integration**: Approving a follow-up (`POST /api/v1/follow-ups/{id}/approve`) or sending a message (`POST /api/v1/leads/{id}/conversation`) triggers backend `check_preflight_backend()`, returning `HTTP 403` and logging an immutable `audit_logs` row if consent is withdrawn/missing, quiet hours apply, or caps are exceeded.
- **External Integration Status**: **Sandbox simulated** (`WHATSAPP_PROVIDER=none`). Messages are saved to SQL persistence for UI/audit workflows without sending live WhatsApp packets.

### Module 4: AI Content Marketing Assistant (`/content`)
- **Capabilities**: Generates three distinct creative directions (**Story-based**, **Offer-based**, **Educational**) from objective, selected catalogue product, target audience, platform, language (`English`, `Tamil`, `Hindi`, `Tanglish`, `Hinglish`), tone, format, and optional offer text.
- **Anti-Homogenisation & Claim Checking**: Computes TF-IDF + SVD cosine novelty scores (`content_embedder.pkl` vs. market reference corpus), flags discount-limit (`discount_limit_pct`), prohibited-claim (`prohibited_claims`), or price mismatches deterministically, attaches an AI disclosure note, and requires explicit owner approval (`PATCH /api/v1/content/{id}`).
- **LLM Status**: Uses deterministic brand-grounded synthesis (`LLM_PROVIDER=template_grounded`) by default; optional external LLM provider variables exist in `backend/.env.example`.

### Module 5: Social Media Content Planner (`/planner`)
- **Capabilities**: Month, Week, and List calendar views across `instagram`, `facebook`, and `whatsapp`; post creation (`POST /api/v1/planner/posts`), date/pillar reassignment, caption preview, and status progression (`draft` -> `approved` -> `published`). Tracks `verifiedEvent` to distinguish verified calendar dates from synthetic demo events.
- **Publishing Boundary**: **Manual ready-to-post scheduling only**. Marking a post `published` records owner confirmation in the database; no automatic social Graph API publisher is connected.

### Module 6: AI Marketing Campaign Generator (`/campaigns`, `/campaigns/:campaignId`)
- **Capabilities**: 3-step campaign builder (objective, product, audience/language/channels/budget, preview & consent-filtered launch). Automatically calculates total audience, eligible contacts, blocked contacts, and missing-consent contacts from `leads` + `consent_records`.
- **Measurement & Holdouts**: Configures a holdout percentage (`holdoutPct`), displays `sufficient` vs. `insufficient` measurement status badges, tracks treatment vs. control conversions, and updates status/spend via `/api/v1/campaigns*`.

### Module 7: Business Analytics Dashboard (`/dashboard`, `/analytics`)
- **Capabilities**: `/dashboard` prioritizes daily KPIs, funnel progression, recent activity, consent health, and three **Next best actions**. `/analytics` adds `?days=7|30|90` window filtering, attributed vs. offline conversion charts, incremental lift confidence intervals (`liftCI`), attribution method breakdowns (`coupon_code`, `click_to_chat`, `tracked_number`, `upi_ref`, `owner_confirmed`), and sale recording (`POST /api/v1/analytics/sales`).
- **Measurement Honesty**: Clearly distinguishes observed conversions, rule-attributed sales, and experimental holdout uplift estimates.

---

## 5. Supporting Modules

| Module | Route | Purpose & Connections |
|---|---|---|
| **Product Catalogue** | `/catalogue` | Manages products, INR pricing, stock counts, `discountLimitPct`, `minMarginPct`, `approvedClaims`, and `prohibitedClaims` consumed by Content Studio and Campaigns. |
| **Brand Profile** | `/brand` | Maintains business identity, tone of voice, target audience, words to use/avoid, local expressions, honorifics, and approved `brand_stories` (`/api/v1/brand`). |
| **Consent & Compliance Centre** | `/compliance` | Central ledger of `consent_records` with revocation/grant actions (automatically syncing `leads.consent_status`), manual pre-flight tester, and `audit_logs` trail. |
| **Growth Copilot** | `/copilot` | Guided 5-step onboarding & readiness checklist driven dynamically by live counts from DB (`businesses`, `products`, `leads`, `consent_records`) via `GET /api/v1/copilot/plan`. |
| **Settings** | `/settings` | Configures quiet hours, weekly frequency caps, notification toggles, team view, authentication session (`JWT`), and non-secret backend readiness status (`GET /api/v1/settings`, `/ready`). |

---

## 6. Eight Integrated Innovation Capabilities

| # | Innovation | Purpose | Frontend | Backend / ML | Current Status |
|---|---|---|---|---|---|
| **C1** | **Few-Shot Prior-Transfer Scoring** | Smooth cold-start scoring before a tenant accumulates enough local won/lost outcomes | `/intelligence`, `/leads/:leadId` | `bayesian_priors.json`, `train_bayesian_priors.py`, `ml_service.py` | **Implemented** (trained on synthetic MSME splits) |
| **C2** | **Account-Graph Intent + Treatment-Bias Correction** | Propagates consented household/referral intent & corrects contact-selection bias via IPW | `/intelligence` (Account Graph), `/leads/:leadId` | `account_graph.py`, `train_propensity_ipw.py`, `/api/v1/intelligence/account-graph` | **Implemented (SQL + NetworkX parity)**; Live Neo4j Bolt sync **Pending credentials** |
| **C3** | **Consent-First, Empathy-Calibrated Follow-up** | Detects fatigue (`0-100`), recommends respectful back-off, enforces quiet hours & opt-outs | `/follow-ups` | `train_fatigue_classifier.py`, `followups.py`, `check_preflight_backend()` | **Implemented** (WhatsApp delivery sandboxed) |
| **C4** | **Anti-Homogenisation Content Generation** | Prevents generic AI copy via brand-story grounding, SVD novelty scoring & claim checks | `/content` | `content_novelty_engine.py`, `brand_rag_verifier.py`, `content.py` | **Implemented** (`content_embedder.pkl` + deterministic checks) |
| **C5** | **Code-Mixed Intent & Culture-Faithful Generation** | Classifies intent/sentiment across English, Tamil, Hindi, Tanglish & Hinglish | `/leads/:leadId`, `/follow-ups`, `/content` | `intent_classifier.pkl`, `sentiment_classifier.pkl`, `language_pipeline.py` | **Implemented (TF-IDF + Unicode rules)**; BHASHINI/MuRIL weights **Optional/Unconfigured** |
| **C6** | **Consent Ledger & Compliance Guard** | Non-overridable pre-flight checks blocking unauthorized sends and logging decisions | `/compliance`, `/follow-ups`, `/campaigns` | `compliance.py`, `check_preflight_backend()`, `AuditLog` ORM | **Implemented** (backend-enforced `HTTP 403`) |
| **C7** | **Lightweight Causal Uplift & Offline Attribution** | Separates holdout vs. treatment conversions, Newcombe-Wilson CI, and offline sales | `/campaigns`, `/analytics` | `causal_uplift.py`, `campaign_designer.py`, `campaigns.py`, `analytics.py` | **Implemented** (statistical calculations + holdout schema) |
| **C8** | **WhatsApp-First Growth Copilot with Guided Onboarding** | Surfaces DB-driven setup checklists & daily priority actions for MSME owners | `/copilot`, `/dashboard` | `copilot.py`, `analytics.py` | **Implemented (in-app checklist)**; Live WhatsApp webhook **Pending** |

---

## 7. Core GrowthMitra Workflow

```mermaid
flowchart LR
    C["1. CAPTURE\nLeads, Consent & Events\n(/leads, /compliance)"] --> U["2. UNDERSTAND\nFit / Intent / Confidence\n& Account Graph (/intelligence)"]
    U --> A["3. ACT\nApproved Follow-ups, Brand Content,\nPlanner & Holdout Campaigns"]
    A --> P["4. PROVE\nAttributed & Offline Sales,\nCausal Uplift CI (/analytics)"]
    P --> L["5. LEARN\nOwner-Confirmed Won/Lost Outcomes\n& Model Re-calibration"]
    L -.-> U
```

1. **CAPTURE**: Store unified enquiries, language metadata, and explicit opt-in consent.
2. **UNDERSTAND**: Compute separated Fit/Intent/Confidence tiers, score explanations, and consented group signals.
3. **ACT**: Draft empathy-calibrated follow-ups, verified brand content, planned calendar slots, and consent-filtered campaigns with human approval.
4. **PROVE**: Track conversions, offline UPI/coupon sales, and holdout incremental lift bounds.
5. **LEARN**: Exclude pending leads from binary targets and feed confirmed `won`/`lost` labels into offline ML retraining pipelines (`ml/pipelines/`).

---

## 8. System Architecture

```mermaid
flowchart TB
    User["MSME Owner / Team Browser"] --> FE["React 18 + TypeScript + Vite Frontend\n(15 Routes, TanStack Query v5, Recharts)"]
    FE -->|"Dual Mode Switch\n(VITE_API_BASE_URL)"| Branch{"API Configured?"}
    Branch -->|"No (Unset)"| Demo["Explicit Demo Mode\n(src/data/demoData.ts)"]
    Branch -->|"Yes (/api/v1/* + Bearer JWT)"| Client["Central API Client\n(src/services/apiClient.ts)"]
    Client -->|"REST JSON + CORS"| API["FastAPI Backend\n(app/main.py + 14 v1 Routers)"]
    API --> Guard["Deterministic Consent &\nCompliance Guard (audit_logs)"]
    API --> ORM["SQLAlchemy 2.0 ORM\n(16 Transactional Tables)"]
    API --> ML["Cached ML Service (@lru_cache)\n(ml_service.py -> data/artifacts/*)"]
    ORM --> DB[("PostgreSQL (Production)\nor SQLite Dev Fallback")]
    API -.->|"Configured Adapters Only"| Ext["Optional External Services\n(WhatsApp / LLM / BHASHINI / Neo4j)"]
```

- See [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) for concise boundary notes.

---

## 9. Technology Stack

### Frontend Technologies (`frontend/package.json`)
| Category | Technology & Version |
|---|---|
| UI Runtime | React `^18.3.1`, React DOM `^18.3.1`, TypeScript `^5.5.3` |
| Bundler & Build | Vite `^5.4.8`, `@vitejs/plugin-react` `^4.3.1` |
| Styling & UI | Tailwind CSS `^3.4.13`, `tailwindcss-animate` `^1.0.7`, Radix UI / shadcn components, Lucide React `^0.446.0` |
| Routing & State | React Router DOM `^7.18.7`, TanStack Query `^5.108.7`, React Context (`AppContext`) |
| Forms & Validation | React Hook Form `^7.53.0`, Zod `^3.23.8`, `@hookform/resolvers` `^3.9.0` |
| Charts & Formatting | Recharts `^2.12.7`, `date-fns` `^3.6.0`, `sonner` `^1.5.0` |
| Note | `@supabase/supabase-js` (`^2.58.0`) remains from the UI starter dependencies but is **unused**; the app connects strictly to FastAPI. |

### Backend Technologies (`backend/requirements.txt`)
| Category | Technology & Version |
|---|---|
| Language & Web API | Python `3.11+` (`3.11.8` verified), FastAPI `>=0.135.0` (`0.168.0` installed), Uvicorn `>=0.30.0`, Pydantic `>=2.8.0,<3.0.0`, `pydantic-settings >=2.4.0` |
| Auth & HTTP | Built-in HMAC-SHA256 JWT + PBKDF2-HMAC-SHA256 (`app/core/security.py`), `httpx >=0.27.0`, `requests >=2.31.0` |
| Testing | `pytest >=8.0.0` (verified `9.0.2`), FastAPI `TestClient` |

### Database Technologies
| Layer | Technology & Role |
|---|---|
| Transactional ORM & SQL | SQLAlchemy `>=2.0.30`, PostgreSQL driver `psycopg2-binary >=2.9.9` (`migrations/001_initial_schema.sql`), local SQLite fallback (`growthmitra_local.db`) when `DATABASE_URL` points to default SQLite |
| Vector / Graph Extensions | Optional `pgvector` (commented in `requirements.txt`), NetworkX `>=3.3` active in-process graph engine, `neo4j >=5.24.0` driver ready for Bolt URI |

### AI / Machine Learning Technologies
| Category | Technology |
|---|---|
| Tabular ML & Explainability | `lightgbm >=4.5.0,<4.7.0`, `scikit-learn >=1.5.0,<1.7.0`, `imbalanced-learn >=0.12.0`, `shap >=0.46.0`, `joblib >=1.4.0` |
| Data & Numerics | `numpy >=1.26.4,<2.4.0`, `pandas >=2.2.0,<2.4.0`, `scipy >=1.13.0,<1.16.0`, `pyarrow >=17.0.0`, `Faker >=30.0.0` |
| NLP / Embeddings | Scikit-learn TF-IDF + SVD (`content_embedder.pkl`, `intent_classifier.pkl`, `sentiment_classifier.pkl`), with `sentence-transformers >=3.2.0`, `transformers >=4.45.0`, `faiss-cpu >=1.9.0` listed for optional neural upgrades |

---

## 10. Repository Structure

```text
GrowthMitra/
├── .gitignore                        # Project-wide ignores (preserves data/, ml/, *.pkl, .env.example)
├── README.md                         # Master project overview & setup documentation
├── docs/
│   ├── API_CONTRACT.md               # Implemented /api/v1 REST contracts (47 endpoints)
│   ├── DATABASE_SCHEMA.md            # Transactional DB vs. CSV training data separation
│   ├── INTEGRATION_STATUS.md         # Module matrix & external provider boundaries
│   └── SYSTEM_ARCHITECTURE.md        # System flow & layer separation
├── frontend/
│   ├── .env.example                  # VITE_API_BASE_URL template
│   ├── .gitignore                    # Frontend excludes (node_modules, dist, tsbuildinfo)
│   ├── package.json                  # Dependencies & scripts (dev, build, lint, preview, typecheck)
│   ├── package-lock.json
│   ├── README.md                     # Detailed frontend architecture & page guide
│   └── src/
│       ├── App.tsx                   # React Router v7 routes (15 pages + NotFound)
│       ├── components/               # layout/, shared/, ui/ (shadcn/ui primitives)
│       ├── context/                  # AppContext (EN/TA/HI language switcher)
│       ├── data/                     # Clearly isolated Demo Mode fixtures (demoData.ts)
│       ├── hooks/                    # useApi.ts (TanStack Query), use-toast.ts
│       ├── lib/                      # format.ts (INR, dates), i18n.ts, utils.ts
│       ├── pages/                    # 16 route page components
│       ├── services/                 # apiClient.ts & domain API wrappers (index.ts)
│       └── types/                    # Shared TypeScript interfaces
└── backend/
    ├── .env.example                  # Complete backend, DB, ML & optional integration vars
    ├── .gitignore                    # Python excludes (preserves data/, ml/, models, tests, .env.example)
    ├── requirements.txt              # Python 3.11+ CPU-compatible dependencies
    ├── pytest.ini
    ├── README.md                     # Detailed backend, API, dataset & ML documentation
    ├── RUN_GUIDE.md                  # Offline data generation, training & evaluation CLI steps
    ├── DATA_COLLECTION.md            # Public dataset provenance & acquisition rules
    ├── DATA_DICTIONARY.md            # Column schemas for all 21 synthetic CSV tables
    ├── PREPROCESSING_GUIDE.md        # Leakage prevention & entity resolution rules
    ├── MODEL_DOCUMENTATION.md        # Evaluation metrics & formulas for 10+ models
    ├── app/
    │   ├── main.py                   # FastAPI entrypoint, lifespan DB seed & ML warmup
    │   ├── core/                     # config.py, security.py, exceptions.py, responses.py
    │   ├── db/                       # base.py (SQLAlchemy engine, SessionLocal, get_db)
    │   ├── models/                   # entities.py (16 relational tables)
    │   ├── schemas/                  # contracts.py (Pydantic v2 schemas)
    │   ├── services/                 # ml_service.py, serializers.py
    │   └── api/                      # router.py & v1/ (14 FastAPI router modules)
    ├── migrations/                   # 001_initial_schema.sql (PostgreSQL DDL)
    ├── scripts/                      # seed_db.py (idempotent schema + initial MSME seed)
    ├── tests/                        # conftest.py, test_api_integration.py, test_ml_foundation.py
    ├── ml/                           # Offline data_generation, ingestion, validation, preprocessing,
    │                                 # feature_engineering, graph, training, evaluation, experiments,
    │                                 # inference, pipelines, common
    └── data/                         # raw/ (21 synthetic CSVs >=32k rows + UCI Bank Marketing),
                                      # interim/, processed/, artifacts/, metadata/, reports/
```

---

## 11. Frontend and Backend Responsibilities

- **Frontend (`frontend/src/`)**: Renders accessible MSME workflows, handles UX form validation, manages server-state caching and optimistic refetches via TanStack Query, toggles cleanly between Live API (`DATA_MODE = 'live'`) and Demo Mode (`DATA_MODE = 'demo'`), and surfaces explicit error banners with Retry actions whenever live API calls fail.
- **Backend (`backend/app/`)**: Owns all persistent reads/writes, Pydantic v2 validation, password hashing and JWT verification, deterministic consent and quiet-hour compliance guards, immutable audit trail writes, and cached ML inference (`ml_service.py`).
- **ML Offline Layer (`backend/ml/`)**: Handles synthetic dataset generation, public data ingestion, leakage-safe feature engineering, model training, fairness evaluation, and artifact serialization into `backend/data/artifacts/`.

---

## 12. Database and Data Architecture

- **Operational Database**: Configured via `DATABASE_URL`. Uses PostgreSQL in production (`migrations/001_initial_schema.sql`) and defaults to local SQLite (`backend/growthmitra_local.db`) in development when `.env` is not pointing to a running PostgreSQL server.
- **Core Entities (16 SQL tables)**: `users`, `businesses`, `products`, `leads`, `interactions`, `consent_records`, `follow_ups`, `conversation_messages`, `brand_stories`, `generated_contents`, `planner_posts`, `campaigns`, `sales`, `account_groups`, `account_edges`, and `audit_logs`.
- **Training Datasets vs. Production Data**: Operational endpoints read and write exclusively to the SQL database—never directly to CSV files. Offline ML training consumes 21 synthetic CSVs (`32,000` rows each; `45,650` rows in `campaign_events.csv`) in `backend/data/raw/synthetic/` plus downloaded UCI Bank Marketing (`45,211` rows) in `backend/data/raw/public/bank_marketing/`, with full provenance recorded in `backend/data/metadata/dataset_manifest.json`.
- **Consent & Privacy**: ML preprocessing hashes raw contact identifiers into `pseudonymous_identity_key` values and strictly excludes `pending` outcomes from supervised binary training targets.

---

## 13. AI and Machine Learning Architecture

Models are trained offline via `backend/ml/pipelines/run_all.py` and loaded once into memory at FastAPI startup via `@lru_cache` in `app/services/ml_service.py`:

| Component | Artifact Location (`backend/data/artifacts/`) | Role in Runtime API |
|---|---|---|
| **Lead Conversion & Calibration** | `lead_scoring/lightgbm_model.pkl`, `feature_encoder.pkl`, `calibration_model.pkl` | `POST /api/v1/intelligence/leads/{id}/score` & new lead scoring |
| **Cold-Start Priors** | `lead_scoring/bayesian_priors.json` | Industry/regional Beta-Binomial smoothing when history is sparse |
| **Treatment-Bias IPW** | `lead_scoring/propensity_model.pkl` | Offline contact-propensity propensity debiasing |
| **Multilingual Intent & Sentiment** | `followup/intent_classifier.pkl`, `sentiment_classifier.pkl` | Classifying Tamil/Hindi/English/Tanglish/Hinglish enquiries + deterministic unsubscribe override |
| **Fatigue Governor** | `followup/fatigue_classifier.pkl`, `fatigue_config.json` | Offline fatigue classification + runtime weighted back-off guardrails |
| **Content Novelty Embeddings** | `content/content_embedder.pkl` | TF-IDF + SVD cosine similarity & novelty calculation on `/content/generate` & `/content/{id}` |
| **Causal Uplift & Social Optimizer** | `analytics/experiment_config.json`, `social_planner/planner_config.json` | Offline experiment evaluation & campaign/planner rules |

If `lightgbm_model.pkl` or other `.pkl` artifacts are absent, `ml_service.py` returns an explicit `model_unavailable` status and `/api/v1/ready` reports `unavailable` rather than fabricating ML scores.

---

## 14. API Integration

- **Base URL**: `/api/v1` (configured on the frontend via `VITE_API_BASE_URL=http://localhost:8000/api/v1`).
- **Centralized Client**: [frontend/src/services/apiClient.ts](frontend/src/services/apiClient.ts) attaches `Authorization: Bearer <token>` from `localStorage` (`gm_access_token`), applies a `12000ms` request timeout via `AbortController`, unwraps `{ success, data, meta }`, and throws structured `ApiError` objects on non-2xx responses.
- **Authentication**: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`. When `AUTH_REQUIRED=false` (default local dev), endpoints resolve to the default seeded owner actor (`demo-owner`); set `AUTH_REQUIRED=true` in production to enforce strict Bearer JWT authentication on all workspace endpoints.
- **Full Endpoint Matrix**: See [docs/API_CONTRACT.md](docs/API_CONTRACT.md).

---

## 15. Security, Privacy, and Consent

- **Password & Token Security**: PBKDF2-HMAC-SHA256 password hashing (120,000 iterations + random 16-byte salt) and HMAC-SHA256 JWT signing configured via `SECRET_KEY`.
- **Request Validation & CORS**: Strict Pydantic v2 schemas (`app/schemas/contracts.py`), global standardized error handlers (`app/core/exceptions.py`), and environment-driven `CORS_ORIGINS`.
- **Deterministic Consent Enforcement**: `check_preflight_backend()` blocks outreach with `HTTP 403` whenever consent is `withdrawn` or `missing`, quiet hours (`QUIET_HOURS_START`–`QUIET_HOURS_END`) are active, or `WEEKLY_CONTACT_CAP` would be breached—ML lead scores cannot override these gates.
- **Audit Logging**: Consents, revocations, pre-flight evaluations, blocked sends, campaign launches, and manual overrides are appended to `audit_logs`.
- **Secret Hygiene**: Provider credentials and DB passwords remain in `.env` files (ignored by `.gitignore`), and `GET /api/v1/settings` returns only non-secret configuration flags and connection states.

---

## 16. Installation and Local Setup

### Prerequisites
- **Python**: `3.11+`
- **Node.js**: `18+` (with `npm`)
- **PostgreSQL**: Optional for local dev (defaults to local SQLite `backend/growthmitra_local.db` if `DATABASE_URL` uses the default SQLite path or when PostgreSQL is omitted from `.env`)

### Backend Setup (Windows PowerShell)

```powershell
Set-Location d:\GrowthMitra\backend
Copy-Item .env.example .env -Force
# Optional: if not using local PostgreSQL, comment out DATABASE_URL in .env to use local SQLite automatically
pip install -r requirements.txt
python -m scripts.seed_db
```

*(If deploying with PostgreSQL, create the target database and execute `migrations/001_initial_schema.sql` before seeding, or let `init_schema()` create tables via SQLAlchemy.)*

### Frontend Setup (Windows PowerShell)

```powershell
Set-Location d:\GrowthMitra\frontend
Copy-Item .env.example .env -Force
npm install
```

- Leave `VITE_API_BASE_URL=http://localhost:8000/api/v1` in `frontend/.env` for **Live API Mode**, or clear it to run **Demo Mode**.

---

## 17. Running the Complete Application

Open two Windows PowerShell terminals:

### Terminal 1 — Start FastAPI Backend
```powershell
Set-Location d:\GrowthMitra\backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- **Backend URL**: `http://127.0.0.1:8000`
- **Swagger / OpenAPI Docs**: `http://127.0.0.1:8000/docs`
- **Health Check**: `http://127.0.0.1:8000/api/v1/health`
- **Readiness Check**: `http://127.0.0.1:8000/api/v1/ready`

### Terminal 2 — Start React Vite Frontend
```powershell
Set-Location d:\GrowthMitra\frontend
npm run dev
```
- **Frontend URL**: `http://localhost:5173` (or the Vite port printed in the console; ensure any custom port is listed in backend `CORS_ORIGINS`).

---

## 18. Testing

### Backend & Integration Tests (`pytest`)
Covers 10 ML foundation & guardrail tests (`tests/test_ml_foundation.py`) and 5 end-to-end FastAPI workflow tests (`tests/test_api_integration.py`: health/CORS, auth login, lead CRUD + ML scoring, consent revocation `403` blocking + audit logging, content/campaigns/analytics/supporting modules):

```powershell
Set-Location d:\GrowthMitra\backend
python -m pytest -v
```

### Frontend Verification (`eslint`, `tsc`, `vite build`)

```powershell
Set-Location d:\GrowthMitra\frontend
npm run lint
npm run typecheck
npm run build
```

*Note: Dedicated frontend component unit tests (e.g., Vitest / React Testing Library) are **Not implemented** in `frontend/package.json` yet.*

---

## 19. Deployment

- **Frontend Hosting**: Build static bundle via `npm run build` (`frontend/dist/`) and deploy to any static/CDN host (Vercel, Netlify, Cloudflare Pages, Nginx) with `VITE_API_BASE_URL` pointing to the deployed HTTPS backend `/api/v1` base URL.
- **Backend Hosting**: Deploy `uvicorn app.main:app --host 0.0.0.0 --port $PORT` (note `backend/Dockerfile` is currently an empty placeholder directory and requires a Dockerfile if container deployment is chosen).
- **Production Checklist**:
  1. Provision PostgreSQL (`DATABASE_URL=postgresql+psycopg2://...`) and apply `backend/migrations/001_initial_schema.sql`.
  2. Set a strong `SECRET_KEY`, set `AUTH_REQUIRED=true`, and set `CORS_ORIGINS` to the exact production frontend domain(s).
  3. Ensure `backend/data/artifacts/` and `backend/data/processed/content/market_reference_clean.csv` are present on disk so cached ML models load cleanly on startup.
  4. Supply credentials only for external services you intend to activate (`LLM_PROVIDER`/`LLM_API_KEY`, `WHATSAPP_PROVIDER`/`WHATSAPP_API_TOKEN`, `NEO4J_URI`, `BHASHINI_API_KEY`).

---

## 20. Implementation Status and Roadmap

| Module / Area | Status | Implementation Summary |
|---|---|---|
| **Lead Management** | **Complete** | Full CRUD, filters, search, timeline interactions, notes, consent creation; CSV import runs client-side demo parsing in UI (`CsvImportDialog`). |
| **AI Lead Scoring** | **Complete** | Cached LightGBM + Isotonic calibration + Bayesian priors + Fit/Intent/Confidence reasons + NetworkX consented account graph + slice fairness. |
| **Follow-up Assistant** | **Partial (API Complete / WhatsApp Sandbox)** | DB queues, fatigue governor, sequences, conversation UI, and `403` consent blocks work end to end; live WhatsApp BSP delivery is **Pending** credentials. |
| **Content Assistant** | **Partial (API Complete / Local LLM Fallback)** | Brand RAG story/product retrieval, SVD novelty engine, and deterministic claim verification work end to end; external paid LLM providers are **Pending** keys. |
| **Social Planner** | **Partial (API Complete / Manual Publishing)** | DB scheduling, Month/Week/List calendar, status transitions work end to end; Meta Graph auto-publishing is **Pending**. |
| **Campaign Generator** | **Complete (Analytics Sandbox)** | Consent-filtered audience sizing, holdout assignment percentage, variant previews, and lift UI backed by PostgreSQL/SQLite. |
| **Analytics Dashboard** | **Complete** | Daily KPIs, funnel, time-windowed trends, offline/online sale recording, and uplift interval visualization. |
| **Supporting Modules** | **Complete** | Product Catalogue, Brand Profile, Consent & Compliance Ledger, Growth Copilot checklist, and Workspace Settings/JWT Auth connected to `/api/v1`. |
| **Proposed Next Steps** | **Pending** | Add live WhatsApp BSP webhook adapter, frontend Vitest suite, PostgreSQL `pgvector` semantic RAG index, live Neo4j Bolt sync, and Dockerfile build script. |

---

## 21. Troubleshooting

| Symptom | Cause | Solution |
|---|---|---|
| **Frontend shows "Network error connecting to GrowthMitra backend"** | `VITE_API_BASE_URL` is set, but `uvicorn` is not running on port `8000`. | Start `python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` in `backend/` and check `GET /api/v1/health`. |
| **Browser CORS error** | Frontend runs on a port/host not in `CORS_ORIGINS`. | Add the origin (e.g., `http://localhost:5173`) to `CORS_ORIGINS` in `backend/.env` and restart Uvicorn. |
| **Database connection refused (`5432`)** | `backend/.env` uses default PostgreSQL `DATABASE_URL` without a local PostgreSQL server running. | Start PostgreSQL and create database `growthmitra`, or unset/comment `DATABASE_URL` in `backend/.env` to use local `growthmitra_local.db` SQLite. |
| **ML scoring returns `model_unavailable`** | Missing `.pkl` artifacts in `backend/data/artifacts/`. | Run `python -m ml.pipelines.run_training` (or `python -m ml.pipelines.run_all`) from `backend/`. |
| **`HTTP 401` on API calls** | `AUTH_REQUIRED=true` in `.env` without a stored JWT token. | Register or log in via `/settings` (or `POST /api/v1/auth/login`), or set `AUTH_REQUIRED=false` for local dev. |
| **`HTTP 403` when sending follow-up / approving** | Deterministic Compliance Guard blocked the action due to `withdrawn`/`missing` consent. | Expected safety guardrail behavior—verify lead consent in `/compliance` before contacting. |
| **Frontend shows `Demo Mode — sample data` badge** | `frontend/.env` is missing or `VITE_API_BASE_URL` is empty. | Copy `frontend/.env.example` to `frontend/.env`, verify `VITE_API_BASE_URL=http://localhost:8000/api/v1`, and restart `npm run dev`. |

---

## 22. Conclusion

GrowthMitra delivers a cohesive MSME growth platform uniting a responsive React + TypeScript UI, a versioned FastAPI REST layer, transactional SQL persistence, offline-trained tabular/NLP/novelty ML models, and non-overridable consent compliance enforcement. Further module-level details are documented in [frontend/README.md](frontend/README.md) and [backend/README.md](backend/README.md).
