import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Settings:
    database_url: str
    cors_origins: list[str]
    app_version: str = "dev"

    @classmethod
    def from_env(cls) -> Self:
        database_url = os.environ.get("DATABASE_URL")
        if not database_url:
            raise RuntimeError(
                "DATABASE_URL is not set, e.g. postgresql+asyncpg://user:password@host:5432/dbname"
            )
        origins = os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        return cls(
            database_url=database_url,
            cors_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
            app_version=os.environ.get("APP_VERSION", "dev"),
        )
