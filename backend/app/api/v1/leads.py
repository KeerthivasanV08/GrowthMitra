"""Lead CRUD, timeline interactions, and consent-checked conversation messaging."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import (
    AuditLog,
    ConsentRecord,
    ConversationMessage,
    Interaction,
    Lead,
    utc_iso,
)
from app.schemas.contracts import (
    LeadCreateRequest,
    LeadUpdateRequest,
    MessageCreateRequest,
    NoteCreateRequest,
)
from app.services.ml_service import analyze_message_nlp, check_preflight_backend, score_lead_features
from app.services.serializers import serialize_interaction, serialize_lead, serialize_message

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get("")
def list_leads(
    status: Optional[str] = None,
    temperature: Optional[str] = None,
    consentStatus: Optional[str] = None,
    language: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    q = db.query(Lead)
    if status and status != "all":
        if status == "unanswered":
            q = q.filter(Lead.status == "new")
        else:
            q = q.filter(Lead.status == status)
    if temperature and temperature != "all":
        q = q.filter(Lead.temperature == temperature)
    if consentStatus and consentStatus != "all":
        q = q.filter(Lead.consent_status == consentStatus)
    if language and language != "all":
        q = q.filter(Lead.language == language)
    if search:
        term = f"%{search.strip()}%"
        q = q.filter((Lead.name.ilike(term)) | (Lead.requirement.ilike(term)) | (Lead.location.ilike(term)))

    total = q.count()
    rows = q.order_by(Lead.last_interaction_at.desc()).offset(offset).limit(limit).all()
    return ok_response(
        [serialize_lead(r) for r in rows],
        meta={"total": total, "limit": limit, "offset": offset},
    )


@router.post("", status_code=201)
def create_lead(
    body: LeadCreateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    now = utc_iso()
    lead_id = f"lead-{uuid.uuid4().hex[:8]}"
    # Score with trained ML engine on initial creation
    scored = score_lead_features(
        {
            "requirement": body.requirement,
            "budgetRange": body.budgetRange,
            "source": body.source,
            "location": body.location,
            "language": body.language,
            "status": "new",
        },
        interaction_count=0,
        inbound_count=0,
    )
    lead = Lead(
        id=lead_id,
        business_id="biz-1",
        customer_id=f"cust-{uuid.uuid4().hex[:8]}",
        name=body.name.strip(),
        phone=body.phone.strip(),
        requirement=body.requirement.strip(),
        source=body.source,
        location=body.location.strip(),
        language=body.language,
        score=scored.get("score", 50),
        fit_score=scored.get("fitScore", 50),
        intent_score=scored.get("intentScore", 50),
        confidence=scored.get("confidence", 25),
        temperature=scored.get("temperature", "unclear"),
        status="new",
        owner=body.owner,
        consent_status=body.consentStatus,
        budget_range=body.budgetRange,
        notes=body.notes,
        last_interaction_at=now,
        created_at=now,
    )
    db.add(lead)
    db.flush()

    db.add(
        ConsentRecord(
            id=f"con-{uuid.uuid4().hex[:8]}",
            lead_id=lead.id,
            contact_name=lead.name,
            phone=lead.phone,
            purpose=body.consentPurpose,
            channel=body.consentChannel,
            status=body.consentStatus,
            granted_at=now if body.consentStatus == "granted" else None,
            method="Lead capture form",
            policy_version="v1.2",
            evidence_ref=f"CAP-{lead.id[-6:].upper()}",
        )
    )
    db.add(
        Interaction(
            id=f"int-{uuid.uuid4().hex[:8]}",
            lead_id=lead.id,
            type="note",
            summary=f"Lead captured via {body.source} (consent: {body.consentStatus})",
            direction="internal",
            language=body.language,
            actor=actor.get("sub", "owner"),
            at=now,
        )
    )
    db.commit()
    db.refresh(lead)
    return ok_response(serialize_lead(lead), message="Lead created")


@router.get("/{lead_id}")
def get_lead(lead_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return ok_response(serialize_lead(lead))


@router.patch("/{lead_id}")
def update_lead(
    lead_id: str,
    body: LeadUpdateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    patch = body.model_dump(exclude_unset=True)
    field_map = {
        "consentStatus": "consent_status",
        "budgetRange": "budget_range",
    }
    for k, v in patch.items():
        setattr(lead, field_map.get(k, k), v)

    if "status" in patch:
        db.add(
            Interaction(
                id=f"int-{uuid.uuid4().hex[:8]}",
                lead_id=lead.id,
                type="status_change",
                summary=f"Status updated to {patch['status']}",
                direction="internal",
                actor=actor.get("sub", "owner"),
                at=utc_iso(),
            )
        )
    if "consentStatus" in patch:
        con = db.query(ConsentRecord).filter(ConsentRecord.lead_id == lead.id).first()
        if con:
            con.status = patch["consentStatus"]
            if patch["consentStatus"] == "withdrawn":
                con.withdrawn_at = utc_iso()
        db.add(
            AuditLog(
                id=f"al-{uuid.uuid4().hex[:8]}",
                actor=actor.get("sub", "owner"),
                action="Consent updated",
                entity=lead.name,
                decision="Allowed" if patch["consentStatus"] == "granted" else "Blocked",
                reason=f"Lead consent changed to {patch['consentStatus']}.",
                at=utc_iso(),
            )
        )

    db.commit()
    db.refresh(lead)
    return ok_response(serialize_lead(lead), message="Lead updated")


@router.post("/{lead_id}/notes")
def add_note(
    lead_id: str,
    body: NoteCreateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead.notes = body.note
    db.add(
        Interaction(
            id=f"int-{uuid.uuid4().hex[:8]}",
            lead_id=lead.id,
            type="note",
            summary=f"Owner note: {body.note[:160]}",
            direction="internal",
            actor=actor.get("sub", "owner"),
            at=utc_iso(),
        )
    )
    db.commit()
    return ok_response({"leadId": lead_id, "notes": lead.notes}, message="Note saved")


@router.get("/{lead_id}/interactions")
def list_interactions(lead_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(Interaction).filter(Interaction.lead_id == lead_id).order_by(Interaction.at.desc()).all()
    return ok_response([serialize_interaction(r) for r in rows])


@router.get("/{lead_id}/conversation")
def list_conversation(lead_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(ConversationMessage).filter(ConversationMessage.lead_id == lead_id).order_by(ConversationMessage.at.asc()).all()
    return ok_response([serialize_message(r) for r in rows])


@router.post("/{lead_id}/conversation", status_code=201)
def send_conversation_message(
    lead_id: str,
    body: MessageCreateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Deterministic backend consent pre-flight check (cannot be bypassed)
    hour_ist = (datetime.now(timezone.utc).hour + 5) % 24
    outbound_count = db.query(ConversationMessage).filter(
        ConversationMessage.lead_id == lead_id,
        ConversationMessage.sender != "customer",
    ).count()
    preflight = check_preflight_backend(
        consent_status=lead.consent_status,
        channel="whatsapp",
        messages_last_7d=outbound_count,
        hour_ist=hour_ist,
        suppressed=lead.consent_status in {"withdrawn", "blocked"},
    )
    if preflight["decision"] == "Blocked":
        db.add(
            AuditLog(
                id=f"al-{uuid.uuid4().hex[:8]}",
                actor="System Consent Guard",
                action="Outbound message blocked",
                entity=lead.name,
                decision="Blocked",
                reason=preflight["consent"]["reason"],
                at=utc_iso(),
            )
        )
        db.commit()
        raise HTTPException(status_code=403, detail=preflight["consent"]["reason"])

    nlp = analyze_message_nlp(body.body, lead.language)
    now = utc_iso()
    msg = ConversationMessage(
        id=f"m-{uuid.uuid4().hex[:8]}",
        lead_id=lead.id,
        sender=body.sender,
        body=body.body.strip(),
        language=lead.language,
        status="approved" if body.sender == "assistant" else "sent",
        at=now,
    )
    db.add(msg)
    lead.last_interaction_at = now
    db.add(
        Interaction(
            id=f"int-{uuid.uuid4().hex[:8]}",
            lead_id=lead.id,
            type="message_sent",
            summary=f"{body.sender.title()} reply recorded (intent: {nlp['intent']})",
            direction="outbound",
            language=lead.language,
            actor=actor.get("sub", "owner"),
            at=now,
        )
    )
    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action="Follow-up message recorded",
            entity=lead.name,
            decision="Allowed",
            reason="Passed backend consent & compliance pre-flight (no live WhatsApp webhook connected).",
            at=now,
        )
    )
    db.commit()
    return ok_response(serialize_message(msg), message="Message saved (sandbox simulation)")
