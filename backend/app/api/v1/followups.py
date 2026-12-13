"""Follow-up Assistant endpoints with consent verification & ML fatigue/NLP signals."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import AuditLog, FollowUp, Lead, utc_iso
from app.schemas.contracts import FollowUpActionUpdate
from app.services.ml_service import check_preflight_backend
from app.services.serializers import serialize_followup

router = APIRouter(prefix="/follow-ups", tags=["Follow-ups"])

SEQUENCE_TEMPLATES = [
    {"id": "seq-1", "name": "New enquiry first reply", "trigger": "New lead created", "steps": 2, "languages": ["Tamil", "English", "Tanglish"], "requiresApproval": True},
    {"id": "seq-2", "name": "Product & price sheet follow-up", "trigger": "Quotation or price asked", "steps": 3, "languages": ["Tamil", "English", "Hindi", "Hinglish"], "requiresApproval": True},
    {"id": "seq-3", "name": "Appointment / workshop visit reminder", "trigger": "Visit booked", "steps": 2, "languages": ["Tamil", "English"], "requiresApproval": True},
    {"id": "seq-4", "name": "Abandoned conversation check-in", "trigger": "No reply for 72h", "steps": 2, "languages": ["Tamil", "Tanglish", "English"], "requiresApproval": True},
    {"id": "seq-5", "name": "Customer reactivation (90d)", "trigger": "Past buyer inactive", "steps": 2, "languages": ["Tamil", "English"], "requiresApproval": True},
]


@router.get("")
def list_followups(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(FollowUp).order_by(FollowUp.last_message_at.desc()).all()
    return ok_response([serialize_followup(r) for r in rows])


@router.post("/{followup_id}/approve")
def approve_followup(
    followup_id: str,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    fu = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Follow-up not found")

    lead = db.query(Lead).filter(Lead.id == fu.lead_id).first()
    consent_status = lead.consent_status if lead else "missing"
    preflight = check_preflight_backend(
        consent_status=consent_status,
        channel="whatsapp",
        messages_last_7d=int(fu.fatigue_score // 25),
        hour_ist=14,
        suppressed=fu.status == "suppressed" or consent_status in {"withdrawn", "blocked"},
    )
    if preflight["decision"] == "Blocked":
        fu.status = "suppressed"
        fu.back_off_action = "stop_suppress"
        db.add(
            AuditLog(
                id=f"al-{uuid.uuid4().hex[:8]}",
                actor="System Consent Guard",
                action="Follow-up approval blocked",
                entity=lead.name if lead else fu.lead_id,
                decision="Blocked",
                reason=preflight["consent"]["reason"],
                at=utc_iso(),
            )
        )
        db.commit()
        raise HTTPException(status_code=403, detail=preflight["consent"]["reason"])

    fu.status = "scheduled"
    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action="Follow-up approved",
            entity=lead.name if lead else fu.lead_id,
            decision="Allowed",
            reason="Owner approved follow-up after backend consent pre-flight.",
            at=utc_iso(),
        )
    )
    db.commit()
    db.refresh(fu)
    return ok_response(serialize_followup(fu), message="Follow-up approved and scheduled (sandbox)")


@router.patch("/{followup_id}/action")
def update_followup_action(
    followup_id: str,
    body: FollowUpActionUpdate,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    fu = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Follow-up not found")

    fu.back_off_action = body.action
    if body.action == "stop_suppress":
        fu.status = "suppressed"
    elif body.action in {"slow_down", "pause_ask"}:
        fu.status = "paused"

    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action=f"Follow-up governor updated ({body.action})",
            entity=fu.lead_id,
            decision="Allowed",
            reason=f"Back-off action changed to {body.action}.",
            at=utc_iso(),
        )
    )
    db.commit()
    db.refresh(fu)
    return ok_response(serialize_followup(fu), message="Follow-up governor updated")


@router.get("/sequences")
def list_sequences(_actor=Depends(get_current_actor)):
    return ok_response(SEQUENCE_TEMPLATES)
