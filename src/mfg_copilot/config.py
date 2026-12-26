"""Application settings, loaded from environment variables or a .env file."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="COPILOT_")

    api_key: SecretStr = SecretStr("dev-key-change-me")
    storage: Literal["memory", "postgres"] = "memory"
    database_url: str = "postgresql://copilot:copilot_dev_pw@localhost:5432/copilot"


@lru_cache
def get_settings() -> Settings:
    return Settings()
