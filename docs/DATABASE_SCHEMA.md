# GrowthMitra Transactional Database Schema

Defined in `backend/app/models/entities.py` and `backend/migrations/001_initial_schema.sql`.

## Core Tables & Relationships

- `users`: Owner/team accounts (`id`, `email`, `full_name`, `role`, `hashed_password` PBKDF2-SHA256, `active`).
- `businesses`: MSME workspace profile, language preferences, brand glossary (`extra_profile` JSON), and compliance settings (`settings_json` JSON).
- `products`: Product/service catalogue linked to `businesses.id` with `price`, `stock`, `approved_claims`, `prohibited_claims`, `discount_limit_pct`, `min_margin_pct`, `active`.
- `leads`: Unified lead records linked to `businesses.id` with separate `fit_score`, `intent_score`, `confidence`, composite `score`, `temperature`, `status`, `consent_status`, `budget_range`, and `customer_id`.
- `interactions`: Chronological lead events/notes/replies linked to `leads.id`.
- `consent_records`: Authoritative consent ledger (`purpose`, `channel`, `status`, `granted_at`, `withdrawn_at`, `policy_version`, `evidence_ref`) linked to `leads.id`.
- `follow_ups`: Follow-up queue, fatigue score, and back-off governor state linked to `leads.id`.
- `conversation_messages`: WhatsApp/channel message history linked to `leads.id`.
- `brand_stories` & `generated_contents`: Grounded brand narratives and AI-drafted content with novelty/similarity and claim verification payloads.
- `planner_posts`: Social media calendar entries (`date`, `time`, `platform`, `pillar`, `status`, `verified_event`).
- `campaigns`: Campaigns with consent-filtered audience counts, holdout %, conversions, and lift/CI fields.
- `sales`: Online/offline attributed sales linked to `leads.id` and optionally `campaigns.id`.
- `account_groups` & `account_edges`: Consented first-party buying-group relationships.
- `audit_logs`: Immutable compliance, consent, and AI decision audit trail.

## CSV vs Transactional Database Separation

- `backend/data/raw/synthetic/*.csv` and `backend/data/processed/*` are strictly for ML training, validation, and offline evaluation.
- Runtime application CRUD operates exclusively against the SQL database (`DATABASE_URL`).
- Initial demo records are loaded idempotently via `backend/scripts/seed_db.py`.
