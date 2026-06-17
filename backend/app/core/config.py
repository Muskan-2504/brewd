"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Runtime app connection: a least-privilege role that RLS applies to.
    database_url: str = "postgresql+psycopg://brewd_app:brewd@localhost:5432/brewd"
    # Privileged connection used only to run migrations (DDL + role/grants).
    database_admin_url: str = "postgresql+psycopg://brewd:brewd@localhost:5432/brewd"
    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_minutes: int = 60
    environment: str = "development"

    # Comma-separated list of allowed frontend origins.
    cors_origins_raw: str = "http://localhost:5173"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins_raw.split(",") if o.strip()]


settings = Settings()
