"""GrowthMitra FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_v1_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.db.base import SessionLocal
from app.services.ml_service import get_loaded_models
from ml.common.utils import get_logger
from scripts.seed_db import init_schema, seed_if_empty

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    init_schema()
    if settings.auto_seed_demo:
        with SessionLocal() as db:
            seeded = seed_if_empty(db)
            if seeded:
                logger.info("Seeded initial GrowthMitra demo records into transactional database.")
    # Warm up ML artifacts once at startup (never retrain during requests)
    models = get_loaded_models()
    logger.info("GrowthMitra API ready (loaded %d ML artifact component(s)).", len(models))
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="WhatsApp-first, consent-first, measurable AI business growth platform for Indian MSMEs.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
