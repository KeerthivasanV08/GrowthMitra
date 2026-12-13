"""Central API v1 router aggregator."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import (
    analytics,
    auth,
    brand,
    campaigns,
    catalogue,
    compliance,
    content,
    copilot,
    followups,
    health,
    intelligence,
    leads,
    planner,
    settings,
)

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(leads.router)
api_v1_router.include_router(intelligence.router)
api_v1_router.include_router(followups.router)
api_v1_router.include_router(content.router)
api_v1_router.include_router(planner.router)
api_v1_router.include_router(campaigns.router)
api_v1_router.include_router(analytics.router)
api_v1_router.include_router(catalogue.router)
api_v1_router.include_router(brand.router)
api_v1_router.include_router(compliance.router)
api_v1_router.include_router(copilot.router)
api_v1_router.include_router(settings.router)
