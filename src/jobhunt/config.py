from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from `JOBHUNT_*` environment variables (or a local `.env`)."""

    model_config = SettingsConfigDict(env_prefix="JOBHUNT_", env_file=".env", extra="ignore")

    # Default matches compose.yaml's Postgres as seen from the host.
    database_url: str = "postgresql+psycopg://jobhunt:jobhunt@localhost:5433/jobhunt"


@lru_cache
def get_settings() -> Settings:
    return Settings()
