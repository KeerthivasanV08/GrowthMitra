"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.core.responses import ok_response
from app.db.base import check_db_ready
from app.services.ml_service import ml_readiness_summary

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    settings = get_settings()
    return ok_response(
        {
            "status": "ok",
            "service": settings.app_name,
            "environment": settings.app_env,
        },
        message="Service is running",
    )


@router.get("/ready")
def ready():
    db_ok = check_db_ready()
    ml_status = ml_readiness_summary()
    if not db_ok:
        raise HTTPException(
            status_code=503,
            detail={"database": "unavailable", "ml": ml_status},
        )
    return ok_response(
        {
            "status": "ready",
            "database": "connected",
            "ml": ml_status,
        },
        message="All mandatory dependencies ready",
    )
