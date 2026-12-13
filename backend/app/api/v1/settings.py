"""Workspace Settings endpoints (never exposes secret keys)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.responses import ok_response
from app.core.security import get_current_actor
from app.db.base import get_db
from app.models.entities import Business, utc_iso
from app.schemas.contracts import SettingsUpdateRequest
from app.services.serializers import serialize_business

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("")
def get_workspace_settings(db: Session = Depends(get_db), _actor=Depends(get_current_actor)):
    biz = db.query(Business).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
    cfg = get_settings()
    return ok_response(
        {
            "business": serialize_business(biz),
            "settings": biz.settings_json,
            "integrations": {
                "llmProvider": cfg.llm_provider,
                "llmConfigured": bool(cfg.llm_api_key),
                "whatsappProvider": cfg.whatsapp_provider,
                "whatsappConfigured": bool(cfg.whatsapp_api_token),
                "neo4jConfigured": bool(cfg.neo4j_uri),
                "authRequired": cfg.auth_required,
            },
        }
    )


@router.patch("")
def update_workspace_settings(
    body: SettingsUpdateRequest,
    db: Session = Depends(get_db),
    _actor=Depends(get_current_actor),
):
    biz = db.query(Business).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
    if body.business:
        b_map = {"ownerName": "owner_name", "primaryLanguage": "primary_language"}
        for k, v in body.business.items():
            attr = b_map.get(k, k)
            if hasattr(biz, attr):
                setattr(biz, attr, v)
    if body.settings:
        biz.settings_json = {**(biz.settings_json or {}), **body.settings}
    biz.updated_at = utc_iso()
    db.commit()
    db.refresh(biz)
    return ok_response(
        {"business": serialize_business(biz), "settings": biz.settings_json},
        message="Settings saved",
    )
