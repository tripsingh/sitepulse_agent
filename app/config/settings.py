"""
Centralized application configuration.

All configuration is sourced exclusively from environment variables
(optionally loaded from a local .env file during development).
No secrets or environment-specific values are hard-coded.
"""

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # --- App metadata ---
    APP_NAME: str = "SitePulse AI Service"
    APP_VERSION: str = "1.0.0"
    ENV: str = Field(default="development")

    # --- LLM configuration ---
    OPENAI_API_KEY: str = Field(default="")
    MODEL_NAME: str = Field(default="gpt-4o-mini")
    LLM_TEMPERATURE: float = Field(default=0.2)

    # --- Tinybird configuration ---
    TINYBIRD_HOST: str = Field(default="https://api.tinybird.co")
    TINYBIRD_TOKEN: str = Field(default="")

    # --- Networking / resilience ---
    TIMEOUT: int = Field(default=15)  # seconds
    MAX_RETRIES: int = Field(default=3)
    RETRY_BACKOFF_SECONDS: float = Field(default=0.5)

    # --- Logging ---
    LOG_LEVEL: str = Field(default="INFO")

    # --- CORS ---
    ALLOWED_ORIGINS: List[str] = Field(default_factory=lambda: ["*"])


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton)."""
    return Settings()


settings = get_settings()
