# GrowthMitra System Architecture

## Overview

GrowthMitra connects a React + TypeScript + Vite frontend (`frontend/`) to a Python FastAPI backend (`backend/app/`) backed by SQLAlchemy transactional persistence (`PostgreSQL` in production, `SQLite` local dev option) and pre-trained Python ML inference services (`backend/ml/` + `backend/data/artifacts/`).

```mermaid
flowchart LR
    UI["React + Vite Frontend\n(15 Routes, TanStack Query)"] -->|"REST JSON + Bearer JWT\n(/api/v1/*)"| API["FastAPI Backend\n(app/main.py + v1 routers)"]
    API -->|"SQLAlchemy ORM"| DB[("PostgreSQL / Local SQLite\nTransactional DB")]
    API -->|"In-process cached models"| ML["ML Inference Service\n(LightGBM, Bayesian, TF-IDF, SVD)"]
    API -->|"Deterministic Guard"| GUARD["Consent & Compliance Guard\n(DPDP, Quiet Hours, Caps, Audit)"]
    ML -->|"Reads trained artifacts"| ART[("backend/data/artifacts/*")]
    API -.->|"Adapter (if credentials set)"| EXT["External Providers\n(WhatsApp / LLM / BHASHINI / Neo4j)"]
```

## Layer Responsibilities

1. **Frontend (`frontend/src/`)**: UI rendering, accessibility, client-side form UX, TanStack Query server-state caching, loading/error/retry states, and strict dual-mode operation (`demo` when `VITE_API_BASE_URL` is unset; `live` when configured, with **no silent demo fallback** on live errors).
2. **Backend API & Services (`backend/app/`)**: Input validation (Pydantic v2), JWT authentication, CORS, transactional SQL persistence, deterministic consent enforcement (`403` block + audit logging), and ML inference invocation.
3. **ML Foundation (`backend/ml/`)**: Offline synthetic generation (`32,000+` rows across 21 CSVs), preprocessing, leakage-safe feature engineering, model training, evaluation, and fairness auditing. Web API requests never retrain models.
4. **External Integrations**: WhatsApp Business API, live social auto-publishing, paid LLMs, Neo4j Bolt server, and BHASHINI ASR are isolated behind configuration checks and explicitly marked as sandbox/unconfigured when credentials are absent.
