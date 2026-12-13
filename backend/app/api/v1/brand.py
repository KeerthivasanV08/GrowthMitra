"""Brand Profile & Brand Stories endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import BrandStory, Business, utc_iso
from app.schemas.contracts import BrandStoryCreateRequest, BrandUpdateRequest
from app.services.serializers import serialize_business, serialize_story

router = APIRouter(prefix="/brand", tags=["Brand Profile"])


@router.get("")
def get_brand(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    biz = db.query(Business).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
    stories = db.query(BrandStory).order_by(BrandStory.created_at.desc()).all()
    return ok_response(
        {
            "business": serialize_business(biz),
            "stories": [serialize_story(s) for s in stories],
            "extra": biz.extra_profile,
        }
    )


@router.patch("")
def update_brand(
    body: BrandUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    biz = db.query(Business).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
    if body.business:
        b_map = {"primaryLanguage": "primary_language", "secondaryLanguages": "secondary_languages", "ownerName": "owner_name"}
        for k, v in body.business.items():
            attr = b_map.get(k, k)
            if hasattr(biz, attr):
                setattr(biz, attr, v)
    if body.extra:
        biz.extra_profile = {**(biz.extra_profile or {}), **body.extra}
    biz.updated_at = utc_iso()
    db.commit()
    db.refresh(biz)
    return ok_response({"business": serialize_business(biz), "extra": biz.extra_profile}, message="Brand profile saved")


@router.post("/stories", status_code=201)
def add_brand_story(
    body: BrandStoryCreateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    biz = db.query(Business).first()
    story = BrandStory(
        id=f"bs-{uuid.uuid4().hex[:8]}",
        business_id=biz.id if biz else "biz-1",
        title=body.title.strip(),
        summary=body.summary.strip(),
        created_at=utc_iso(),
    )
    db.add(story)
    db.commit()
    db.refresh(story)
    return ok_response(serialize_story(story), message="Brand story added")
