"""Application configuration loaded and validated via Pydantic Settings.

This module provides a single, validated configuration source for the
E-TOKEN MedGuide backend. It reads values from environment variables and
the ``backend/.env`` file (resolved reliably relative to this file).
"""

from functools import lru_cache
import json
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# backend/app/core/config.py -> parents[2] is backend/
BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE_PATH = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Validated backend settings loaded from environment and `.env`."""

    # Application settings
    APP_NAME: str = "E-TOKEN MedGuide Backend"
    APP_VERSION: str = "0.1.0"
    APP_ENV: Literal["development", "testing", "staging", "production"] = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # MySQL database settings (used in B1.3 — no connection is created here)
    DB_HOST: str = "localhost"
    DB_PORT: int = Field(default=3306, ge=1, le=65535)
    DB_NAME: str = "etoken_medguide"
    DB_USER: str = "root"
    DB_PASSWORD: SecretStr = SecretStr("")

    # CORS origins: accepts comma-separated string or JSON list
    CORS_ORIGINS: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    # AI/ML service base URL (used in B1.5)
    AI_SERVICE_URL: str = "http://localhost:8001"

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("API_V1_PREFIX")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("/"):
            raise ValueError("API_V1_PREFIX must start with '/'")
        if len(cleaned) > 1 and cleaned.endswith("/"):
            cleaned = cleaned.rstrip("/")
        return cleaned

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        "CORS_ORIGINS JSON list is invalid"
                    ) from exc
                if not isinstance(parsed, list):
                    raise ValueError(
                        "CORS_ORIGINS JSON value must be a list of URLs"
                    )
                items = [str(item).strip() for item in parsed if str(item).strip()]
            else:
                items = [item.strip() for item in raw.split(",") if item.strip()]
        elif isinstance(value, list):
            items = [str(item).strip() for item in value if str(item).strip()]
        else:
            raise ValueError(
                "CORS_ORIGINS must be a comma-separated string or a JSON list"
            )

        for origin in items:
            if not origin.startswith(("http://", "https://")):
                raise ValueError(
                    f"Invalid CORS origin '{origin}': must start with http:// or https://"
                )
        return items

    @field_validator("AI_SERVICE_URL")
    @classmethod
    def validate_ai_service_url(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if not cleaned.startswith(("http://", "https://")):
            raise ValueError(
                "AI_SERVICE_URL must start with 'http://' or 'https://'"
            )
        return cleaned

    def safe_summary(self) -> dict[str, Any]:
        """Return non-sensitive settings safe for logs and diagnostics."""
        return {
            "APP_NAME": self.APP_NAME,
            "APP_VERSION": self.APP_VERSION,
            "APP_ENV": self.APP_ENV,
            "DEBUG": self.DEBUG,
            "API_V1_PREFIX": self.API_V1_PREFIX,
            "DB_HOST": self.DB_HOST,
            "DB_PORT": self.DB_PORT,
            "DB_NAME": self.DB_NAME,
            "DB_USER": self.DB_USER,
            "DB_PASSWORD": "***" if self.DB_PASSWORD.get_secret_value() else "(empty)",
            "CORS_ORIGINS": self.CORS_ORIGINS,
            "AI_SERVICE_URL": self.AI_SERVICE_URL,
        }


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (parsed once per process)."""
    return Settings()


settings = get_settings()
