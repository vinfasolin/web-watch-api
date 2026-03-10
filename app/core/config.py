from functools import lru_cache
from typing import Annotated

import json
from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
    )

    app_name: str = "web-watch-api"
    app_env: str = "development"
    debug: bool = True
    app_version: str = "0.2.0"
    api_v1_prefix: str = "/api/v1"

    secret_key: str = "change-this-secret"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    password_reset_expire_minutes: int = 15

    database_url: str = "sqlite:///./web_watch.db"
    google_client_id: str | None = None
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:4200",
        "http://localhost:8000",
    ]
    render_external_url: str | None = None

    email_api_base_url: str | None = None
    email_api_key: str | None = None
    email_from_name: str = "Web Watch API"
    email_enabled: bool = False

    playwright_enabled: bool = False
    scraping_timeout_seconds: int = 20
    scheduler_enabled: bool = False
    scheduler_timezone: str = "UTC"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        if isinstance(value, str):
            value = value.strip()

            if not value:
                return []

            if value.startswith("["):
                try:
                    parsed = json.loads(value)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if str(item).strip()]
                except Exception:
                    pass

            return [item.strip().strip('"').strip("'") for item in value.split(",") if item.strip()]

        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()