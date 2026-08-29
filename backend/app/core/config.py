"""
BIIP — Application Settings
Loaded from .env via pydantic-settings.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── App ──────────────────────────────────────────────────────
    APP_NAME: str = "BIIP Border Identity Intelligence Platform"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "CHANGE_ME_USE_A_LONG_RANDOM_STRING_IN_PRODUCTION"

    # ── Server ───────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            return [o.strip() for o in v.split(",")]
        return v

    # ── Database ─────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./biip.db"

    # ── JWT ──────────────────────────────────────────────────────
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    REFRESH_TOKEN_EXPIRE_DAYS: int = 1

    # ── AI / CV ──────────────────────────────────────────────────
    USE_MOCK_AI: bool = True
    OCR_BACKEND: str = "mock"       # paddleocr | tesseract | mock
    FACE_BACKEND: str = "mock"      # insightface | mock
    MODEL_CACHE_DIR: str = "./model_cache"

    # ── Freshness ────────────────────────────────────────────────
    FRESHNESS_STALE_SECONDS: int = 86400
    FRESHNESS_CRITICAL_SECONDS: int = 604800

    # ── Watchlist ────────────────────────────────────────────────
    LOCAL_WATCHLIST_PATH: str = "./configuration/watchlist_snapshot.json"

    # ── Sync ─────────────────────────────────────────────────────
    SYNC_ENDPOINT: str = "https://central.biip.gov.in/api/v1/sync"
    SYNC_BATCH_SIZE: int = 50
    SYNC_RETRY_DELAY_SECONDS: int = 30

    # ── Logging ──────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    AUDIT_LOG_PATH: str = "./logs/audit.jsonl"

    # ── Security ─────────────────────────────────────────────────
    MAX_UPLOAD_SIZE_MB: int = 20
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]

    @field_validator("ALLOWED_IMAGE_TYPES", mode="before")
    @classmethod
    def parse_image_types(cls, v):
        if isinstance(v, str):
            return [t.strip() for t in v.split(",")]
        return v


settings = Settings()
