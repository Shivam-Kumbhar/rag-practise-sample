import pytest
from pydantic import ValidationError

from app.config import get_settings


def test_settings_load_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "lm-studio")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:1234/v1")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CACHE_TTL_SECONDS", "300")
    get_settings.cache_clear()

    settings = get_settings()

    assert settings.openai_base_url == "http://localhost:1234/v1"
    assert settings.openai_model == "test-model"
    assert settings.openai_api_key.get_secret_value() == "lm-studio"


def test_invalid_cache_ttl_is_rejected(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("CACHE_TTL_SECONDS", "0")
    get_settings.cache_clear()

    with pytest.raises(ValidationError):
        get_settings()


def test_legacy_settings_and_secret_display(monkeypatch):
    from app.config import Settings

    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.setenv("BASE_URL", "http://localhost:2222/v1")
    monkeypatch.setenv("PRIMARY_MODEL", "local-model")
    settings = Settings(_env_file=None, openai_api_key="sample-secret", langchain_api_key="other-secret")
    assert settings.base_url == settings.openai_base_url == "http://localhost:2222/v1"
    assert settings.primary_model == settings.openai_model == "local-model"
    assert "sample-secret" not in repr(settings)
    assert "other-secret" not in repr(settings)
