"""ORM-to-JSON serializers matching frontend TypeScript interfaces."""

from __future__ import annotations

from typing import Any, Dict

from app.models.entities import (
    AuditLog,
    BrandStory,
    Business,
    Campaign,
    ConsentRecord,
    ConversationMessage,
    FollowUp,
    GeneratedContent,
    Interaction,
    Lead,
    PlannerPost,
    Product,
    Sale,
)


def serialize_lead(l: Lead) -> Dict[str, Any]:
    return {
        "id": l.id,
        "name": l.name,
        "phone": l.phone,
        "requirement": l.requirement,
        "source": l.source,
        "location": l.location,
        "language": l.language,
        "score": l.score,
        "fitScore": l.fit_score,
        "intentScore": l.intent_score,
        "confidence": l.confidence,
        "temperature": l.temperature,
        "status": l.status,
        "owner": l.owner,
        "consentStatus": l.consent_status,
        "budgetRange": l.budget_range,
        "lastInteractionAt": l.last_interaction_at,
        "createdAt": l.created_at,
        "groupId": l.group_id,
        "notes": l.notes,
    }


def serialize_interaction(i: Interaction) -> Dict[str, Any]:
    return {
        "id": i.id,
        "leadId": i.lead_id,
        "type": i.type,
        "summary": i.summary,
        "direction": i.direction,
        "at": i.at,
        "language": i.language,
        "actor": i.actor,
    }


def serialize_message(m: ConversationMessage) -> Dict[str, Any]:
    return {
        "id": m.id,
        "leadId": m.lead_id,
        "sender": m.sender,
        "body": m.body,
        "at": m.at,
        "language": m.language,
        "status": m.status,
    }


def serialize_consent(c: ConsentRecord) -> Dict[str, Any]:
    return {
        "id": c.id,
        "leadId": c.lead_id,
        "contactName": c.contact_name,
        "phone": c.phone,
        "purpose": c.purpose,
        "channel": c.channel,
        "status": c.status,
        "grantedAt": c.granted_at,
        "method": c.method,
        "policyVersion": c.policy_version,
        "withdrawnAt": c.withdrawn_at,
        "evidenceRef": c.evidence_ref,
    }


def serialize_followup(f: FollowUp) -> Dict[str, Any]:
    return {
        "id": f.id,
        "leadId": f.lead_id,
        "recommendedAction": f.recommended_action,
        "reason": f.reason,
        "status": f.status,
        "fatigueScore": f.fatigue_score,
        "backOffAction": f.back_off_action,
        "language": f.language,
        "lastMessageAt": f.last_message_at,
        "lastMessage": f.last_message,
    }


def serialize_product(p: Product) -> Dict[str, Any]:
    return {
        "id": p.id,
        "name": p.name,
        "category": p.category,
        "price": p.price,
        "stock": p.stock,
        "approvedClaims": p.approved_claims,
        "prohibitedClaims": p.prohibited_claims,
        "discountLimitPct": p.discount_limit_pct,
        "minMarginPct": p.min_margin_pct,
        "active": p.active,
    }


def serialize_content(c: GeneratedContent) -> Dict[str, Any]:
    return {
        "id": c.id,
        "angle": c.angle,
        "headline": c.headline,
        "caption": c.caption,
        "cta": c.cta,
        "language": c.language,
        "noveltyScore": c.novelty_score,
        "similarityPct": c.similarity_pct,
        "claimStatus": c.claim_status,
        "claims": c.claims_json,
        "aiDisclosure": c.ai_disclosure,
        "approved": c.approved,
    }


def serialize_post(p: PlannerPost) -> Dict[str, Any]:
    return {
        "id": p.id,
        "date": p.date,
        "time": p.time,
        "platform": p.platform,
        "pillar": p.pillar,
        "angle": p.angle,
        "language": p.language,
        "status": p.status,
        "captionPreview": p.caption_preview,
        "verifiedEvent": p.verified_event,
    }


def serialize_campaign(c: Campaign) -> Dict[str, Any]:
    return {
        "id": c.id,
        "name": c.name,
        "objective": c.objective,
        "status": c.status,
        "audienceSize": c.audience_size,
        "eligible": c.eligible,
        "blocked": c.blocked,
        "missingConsent": c.missing_consent,
        "budget": c.budget,
        "spend": c.spend,
        "startDate": c.start_date,
        "endDate": c.end_date,
        "channels": c.channels,
        "language": c.language,
        "holdoutPct": c.holdout_pct,
        "treatmentConversions": c.treatment_conversions,
        "holdoutConversions": c.holdout_conversions,
        "attributedConversions": c.attributed_conversions,
        "offlineConversions": c.offline_conversions,
        "liftEstimatePct": c.lift_estimate_pct,
        "liftCI": c.lift_ci,
        "measurementStatus": c.measurement_status,
        "variants": c.variants_json,
    }


def serialize_sale(s: Sale) -> Dict[str, Any]:
    return {
        "id": s.id,
        "leadId": s.lead_id,
        "campaignId": s.campaign_id,
        "amount": s.amount,
        "attributionMethod": s.attribution_method,
        "at": s.at,
    }


def serialize_business(b: Business) -> Dict[str, Any]:
    return {
        "id": b.id,
        "name": b.name,
        "type": b.type,
        "location": b.location,
        "primaryLanguage": b.primary_language,
        "secondaryLanguages": b.secondary_languages,
        "ownerName": b.owner_name,
    }


def serialize_story(s: BrandStory) -> Dict[str, Any]:
    return {
        "id": s.id,
        "title": s.title,
        "summary": s.summary,
    }


def serialize_audit(a: AuditLog) -> Dict[str, Any]:
    return {
        "id": a.id,
        "actor": a.actor,
        "action": a.action,
        "entity": a.entity,
        "decision": a.decision,
        "reason": a.reason,
        "at": a.at,
    }
