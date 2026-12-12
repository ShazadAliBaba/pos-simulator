"""App settings, read from the .env file at the repo root.

Every setting has a type. If .env holds a value that doesn't match
(e.g. text where a number is expected), the app refuses to start.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py -> app/ -> backend/ -> repo root
REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        # .env also holds settings for later phases (JWT_SECRET, TAX_RATE_BPS...).
        # Ignore keys this class doesn't declare yet instead of failing.
        extra="ignore",
    )

    app_name: str = "POS Simulator"
    app_env: Literal["development", "test", "production"] = "development"

    # Required, no default: the app refuses to start without it.
    # Format: postgresql+psycopg://user:password@host:port/dbname
    database_url: str


@lru_cache
def get_settings() -> Settings:
    """Build Settings once and reuse it, so .env is read a single time."""
    return Settings()
