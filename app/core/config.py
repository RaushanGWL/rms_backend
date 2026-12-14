from functools import lru_cache

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Restaurant Management SaaS API"
    app_version: str = "0.1.0"
    app_debug: bool = True
    database_url: str = (
        "postgresql+psycopg://rms_user:local_dev_only_change_me@"
        "localhost:5432/rms_db"
    )
    jwt_secret_key: SecretStr = SecretStr(
        "replace-this-development-secret-before-deployment"
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_deployment_settings(self) -> "Settings":
        if not self.app_debug:
            if self.database_url.startswith("postgresql+psycopg://rms_user:"):
                raise ValueError("Set DATABASE_URL to your Supabase PostgreSQL connection string")
            if self.jwt_secret_key.get_secret_value().startswith("replace-this-"):
                raise ValueError("Set JWT_SECRET_KEY to a unique secret outside debug mode")
        if any(origin.strip() == "*" for origin in self.cors_origins):
            raise ValueError("CORS_ORIGINS must not contain a wildcard origin")
        if self.access_token_expire_minutes <= 0:
            raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be positive")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()