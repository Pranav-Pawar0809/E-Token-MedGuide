"""Unit tests for backend configuration (B1.2)."""

import pytest
from pydantic import ValidationError

from app.core.config import ENV_FILE_PATH, Settings, get_settings

ENV_KEYS = [
    "APP_NAME",
    "APP_VERSION",
    "APP_ENV",
    "DEBUG",
    "API_V1_PREFIX",
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "CORS_ORIGINS",
    "AI_SERVICE_URL",
]


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove all managed env vars so defaults can be tested reliably."""
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_env_file_path_points_to_backend_dotenv() -> None:
    assert ENV_FILE_PATH.name == ".env"
    assert ENV_FILE_PATH.parent.name == "backend"
    assert ENV_FILE_PATH.exists()


def test_default_values(clean_env: None) -> None:
    cfg = Settings(_env_file=None)
    assert cfg.APP_NAME == "E-TOKEN MedGuide Backend"
    assert cfg.APP_VERSION == "0.1.0"
    assert cfg.APP_ENV == "development"
    assert cfg.DEBUG is True
    assert cfg.API_V1_PREFIX == "/api/v1"
    assert cfg.DB_HOST == "localhost"
    assert cfg.DB_PORT == 3306
    assert cfg.DB_NAME == "etoken_medguide"
    assert cfg.DB_USER == "root"
    assert cfg.DB_PASSWORD.get_secret_value() == ""
    assert cfg.CORS_ORIGINS == ["http://localhost:5173", "http://127.0.0.1:5173"]
    assert cfg.AI_SERVICE_URL == "http://localhost:8001"


def test_loads_from_dotenv_file(clean_env: None) -> None:
    cfg = Settings()
    assert cfg.APP_NAME == "E-TOKEN MedGuide Backend"
    assert cfg.API_V1_PREFIX == "/api/v1"
    assert cfg.DB_PORT == 3306


def test_environment_overrides(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Custom Test App")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("API_V1_PREFIX", "/api/v2/")
    monkeypatch.setenv("DB_PORT", "3307")
    monkeypatch.setenv("DB_PASSWORD", "synthetic-only-password")
    monkeypatch.setenv("AI_SERVICE_URL", "http://127.0.0.1:9001/")

    cfg = Settings(_env_file=None)
    assert cfg.APP_NAME == "Custom Test App"
    assert cfg.APP_ENV == "testing"
    assert cfg.DEBUG is False
    assert cfg.API_V1_PREFIX == "/api/v2"
    assert cfg.DB_PORT == 3307
    assert cfg.AI_SERVICE_URL == "http://127.0.0.1:9001"
    # SecretStr must never reveal the password in repr() or str()
    assert "synthetic-only-password" not in repr(cfg)
    assert "synthetic-only-password" not in str(cfg.DB_PASSWORD)
    assert cfg.safe_summary()["DB_PASSWORD"] == "***"


def test_cors_origins_comma_separated(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:5173, https://example.com ")
    cfg = Settings(_env_file=None)
    assert cfg.CORS_ORIGINS == ["http://localhost:5173", "https://example.com"]


def test_cors_origins_json_list(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "CORS_ORIGINS", '["http://localhost:3000", "http://127.0.0.1:5173"]'
    )
    cfg = Settings(_env_file=None)
    assert cfg.CORS_ORIGINS == ["http://localhost:3000", "http://127.0.0.1:5173"]


def test_cors_origins_empty_string(clean_env: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "   ")
    cfg = Settings(_env_file=None)
    assert cfg.CORS_ORIGINS == []


@pytest.mark.parametrize(
    ("env_var", "bad_value"),
    [
        ("APP_ENV", "invalid_env"),
        ("DB_PORT", "not_a_number"),
        ("DB_PORT", "70000"),
        ("API_V1_PREFIX", "api/v1"),
        ("AI_SERVICE_URL", "ftp://localhost:8001"),
        ("CORS_ORIGINS", "not-a-url"),
        ("CORS_ORIGINS", '["bad_json"'),
    ],
)
def test_invalid_values_raise_validation_error(
    clean_env: None,
    monkeypatch: pytest.MonkeyPatch,
    env_var: str,
    bad_value: str,
) -> None:
    monkeypatch.setenv(env_var, bad_value)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_get_settings_is_cached() -> None:
    get_settings.cache_clear()
    first = get_settings()
    second = get_settings()
    assert first is second
