"""Environment-driven application configuration."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

BACKEND_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_ROOT / ".env", override=False)


class Settings(BaseSettings):
    app_name: str = "GrowthMitra API"
    app_env: str = Field(default="development", alias="GROWTHMITRA_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    api_v1_prefix: str = "/api/v1"
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Database (defaults to local SQLite file if PostgreSQL URL is not set for quick dev)
    database_url: str = Field(
        default=f"sqlite:///{(BACKEND_ROOT / 'growthmitra_local.db').as_posix()}",
        alias="DATABASE_URL",
    )
    auto_seed_demo: bool = Field(default=True, alias="AUTO_SEED_DEMO")

    # Security & JWT
    secret_key: str = Field(default="dev-only-change-in-production-growthmitra-key", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=480, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    auth_required: bool = Field(default=False, alias="AUTH_REQUIRED")

    # CORS origins (comma-separated)
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="CORS_ORIGINS",
    )

    # Compliance defaults (India IST)
    quiet_hours_start: int = Field(default=21, alias="QUIET_HOURS_START")
    quiet_hours_end: int = Field(default=8, alias="QUIET_HOURS_END")
    weekly_contact_cap: int = Field(default=3, alias="WEEKLY_CONTACT_CAP")

    # Optional external integrations
    llm_provider: str = Field(default="template_grounded", alias="LLM_PROVIDER")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    whatsapp_provider: str = Field(default="none", alias="WHATSAPP_PROVIDER")
    whatsapp_api_token: str = Field(default="", alias="WHATSAPP_API_TOKEN")
    neo4j_uri: str = Field(default="", alias="NEO4J_URI")

    model_config = {"extra": "ignore", "populate_by_name": True}

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
