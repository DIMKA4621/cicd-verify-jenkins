import pytest

from app import Settings

pytestmark = pytest.mark.unit

DATABASE_URL = "postgresql+asyncpg://u:p@localhost:5432/db"


def test_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    monkeypatch.delenv("APP_VERSION", raising=False)

    settings = Settings.from_env()

    assert settings.database_url == DATABASE_URL
    assert settings.cors_origins == ["http://localhost:5173", "http://127.0.0.1:5173"]
    assert settings.app_version == "dev"


def test_cors_origins_are_split_and_trimmed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("CORS_ORIGINS", " https://a.example , ,https://b.example ")

    assert Settings.from_env().cors_origins == ["https://a.example", "https://b.example"]


def test_app_version_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("APP_VERSION", "abc123")

    assert Settings.from_env().app_version == "abc123"


def test_missing_database_url_is_actionable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="DATABASE_URL is not set"):
        Settings.from_env()
