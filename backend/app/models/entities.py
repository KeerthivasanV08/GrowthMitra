"""Unified transactional ORM schema matching GrowthMitra frontend & ML entities."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(40), default="owner", nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(256), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    type: Mapped[str] = mapped_column(String(120), nullable=False)
    location: Mapped[str] = mapped_column(String(160), nullable=False)
    primary_language: Mapped[str] = mapped_column(String(40), default="Tamil", nullable=False)
    secondary_languages: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    owner_name: Mapped[str] = mapped_column(String(120), nullable=False)
    extra_profile: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    settings_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    updated_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    approved_claims: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    prohibited_claims: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    discount_limit_pct: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)
    min_margin_pct: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), default="", nullable=False)
    requirement: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source: Mapped[str] = mapped_column(String(60), default="WhatsApp", nullable=False)
    location: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    language: Mapped[str] = mapped_column(String(40), default="English", nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    fit_score: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    intent_score: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    confidence: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    temperature: Mapped[str] = mapped_column(String(24), default="unclear", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="new", index=True, nullable=False)
    owner: Mapped[str] = mapped_column(String(120), default="Lakshmi", nullable=False)
    consent_status: Mapped[str] = mapped_column(String(24), default="missing", index=True, nullable=False)
    budget_range: Mapped[str] = mapped_column(String(80), default="Unknown", nullable=False)
    group_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_interaction_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    lead_id: Mapped[str] = mapped_column(String(64), ForeignKey("leads.id"), index=True, nullable=False)
    type: Mapped[str] = mapped_column(String(40), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    direction: Mapped[str] = mapped_column(String(24), nullable=False)
    language: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    actor: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    lead_id: Mapped[Optional[str]] = mapped_column(String(64), ForeignKey("leads.id"), index=True, nullable=True)
    contact_name: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), default="", nullable=False)
    purpose: Mapped[str] = mapped_column(String(120), nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(24), index=True, nullable=False)
    granted_at: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    method: Mapped[str] = mapped_column(String(80), default="WhatsApp opt-in", nullable=False)
    policy_version: Mapped[str] = mapped_column(String(32), default="v1.2", nullable=False)
    withdrawn_at: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    evidence_ref: Mapped[str] = mapped_column(String(120), default="", nullable=False)


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    lead_id: Mapped[str] = mapped_column(String(64), ForeignKey("leads.id"), index=True, nullable=False)
    recommended_action: Mapped[str] = mapped_column(String(200), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    fatigue_score: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    back_off_action: Mapped[str] = mapped_column(String(32), default="continue", nullable=False)
    language: Mapped[str] = mapped_column(String(40), default="English", nullable=False)
    last_message_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)
    last_message: Mapped[str] = mapped_column(Text, default="", nullable=False)


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    lead_id: Mapped[str] = mapped_column(String(64), ForeignKey("leads.id"), index=True, nullable=False)
    sender: Mapped[str] = mapped_column(String(24), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(24), default="sent", nullable=True)
    at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class BrandStory(Base):
    __tablename__ = "brand_stories"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class GeneratedContent(Base):
    __tablename__ = "generated_contents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    angle: Mapped[str] = mapped_column(String(32), nullable=False)
    headline: Mapped[str] = mapped_column(String(240), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(String(240), nullable=False)
    language: Mapped[str] = mapped_column(String(40), nullable=False)
    novelty_score: Mapped[float] = mapped_column(Float, nullable=False)
    similarity_pct: Mapped[float] = mapped_column(Float, nullable=False)
    claim_status: Mapped[str] = mapped_column(String(32), nullable=False)
    claims_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    ai_disclosure: Mapped[str] = mapped_column(Text, nullable=False)
    approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class PlannerPost(Base):
    __tablename__ = "planner_posts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    date: Mapped[str] = mapped_column(String(20), nullable=False)
    time: Mapped[str] = mapped_column(String(16), nullable=False)
    platform: Mapped[str] = mapped_column(String(32), nullable=False)
    pillar: Mapped[str] = mapped_column(String(32), nullable=False)
    angle: Mapped[str] = mapped_column(String(240), nullable=False)
    language: Mapped[str] = mapped_column(String(40), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False)
    caption_preview: Mapped[str] = mapped_column(Text, nullable=False)
    verified_event: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(64), ForeignKey("businesses.id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    objective: Mapped[str] = mapped_column(String(40), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False)
    audience_size: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    eligible: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    blocked: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    missing_consent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    budget: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    spend: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    start_date: Mapped[str] = mapped_column(String(40), nullable=False)
    end_date: Mapped[str] = mapped_column(String(40), nullable=False)
    channels: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    language: Mapped[str] = mapped_column(String(40), default="Tamil", nullable=False)
    holdout_pct: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    treatment_conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    holdout_conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attributed_conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    offline_conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    lift_estimate_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    lift_ci: Mapped[Optional[List[float]]] = mapped_column(JSON, nullable=True)
    measurement_status: Mapped[str] = mapped_column(String(24), default="insufficient", nullable=False)
    variants_json: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class Sale(Base):
    __tablename__ = "sales"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    lead_id: Mapped[str] = mapped_column(String(64), ForeignKey("leads.id"), index=True, nullable=False)
    campaign_id: Mapped[Optional[str]] = mapped_column(String(64), ForeignKey("campaigns.id"), nullable=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    attribution_method: Mapped[str] = mapped_column(String(40), nullable=False)
    at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)


class AccountGroup(Base):
    __tablename__ = "account_groups"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    group_type: Mapped[str] = mapped_column(String(40), nullable=False)
    members_json: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)


class AccountEdge(Base):
    __tablename__ = "account_edges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    from_entity: Mapped[str] = mapped_column(String(64), nullable=False)
    to_entity: Mapped[str] = mapped_column(String(64), nullable=False)
    relationship: Mapped[str] = mapped_column(String(160), nullable=False)
    evidence_confidence: Mapped[str] = mapped_column(String(24), default="medium", nullable=False)
    consented: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    entity: Mapped[str] = mapped_column(String(160), nullable=False)
    decision: Mapped[str] = mapped_column(String(40), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    at: Mapped[str] = mapped_column(String(40), default=utc_iso, nullable=False)
