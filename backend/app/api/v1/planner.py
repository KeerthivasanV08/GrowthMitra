"""Social Media Content Planner endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import PlannerPost
from app.schemas.contracts import PlannerPostCreateRequest, PlannerPostUpdateRequest
from app.services.serializers import serialize_post

router = APIRouter(prefix="/planner", tags=["Social Planner"])


@router.get("/posts")
def list_posts(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    rows = db.query(PlannerPost).order_by(PlannerPost.date.asc()).all()
    return ok_response([serialize_post(r) for r in rows])


@router.post("/posts", status_code=201)
def create_post(
    body: PlannerPostCreateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    post = PlannerPost(
        id=f"post-{uuid.uuid4().hex[:8]}",
        business_id="biz-1",
        date=body.date,
        time=body.time,
        platform=body.platform,
        pillar=body.pillar,
        angle=body.angle,
        language=body.language,
        status=body.status,
        caption_preview=body.captionPreview,
        verified_event=body.verifiedEvent,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return ok_response(serialize_post(post), message="Post added to planner")


@router.patch("/posts/{post_id}")
def update_post(
    post_id: str,
    body: PlannerPostUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    post = db.query(PlannerPost).filter(PlannerPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Planner post not found")
    patch = body.model_dump(exclude_unset=True)
    if "captionPreview" in patch:
        post.caption_preview = patch.pop("captionPreview")
    for k, v in patch.items():
        setattr(post, k, v)
    db.commit()
    db.refresh(post)
    return ok_response(serialize_post(post), message="Planner post updated")
