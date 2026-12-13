"""Canonical dataset schemas, enums, primary keys, and foreign keys for all 21 GrowthMitra synthetic datasets."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class DatasetSchema:
    name: str
    filename: str
    description: str
    primary_key: str
    columns: List[str]
    dtypes: Dict[str, str]
    allowed_values: Dict[str, List[str]] = field(default_factory=dict)
    foreign_keys: Dict[str, Tuple[str, str]] = field(default_factory=dict)
    non_nullable: List[str] = field(default_factory=list)
    min_rows: int = 30000


INDUSTRIES = [
    "Boutique",
    "Handicrafts",
    "Coaching",
    "Education",
    "Clinic",
    "Healthcare",
    "D2C Food",
    "Agriculture",
    "Beauty",
    "Electronics",
    "Local Retail",
    "Professional Services",
]

LANGUAGES = ["English", "Hindi", "Tamil", "Tanglish", "Hinglish"]
SCRIPTS = ["Latin", "Devanagari", "Tamil", "Mixed_Tamil_Latin", "Mixed_Devanagari_Latin"]
LEAD_SOURCES = ["WhatsApp", "Instagram", "Web Form", "QR", "Phone", "Walk-in", "Referral", "CSV Import"]
LEAD_STATUSES = ["new", "contacted", "qualified", "won", "lost", "pending"]
EVENT_TYPES = [
    "enquiry",
    "product_view",
    "price_request",
    "quotation_request",
    "brochure_request",
    "callback_request",
    "appointment_request",
    "referral",
    "purchase",
    "support_request",
]
OUTCOME_VALUES = ["won", "lost", "pending"]
RELATIONSHIP_TYPES = [
    "referred_by",
    "member_of",
    "same_household",
    "associated_with",
    "shared_link",
    "organisation_member",
]
CONSENT_STATUSES = ["granted", "withdrawn", "not_granted"]
CONSENT_PURPOSES = ["marketing", "transactional", "appointment", "service_notification"]
CHANNELS = ["WhatsApp", "SMS", "Email", "Phone", "Instagram", "Web"]
AUDIT_ACTIONS = [
    "prediction",
    "approval",
    "override",
    "send_attempt",
    "send_blocked",
    "consent_change",
    "opt_out",
    "model_inference",
    "campaign_assignment",
]
INTENT_LABELS = [
    "product_enquiry",
    "price_enquiry",
    "purchase_intent",
    "appointment",
    "support",
    "defer",
    "unsubscribe",
    "general_information",
]
SENTIMENT_LABELS = ["positive", "neutral", "negative"]
FATIGUE_LABELS = ["low", "medium", "high"]
FOLLOWUP_ACTIONS = ["continue", "slow_down", "value_only", "pause", "stop"]
STORY_TYPES = [
    "founder_story",
    "product_story",
    "craftsmanship",
    "customer_story",
    "local_community",
    "festival",
    "business_milestone",
]
CONTENT_PILLARS = ["product", "story", "proof", "education", "offer"]
CAMPAIGN_OBJECTIVES = ["enquiries", "sales", "footfall", "win_back", "appointment"]
GROUP_ASSIGNMENTS = ["treatment", "control", "ineligible"]
CAMPAIGN_EVENT_TYPES = [
    "delivered",
    "opened",
    "clicked",
    "replied",
    "enquiry",
    "purchase",
    "offline_conversion",
    "opted_out",
]


DATASET_SCHEMAS: Dict[str, DatasetSchema] = {
    "businesses": DatasetSchema(
        name="businesses",
        filename="businesses.csv",
        description="Registered Indian MSME profiles across industries, cities, languages, and budgets.",
        primary_key="business_id",
        columns=[
            "business_id", "tenant_id", "business_name", "industry", "business_type",
            "state", "city", "pincode", "preferred_language", "secondary_language",
            "target_customer", "average_order_value", "monthly_lead_volume",
            "monthly_marketing_budget", "business_age_months", "created_at",
            "data_source", "record_version",
        ],
        dtypes={
            "business_id": "str", "tenant_id": "str", "business_name": "str",
            "industry": "str", "business_type": "str", "state": "str", "city": "str",
            "pincode": "str", "preferred_language": "str", "secondary_language": "str",
            "target_customer": "str", "average_order_value": "float",
            "monthly_lead_volume": "int", "monthly_marketing_budget": "float",
            "business_age_months": "int", "created_at": "datetime",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"industry": INDUSTRIES, "preferred_language": LANGUAGES},
        non_nullable=["business_id", "tenant_id", "business_name", "industry", "state", "created_at", "data_source"],
    ),
    "products": DatasetSchema(
        name="products",
        filename="products.csv",
        description="MSME product and service catalogue with pricing, margin, stock, and deterministic claim rules.",
        primary_key="product_id",
        columns=[
            "product_id", "tenant_id", "product_name", "category", "description",
            "price", "discount_allowed", "maximum_discount_percentage", "minimum_margin",
            "available_stock", "approved_claims", "prohibited_claims", "product_language",
            "active", "created_at", "data_source", "record_version",
        ],
        dtypes={
            "product_id": "str", "tenant_id": "str", "product_name": "str",
            "category": "str", "description": "str", "price": "float",
            "discount_allowed": "bool", "maximum_discount_percentage": "float",
            "minimum_margin": "float", "available_stock": "int",
            "approved_claims": "str", "prohibited_claims": "str",
            "product_language": "str", "active": "bool", "created_at": "datetime",
            "data_source": "str", "record_version": "str",
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id")},
        non_nullable=["product_id", "tenant_id", "product_name", "price", "data_source"],
    ),
    "leads": DatasetSchema(
        name="leads",
        filename="leads.csv",
        description="Unified MSME lead records with source, language, budget, consent, and lifecycle status.",
        primary_key="lead_id",
        columns=[
            "lead_id", "tenant_id", "customer_id", "source", "industry", "locality",
            "state", "pincode", "language", "script", "requirement", "budget_min",
            "budget_max", "assigned_to", "created_at", "status", "consent_status",
            "contacted_flag", "data_source", "record_version",
        ],
        dtypes={
            "lead_id": "str", "tenant_id": "str", "customer_id": "str",
            "source": "str", "industry": "str", "locality": "str", "state": "str",
            "pincode": "str", "language": "str", "script": "str", "requirement": "str",
            "budget_min": "float", "budget_max": "float", "assigned_to": "str",
            "created_at": "datetime", "status": "str", "consent_status": "str",
            "contacted_flag": "bool", "data_source": "str", "record_version": "str",
        },
        allowed_values={
            "source": LEAD_SOURCES,
            "industry": INDUSTRIES,
            "language": LANGUAGES,
            "script": SCRIPTS,
            "status": LEAD_STATUSES,
            "consent_status": CONSENT_STATUSES,
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id")},
        non_nullable=["lead_id", "tenant_id", "customer_id", "source", "created_at", "status", "consent_status"],
    ),
    "customer_identity": DatasetSchema(
        name="customer_identity",
        filename="customer_identity.csv",
        description="Pseudonymized customer identity resolution table linking leads to identity match groups without raw PII.",
        primary_key="lead_id",
        columns=[
            "customer_id", "tenant_id", "lead_id", "pseudonymous_identity_key",
            "identity_match_group", "identity_source", "match_confidence",
            "created_at", "data_source", "record_version",
        ],
        dtypes={
            "customer_id": "str", "tenant_id": "str", "lead_id": "str",
            "pseudonymous_identity_key": "str", "identity_match_group": "str",
            "identity_source": "str", "match_confidence": "float",
            "created_at": "datetime", "data_source": "str", "record_version": "str",
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["customer_id", "tenant_id", "lead_id", "pseudonymous_identity_key", "identity_match_group"],
    ),
    "lead_events": DatasetSchema(
        name="lead_events",
        filename="lead_events.csv",
        description="Timestamped lead behavioural events (enquiries, price requests, quotations, purchases).",
        primary_key="event_id",
        columns=[
            "event_id", "tenant_id", "lead_id", "event_type", "event_source",
            "event_timestamp", "event_value", "campaign_id", "event_metadata",
            "data_source", "record_version",
        ],
        dtypes={
            "event_id": "str", "tenant_id": "str", "lead_id": "str",
            "event_type": "str", "event_source": "str", "event_timestamp": "datetime",
            "event_value": "float", "campaign_id": "str", "event_metadata": "str",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"event_type": EVENT_TYPES},
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["event_id", "tenant_id", "lead_id", "event_type", "event_timestamp"],
    ),
    "interactions": DatasetSchema(
        name="interactions",
        filename="interactions.csv",
        description="Inbound and outbound lead communication interactions with response latency and intent/sentiment.",
        primary_key="interaction_id",
        columns=[
            "interaction_id", "tenant_id", "lead_id", "interaction_type", "direction",
            "interaction_timestamp", "response_time_seconds", "message_language",
            "intent_label", "sentiment_label", "owner_id", "channel",
            "data_source", "record_version",
        ],
        dtypes={
            "interaction_id": "str", "tenant_id": "str", "lead_id": "str",
            "interaction_type": "str", "direction": "str",
            "interaction_timestamp": "datetime", "response_time_seconds": "float",
            "message_language": "str", "intent_label": "str", "sentiment_label": "str",
            "owner_id": "str", "channel": "str", "data_source": "str", "record_version": "str",
        },
        allowed_values={
            "direction": ["inbound", "outbound"],
            "message_language": LANGUAGES,
            "intent_label": INTENT_LABELS,
            "sentiment_label": SENTIMENT_LABELS,
            "channel": CHANNELS,
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["interaction_id", "tenant_id", "lead_id", "direction", "interaction_timestamp"],
    ),
    "outcomes": DatasetSchema(
        name="outcomes",
        filename="outcomes.csv",
        description="Lead conversion outcomes (won/lost/pending) with contact treatment flags and propensity scores.",
        primary_key="outcome_id",
        columns=[
            "outcome_id", "tenant_id", "lead_id", "outcome", "conversion_value",
            "outcome_date", "contacted_flag", "contact_probability", "outcome_source",
            "label_timestamp", "data_source", "record_version",
        ],
        dtypes={
            "outcome_id": "str", "tenant_id": "str", "lead_id": "str",
            "outcome": "str", "conversion_value": "float", "outcome_date": "datetime",
            "contacted_flag": "bool", "contact_probability": "float",
            "outcome_source": "str", "label_timestamp": "datetime",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"outcome": OUTCOME_VALUES},
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["outcome_id", "tenant_id", "lead_id", "outcome", "label_timestamp"],
    ),
    "relationships": DatasetSchema(
        name="relationships",
        filename="relationships.csv",
        description="First-party consented entity relationships for Neo4j account-graph intent intelligence.",
        primary_key="relationship_id",
        columns=[
            "relationship_id", "tenant_id", "source_entity_id", "target_entity_id",
            "relationship_type", "evidence_source", "evidence_timestamp",
            "confidence", "data_source", "record_version",
        ],
        dtypes={
            "relationship_id": "str", "tenant_id": "str", "source_entity_id": "str",
            "target_entity_id": "str", "relationship_type": "str",
            "evidence_source": "str", "evidence_timestamp": "datetime",
            "confidence": "float", "data_source": "str", "record_version": "str",
        },
        allowed_values={"relationship_type": RELATIONSHIP_TYPES},
        foreign_keys={
            "tenant_id": ("businesses", "tenant_id"),
            "source_entity_id": ("leads", "lead_id"),
            "target_entity_id": ("leads", "lead_id"),
        },
        non_nullable=["relationship_id", "tenant_id", "source_entity_id", "target_entity_id", "relationship_type"],
    ),
    "consent": DatasetSchema(
        name="consent",
        filename="consent.csv",
        description="Authoritative consent ledger tracking opt-in, purpose, channel, evidence, and withdrawals.",
        primary_key="consent_id",
        columns=[
            "consent_id", "tenant_id", "lead_id", "purpose", "channel",
            "consent_status", "consent_timestamp", "consent_method",
            "evidence_reference", "withdrawal_timestamp", "policy_version",
            "data_source", "record_version",
        ],
        dtypes={
            "consent_id": "str", "tenant_id": "str", "lead_id": "str",
            "purpose": "str", "channel": "str", "consent_status": "str",
            "consent_timestamp": "datetime", "consent_method": "str",
            "evidence_reference": "str", "withdrawal_timestamp": "datetime",
            "policy_version": "str", "data_source": "str", "record_version": "str",
        },
        allowed_values={
            "purpose": CONSENT_PURPOSES,
            "channel": CHANNELS,
            "consent_status": CONSENT_STATUSES,
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["consent_id", "tenant_id", "lead_id", "purpose", "channel", "consent_status"],
    ),
    "audit_events": DatasetSchema(
        name="audit_events",
        filename="audit_events.csv",
        description="Immutable compliance and ML decision audit log.",
        primary_key="audit_id",
        columns=[
            "audit_id", "tenant_id", "actor_id", "actor_type", "action",
            "entity_type", "entity_id", "model_version", "reason_codes",
            "decision", "timestamp", "data_source", "record_version",
        ],
        dtypes={
            "audit_id": "str", "tenant_id": "str", "actor_id": "str",
            "actor_type": "str", "action": "str", "entity_type": "str",
            "entity_id": "str", "model_version": "str", "reason_codes": "str",
            "decision": "str", "timestamp": "datetime", "data_source": "str",
            "record_version": "str",
        },
        allowed_values={"action": AUDIT_ACTIONS},
        foreign_keys={"tenant_id": ("businesses", "tenant_id")},
        non_nullable=["audit_id", "tenant_id", "actor_id", "action", "entity_id", "decision", "timestamp"],
    ),
    "conversations": DatasetSchema(
        name="conversations",
        filename="conversations.csv",
        description="Multilingual and code-mixed MSME WhatsApp/channel message threads.",
        primary_key="message_id",
        columns=[
            "conversation_id", "message_id", "tenant_id", "lead_id", "sender_type",
            "message_text", "language", "script", "timestamp", "reply_delay_seconds",
            "channel", "campaign_id", "data_source", "record_version",
        ],
        dtypes={
            "conversation_id": "str", "message_id": "str", "tenant_id": "str",
            "lead_id": "str", "sender_type": "str", "message_text": "str",
            "language": "str", "script": "str", "timestamp": "datetime",
            "reply_delay_seconds": "float", "channel": "str", "campaign_id": "str",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"language": LANGUAGES, "script": SCRIPTS, "sender_type": ["lead", "business", "agent"]},
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["conversation_id", "message_id", "tenant_id", "lead_id", "sender_type", "message_text", "timestamp"],
    ),
    "followup_labels": DatasetSchema(
        name="followup_labels",
        filename="followup_labels.csv",
        description="Reviewed fatigue, disengagement, intent, and recommended action labels linked to messages.",
        primary_key="label_id",
        columns=[
            "label_id", "message_id", "fatigue_label", "disengagement_label",
            "intent_label", "recommended_action", "reviewer", "annotation_source",
            "data_source", "record_version",
        ],
        dtypes={
            "label_id": "str", "message_id": "str", "fatigue_label": "str",
            "disengagement_label": "bool", "intent_label": "str",
            "recommended_action": "str", "reviewer": "str",
            "annotation_source": "str", "data_source": "str", "record_version": "str",
        },
        allowed_values={
            "fatigue_label": FATIGUE_LABELS,
            "intent_label": INTENT_LABELS,
            "recommended_action": FOLLOWUP_ACTIONS,
        },
        foreign_keys={"message_id": ("conversations", "message_id")},
        non_nullable=["label_id", "message_id", "fatigue_label", "intent_label", "recommended_action"],
    ),
    "brand_stories": DatasetSchema(
        name="brand_stories",
        filename="brand_stories.csv",
        description="MSME brand stories and approved founder/craftsmanship narratives for grounded RAG.",
        primary_key="story_id",
        columns=[
            "story_id", "tenant_id", "story_type", "story_text", "language",
            "tone", "approved_flag", "consent_reference", "created_at",
            "data_source", "record_version",
        ],
        dtypes={
            "story_id": "str", "tenant_id": "str", "story_type": "str",
            "story_text": "str", "language": "str", "tone": "str",
            "approved_flag": "bool", "consent_reference": "str",
            "created_at": "datetime", "data_source": "str", "record_version": "str",
        },
        allowed_values={"story_type": STORY_TYPES, "language": LANGUAGES},
        foreign_keys={"tenant_id": ("businesses", "tenant_id")},
        non_nullable=["story_id", "tenant_id", "story_type", "story_text", "language"],
    ),
    "content_posts": DatasetSchema(
        name="content_posts",
        filename="content_posts.csv",
        description="MSME marketing content posts with novelty, similarity, claim check, and downstream outcomes.",
        primary_key="post_id",
        columns=[
            "post_id", "tenant_id", "campaign_id", "caption", "content_language",
            "content_angle", "content_pillar", "novelty_score", "similarity_score",
            "claim_check_status", "approval_status", "published_at", "impressions",
            "clicks", "leads_generated", "sales_generated", "data_source", "record_version",
        ],
        dtypes={
            "post_id": "str", "tenant_id": "str", "campaign_id": "str",
            "caption": "str", "content_language": "str", "content_angle": "str",
            "content_pillar": "str", "novelty_score": "float",
            "similarity_score": "float", "claim_check_status": "str",
            "approval_status": "str", "published_at": "datetime",
            "impressions": "int", "clicks": "int", "leads_generated": "int",
            "sales_generated": "int", "data_source": "str", "record_version": "str",
        },
        allowed_values={"content_language": LANGUAGES, "content_pillar": CONTENT_PILLARS},
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "campaign_id": ("campaigns", "campaign_id")},
        non_nullable=["post_id", "tenant_id", "caption", "content_language", "content_pillar"],
    ),
    "content_market_reference": DatasetSchema(
        name="content_market_reference",
        filename="content_market_reference.csv",
        description="Synthetic market reference content corpus for anti-homogenisation novelty scoring.",
        primary_key="reference_id",
        columns=[
            "reference_id", "industry", "content_text", "language", "content_angle",
            "source_type", "licence", "source_reference", "embedding_version",
            "data_source", "record_version",
        ],
        dtypes={
            "reference_id": "str", "industry": "str", "content_text": "str",
            "language": "str", "content_angle": "str", "source_type": "str",
            "licence": "str", "source_reference": "str", "embedding_version": "str",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"industry": INDUSTRIES, "language": LANGUAGES},
        non_nullable=["reference_id", "industry", "content_text", "language"],
    ),
    "social_calendar": DatasetSchema(
        name="social_calendar",
        filename="social_calendar.csv",
        description="Authentic Indian national/regional festival dates and clearly labeled synthetic local MSME events.",
        primary_key="calendar_id",
        columns=[
            "calendar_id", "event_name", "event_date", "event_type", "region",
            "state", "business_relevance", "recommended_content_pillar",
            "language", "source_reference", "data_source", "record_version",
        ],
        dtypes={
            "calendar_id": "str", "event_name": "str", "event_date": "date",
            "event_type": "str", "region": "str", "state": "str",
            "business_relevance": "float", "recommended_content_pillar": "str",
            "language": "str", "source_reference": "str", "data_source": "str",
            "record_version": "str",
        },
        allowed_values={"recommended_content_pillar": CONTENT_PILLARS, "language": LANGUAGES},
        non_nullable=["calendar_id", "event_name", "event_date", "event_type", "data_source"],
    ),
    "campaigns": DatasetSchema(
        name="campaigns",
        filename="campaigns.csv",
        description="Marketing campaigns with objective, budget, channel, holdout rate, and lifecycle status.",
        primary_key="campaign_id",
        columns=[
            "campaign_id", "tenant_id", "campaign_name", "objective", "budget",
            "start_date", "end_date", "channel", "target_language",
            "holdout_percentage", "campaign_status", "data_source", "record_version",
        ],
        dtypes={
            "campaign_id": "str", "tenant_id": "str", "campaign_name": "str",
            "objective": "str", "budget": "float", "start_date": "date",
            "end_date": "date", "channel": "str", "target_language": "str",
            "holdout_percentage": "float", "campaign_status": "str",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"objective": CAMPAIGN_OBJECTIVES, "channel": CHANNELS, "target_language": LANGUAGES},
        foreign_keys={"tenant_id": ("businesses", "tenant_id")},
        non_nullable=["campaign_id", "tenant_id", "campaign_name", "objective", "start_date", "end_date"],
    ),
    "campaign_assignments": DatasetSchema(
        name="campaign_assignments",
        filename="campaign_assignments.csv",
        description="Consent-verified randomized treatment/control/ineligible assignments for causal uplift.",
        primary_key="assignment_id",
        columns=[
            "assignment_id", "tenant_id", "campaign_id", "lead_id",
            "group_assignment", "assignment_timestamp", "eligibility_status",
            "consent_check_status", "randomization_seed", "assignment_probability",
            "data_source", "record_version",
        ],
        dtypes={
            "assignment_id": "str", "tenant_id": "str", "campaign_id": "str",
            "lead_id": "str", "group_assignment": "str",
            "assignment_timestamp": "datetime", "eligibility_status": "str",
            "consent_check_status": "str", "randomization_seed": "int",
            "assignment_probability": "float", "data_source": "str", "record_version": "str",
        },
        allowed_values={"group_assignment": GROUP_ASSIGNMENTS},
        foreign_keys={
            "tenant_id": ("businesses", "tenant_id"),
            "campaign_id": ("campaigns", "campaign_id"),
            "lead_id": ("leads", "lead_id"),
        },
        non_nullable=["assignment_id", "tenant_id", "campaign_id", "lead_id", "group_assignment"],
    ),
    "campaign_events": DatasetSchema(
        name="campaign_events",
        filename="campaign_events.csv",
        description="Causal campaign funnel events (delivered -> opened -> clicked -> purchase/offline_conversion).",
        primary_key="event_id",
        columns=[
            "event_id", "tenant_id", "campaign_id", "lead_id", "event_type",
            "event_timestamp", "tracking_code", "channel", "attributed_revenue",
            "data_source", "record_version",
        ],
        dtypes={
            "event_id": "str", "tenant_id": "str", "campaign_id": "str",
            "lead_id": "str", "event_type": "str", "event_timestamp": "datetime",
            "tracking_code": "str", "channel": "str", "attributed_revenue": "float",
            "data_source": "str", "record_version": "str",
        },
        allowed_values={"event_type": CAMPAIGN_EVENT_TYPES, "channel": CHANNELS},
        foreign_keys={
            "tenant_id": ("businesses", "tenant_id"),
            "campaign_id": ("campaigns", "campaign_id"),
            "lead_id": ("leads", "lead_id"),
        },
        non_nullable=["event_id", "tenant_id", "campaign_id", "lead_id", "event_type", "event_timestamp"],
    ),
    "sales": DatasetSchema(
        name="sales",
        filename="sales.csv",
        description="Online and offline INR sales transactions linked to leads and campaigns with hashed payment refs.",
        primary_key="sale_id",
        columns=[
            "sale_id", "tenant_id", "lead_id", "campaign_id", "transaction_date",
            "amount", "payment_reference_hash", "coupon_code", "attribution_source",
            "verification_status", "data_source", "record_version",
        ],
        dtypes={
            "sale_id": "str", "tenant_id": "str", "lead_id": "str",
            "campaign_id": "str", "transaction_date": "datetime", "amount": "float",
            "payment_reference_hash": "str", "coupon_code": "str",
            "attribution_source": "str", "verification_status": "str",
            "data_source": "str", "record_version": "str",
        },
        foreign_keys={"tenant_id": ("businesses", "tenant_id"), "lead_id": ("leads", "lead_id")},
        non_nullable=["sale_id", "tenant_id", "lead_id", "transaction_date", "amount"],
    ),
    "language_samples": DatasetSchema(
        name="language_samples",
        filename="language_samples.csv",
        description="Multilingual and code-mixed MSME language benchmark samples (English, Hindi, Tamil, Hinglish, Tanglish).",
        primary_key="sample_id",
        columns=[
            "sample_id", "text", "language", "script", "intent", "sentiment",
            "code_mixed_flag", "transliteration", "annotation_source",
            "reviewer_status", "split", "data_source", "record_version",
        ],
        dtypes={
            "sample_id": "str", "text": "str", "language": "str", "script": "str",
            "intent": "str", "sentiment": "str", "code_mixed_flag": "bool",
            "transliteration": "str", "annotation_source": "str",
            "reviewer_status": "str", "split": "str", "data_source": "str",
            "record_version": "str",
        },
        allowed_values={
            "language": LANGUAGES,
            "script": SCRIPTS,
            "intent": INTENT_LABELS,
            "sentiment": SENTIMENT_LABELS,
            "split": ["train", "val", "test"],
        },
        non_nullable=["sample_id", "text", "language", "script", "intent", "sentiment", "split"],
    ),
}
