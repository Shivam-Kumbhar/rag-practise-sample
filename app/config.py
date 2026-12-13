import logging
from functools import lru_cache

from pydantic import AliasChoices, Field, NonNegativeInt, PositiveInt, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: SecretStr = SecretStr("")
    openai_base_url: str = Field(
        default="http://127.0.0.1:1234/v1",
        validation_alias=AliasChoices("openai_base_url", "base_url"),
    )
    openai_model: str = Field(
        default="qwen/qwen3-1.7b",
        validation_alias=AliasChoices("openai_model", "primary_model"),
    )
    fallback_model: str = Field(default_factory=lambda data: data["openai_model"])

    # LangSmith
    langchain_tracing_v2: bool = True
    langchain_api_key: SecretStr = SecretStr("")
    langchain_project: str = "sample-working-rag"

    # Application
    app_env: str = "development"
    log_level: str = "INFO"
    rate_limit: str = "100/minute"
    cache_ttl_seconds: PositiveInt = 300
    max_retries: NonNegativeInt = 3

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        level = value.strip().upper()
        if level not in logging.getLevelNamesMapping():
            raise ValueError("Unknown logging level")
        return level

    @property
    def base_url(self) -> str:
        return self.openai_base_url

    @property
    def primary_model(self) -> str:
        return self.openai_model

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache()
def get_settings() -> Settings:
    """Load settings once per process."""
    return Settings()
