from __future__ import annotations

import os


class Settings:
    app_name: str = os.getenv("APP_NAME", "SkillConnect 4.0 API")
    app_env: str = os.getenv("APP_ENV", "development")
    secret_key: str = os.getenv("SECRET_KEY", "skillconnect-dev-secret")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./skillconnect_dev.db")
    frontend_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))


settings = Settings()
