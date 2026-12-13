"""Marketing Campaign CRUD & Holdout Experimentation endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import AuditLog, Campaign, Lead, utc_iso
from app.schemas.contracts import CampaignCreateRequest, CampaignUpdateRequest
from app.services.serializers import serialize_campaign

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get("")
def list_campaigns(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
    return ok_response([serialize_campaign(r) for r in rows])


@router.post("", status_code=201)
def create_campaign(
    body: CampaignCreateRequest,
    db: Session = Depends(get_db),
    actor=Depends(get_current_actor),
):
    # Recompute authoritative consent eligibility counts from backend DB
    all_leads = db.query(Lead).all()
    eligible_cnt = sum(1 for l in all_leads if l.consent_status == "granted")
    missing_cnt = sum(1 for l in all_leads if l.consent_status == "missing")
    blocked_cnt = max(0, len(all_leads) - eligible_cnt - missing_cnt)

    camp = Campaign(
        id=f"cmp-{uuid.uuid4().hex[:8]}",
        business_id="biz-1",
        name=body.name.strip(),
        objective=body.objective,
        status=body.status,
        audience_size=len(all_leads) if body.audienceSize == 0 else body.audienceSize,
        eligible=min(body.eligible, eligible_cnt) if all_leads else body.eligible,
        blocked=blocked_cnt if body.blocked == 0 else body.blocked,
        missing_consent=missing_cnt if body.missingConsent == 0 else body.missingConsent,
        budget=body.budget,
        spend=body.spend,
        start_date=body.startDate,
        end_date=body.endDate,
        channels=body.channels,
        language=body.language,
        holdout_pct=body.holdoutPct,
        treatment_conversions=0,
        holdout_conversions=0,
        attributed_conversions=0,
        offline_conversions=0,
        lift_estimate_pct=None,
        lift_ci=None,
        measurement_status="insufficient",
        variants_json=body.variants,
        created_at=utc_iso(),
    )
    db.add(camp)
    db.add(
        AuditLog(
            id=f"al-{uuid.uuid4().hex[:8]}",
            actor=actor.get("sub", "owner"),
            action="Campaign created with holdout",
            entity=camp.name,
            decision="Allowed",
            reason=f"{camp.eligible} consented contacts eligible ({camp.holdout_pct}% holdout).",
            at=utc_iso(),
        )
    )
    db.commit()
    db.refresh(camp)
    return ok_response(serialize_campaign(camp), message="Campaign created")


@router.get("/{campaign_id}")
def get_campaign(campaign_id: str, db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    camp = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return ok_response(serialize_campaign(camp))


@router.patch("/{campaign_id}")
def update_campaign(
    campaign_id: str,
    body: CampaignUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    camp = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Campaign not found")
    patch = body.model_dump(exclude_unset=True)
    for k, v in patch.items():
        setattr(camp, k, v)
    db.commit()
    db.refresh(camp)
    return ok_response(serialize_campaign(camp), message="Campaign updated")
