"""Application configuration loaded from environment variables."""
from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    xiaomi_api_key: str = Field(default="")
    xiaomi_api_base: str = Field(default="https://api.xiaomimimo.com/v1")

    github_token: str = Field(default="")
    github_webhook_secret: str = Field(default="")

    reviewer_model_reasoning: str = Field(default="mimo-v2-pro")
    reviewer_model_fast: str = Field(default="mimo-v2-flash")
    reviewer_model_multimodal: str = Field(default="mimo-v2-omni")

    log_level: str = Field(default="INFO")


settings = Settings()
