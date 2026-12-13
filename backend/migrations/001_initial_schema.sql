-- GrowthMitra Initial PostgreSQL Schema (Migration 001)
-- Compatible with PostgreSQL 15+ (pgvector optional for RAG embeddings)

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(64) PRIMARY KEY,
    email VARCHAR(160) UNIQUE NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    role VARCHAR(40) NOT NULL DEFAULT 'owner',
    hashed_password VARCHAR(256) NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS businesses (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    type VARCHAR(120) NOT NULL,
    location VARCHAR(160) NOT NULL,
    primary_language VARCHAR(40) NOT NULL DEFAULT 'Tamil',
    secondary_languages JSONB NOT NULL DEFAULT '[]'::jsonb,
    owner_name VARCHAR(120) NOT NULL,
    extra_profile JSONB NOT NULL DEFAULT '{}'::jsonb,
    settings_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    name VARCHAR(160) NOT NULL,
    category VARCHAR(80) NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0,
    approved_claims JSONB NOT NULL DEFAULT '[]'::jsonb,
    prohibited_claims JSONB NOT NULL DEFAULT '[]'::jsonb,
    discount_limit_pct DOUBLE PRECISION NOT NULL DEFAULT 10.0,
    min_margin_pct DOUBLE PRECISION NOT NULL DEFAULT 20.0,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    customer_id VARCHAR(64) NOT NULL,
    name VARCHAR(160) NOT NULL,
    phone VARCHAR(40) NOT NULL DEFAULT '',
    requirement TEXT NOT NULL DEFAULT '',
    source VARCHAR(60) NOT NULL DEFAULT 'WhatsApp',
    location VARCHAR(120) NOT NULL DEFAULT '',
    language VARCHAR(40) NOT NULL DEFAULT 'English',
    score INTEGER NOT NULL DEFAULT 50,
    fit_score INTEGER NOT NULL DEFAULT 50,
    intent_score INTEGER NOT NULL DEFAULT 50,
    confidence INTEGER NOT NULL DEFAULT 25,
    temperature VARCHAR(24) NOT NULL DEFAULT 'unclear',
    status VARCHAR(24) NOT NULL DEFAULT 'new',
    owner VARCHAR(120) NOT NULL DEFAULT 'Lakshmi',
    consent_status VARCHAR(24) NOT NULL DEFAULT 'missing',
    budget_range VARCHAR(80) NOT NULL DEFAULT 'Unknown',
    group_id VARCHAR(64),
    notes TEXT,
    last_interaction_at VARCHAR(40) NOT NULL,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS interactions (
    id VARCHAR(64) PRIMARY KEY,
    lead_id VARCHAR(64) NOT NULL REFERENCES leads(id),
    type VARCHAR(40) NOT NULL,
    summary TEXT NOT NULL,
    direction VARCHAR(24) NOT NULL,
    language VARCHAR(40),
    actor VARCHAR(120),
    at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS consent_records (
    id VARCHAR(64) PRIMARY KEY,
    lead_id VARCHAR(64) REFERENCES leads(id),
    contact_name VARCHAR(160) NOT NULL,
    phone VARCHAR(40) NOT NULL DEFAULT '',
    purpose VARCHAR(120) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    status VARCHAR(24) NOT NULL,
    granted_at VARCHAR(40),
    method VARCHAR(80) NOT NULL DEFAULT 'WhatsApp opt-in',
    policy_version VARCHAR(32) NOT NULL DEFAULT 'v1.2',
    withdrawn_at VARCHAR(40),
    evidence_ref VARCHAR(120) NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS follow_ups (
    id VARCHAR(64) PRIMARY KEY,
    lead_id VARCHAR(64) NOT NULL REFERENCES leads(id),
    recommended_action VARCHAR(200) NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'pending',
    fatigue_score INTEGER NOT NULL DEFAULT 20,
    back_off_action VARCHAR(32) NOT NULL DEFAULT 'continue',
    language VARCHAR(40) NOT NULL DEFAULT 'English',
    last_message_at VARCHAR(40) NOT NULL,
    last_message TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    id VARCHAR(64) PRIMARY KEY,
    lead_id VARCHAR(64) NOT NULL REFERENCES leads(id),
    sender VARCHAR(24) NOT NULL,
    body TEXT NOT NULL,
    language VARCHAR(40),
    status VARCHAR(24) DEFAULT 'sent',
    at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS brand_stories (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    title VARCHAR(200) NOT NULL,
    summary TEXT NOT NULL,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS generated_contents (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    angle VARCHAR(32) NOT NULL,
    headline VARCHAR(240) NOT NULL,
    caption TEXT NOT NULL,
    cta VARCHAR(240) NOT NULL,
    language VARCHAR(40) NOT NULL,
    novelty_score DOUBLE PRECISION NOT NULL,
    similarity_pct DOUBLE PRECISION NOT NULL,
    claim_status VARCHAR(32) NOT NULL,
    claims_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    ai_disclosure TEXT NOT NULL,
    approved BOOLEAN NOT NULL DEFAULT FALSE,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS planner_posts (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    date VARCHAR(20) NOT NULL,
    time VARCHAR(16) NOT NULL,
    platform VARCHAR(32) NOT NULL,
    pillar VARCHAR(32) NOT NULL,
    angle VARCHAR(240) NOT NULL,
    language VARCHAR(40) NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'draft',
    caption_preview TEXT NOT NULL,
    verified_event BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS campaigns (
    id VARCHAR(64) PRIMARY KEY,
    business_id VARCHAR(64) NOT NULL REFERENCES businesses(id),
    name VARCHAR(200) NOT NULL,
    objective VARCHAR(40) NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'draft',
    audience_size INTEGER NOT NULL DEFAULT 0,
    eligible INTEGER NOT NULL DEFAULT 0,
    blocked INTEGER NOT NULL DEFAULT 0,
    missing_consent INTEGER NOT NULL DEFAULT 0,
    budget DOUBLE PRECISION NOT NULL DEFAULT 0,
    spend DOUBLE PRECISION NOT NULL DEFAULT 0,
    start_date VARCHAR(40) NOT NULL,
    end_date VARCHAR(40) NOT NULL,
    channels JSONB NOT NULL DEFAULT '[]'::jsonb,
    language VARCHAR(40) NOT NULL DEFAULT 'Tamil',
    holdout_pct DOUBLE PRECISION NOT NULL DEFAULT 20.0,
    treatment_conversions INTEGER NOT NULL DEFAULT 0,
    holdout_conversions INTEGER NOT NULL DEFAULT 0,
    attributed_conversions INTEGER NOT NULL DEFAULT 0,
    offline_conversions INTEGER NOT NULL DEFAULT 0,
    lift_estimate_pct DOUBLE PRECISION,
    lift_ci JSONB,
    measurement_status VARCHAR(24) NOT NULL DEFAULT 'insufficient',
    variants_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS sales (
    id VARCHAR(64) PRIMARY KEY,
    lead_id VARCHAR(64) NOT NULL REFERENCES leads(id),
    campaign_id VARCHAR(64) REFERENCES campaigns(id),
    amount DOUBLE PRECISION NOT NULL,
    attribution_method VARCHAR(40) NOT NULL,
    at VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS account_groups (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    group_type VARCHAR(40) NOT NULL,
    members_json JSONB NOT NULL DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS account_edges (
    id VARCHAR(64) PRIMARY KEY,
    from_entity VARCHAR(64) NOT NULL,
    to_entity VARCHAR(64) NOT NULL,
    relationship VARCHAR(160) NOT NULL,
    evidence_confidence VARCHAR(24) NOT NULL DEFAULT 'medium',
    consented BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR(64) PRIMARY KEY,
    actor VARCHAR(120) NOT NULL,
    action VARCHAR(120) NOT NULL,
    entity VARCHAR(160) NOT NULL,
    decision VARCHAR(40) NOT NULL,
    reason TEXT NOT NULL,
    at VARCHAR(40) NOT NULL
);
