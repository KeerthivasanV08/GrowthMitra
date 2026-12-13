"""Consent Ledger, Deterministic Pre-Flight Guard, and Audit Log endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import AuditLog, ConsentRecord, Lead, utc_iso
from app.schemas.contracts import ConsentUpdateRequest, PreflightRequest
from app.services.ml_service import check_preflight_backend
from app.services.serializers import serialize_audit, serialize_consent

router = APIRouter(prefix="/compliance", tags=["Consent & Compliance"])


@router.get("/consents")
def list_consents(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(ConsentRecord).all()
    return ok_response([serialize_consent(r) for r in rows])


@router.patch("/consents/{consent_id}")
def update_consent_status(
    consent_id: str,
    body: ConsentUpdateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    rec = db.query(ConsentRecord).filter(ConsentRecord.id == consent_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Consent record not found")

    now = utc_iso()
    rec.status = body.status
    if body.status == "granted":
        rec.granted_at = now
    if body.status == "withdrawn":
        rec.withdrawn_at = now

    if rec.lead_id:
        lead = db.query(Lead).filter(Lead.id == rec.lead_id).first()
        if lead:
            lead.consent_status = body.status

    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action="Consent status updated",
            entity=f"{rec.contact_name} ({rec.channel})",
            decision="Allowed" if body.status == "granted" else "Blocked",
            reason=f"Consent status set to {body.status}.",
            at=now,
        )
    )
    db.commit()
    db.refresh(rec)
    return ok_response(serialize_consent(rec), message="Consent status updated")


@router.post("/preflight")
def run_preflight(
    body: PreflightRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    res = check_preflight_backend(
        consent_status=body.consentStatus,
        channel=body.channel,
        messages_last_7d=body.messagesLast7Days,
        hour_ist=body.hourOfDay,
        suppressed=body.suppressed,
    )
    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action=f"Pre-flight check ({body.channel})",
            entity=body.contactName or "Selected contact",
            decision=res["decision"],
            reason=res["consent"]["reason"],
            at=utc_iso(),
        )
    )
    db.commit()
    return ok_response(res, message=f"Pre-flight decision: {res['decision']}")


@router.get("/audit-log")
def get_audit_log(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(AuditLog).order_by(AuditLog.at.desc()).limit(100).all()
    return ok_response([serialize_audit(r) for r in rows])
