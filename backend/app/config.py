from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Funeral AI API"
    api_prefix: str = "/api"

    database_url: str = "sqlite:///./funeral_ai.db"

    scheduler_interval_minutes: int = 30
    max_retries: int = 3
    order_search_timeout_seconds: int = 300

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    operator_email: str = "operator@example.com"

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: str = "no-reply@funeral-ai.local"
    smtp_use_tls: bool = True

    allowed_origins: str = "*"

    crm_excel_path: str = "backend/data/orders_demo.xlsx"
    crm_provider: str = "mock"
    notification_log_path: str = "backend/data/notifications.log"

    @field_validator("scheduler_interval_minutes")
    @classmethod
    def validate_scheduler_interval_minutes(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("scheduler_interval_minutes must be > 0")
        return value

    @field_validator("max_retries")
    @classmethod
    def validate_max_retries(cls, value: int) -> int:
        if value < 1:
            raise ValueError("max_retries must be >= 1")
        return value

    @field_validator("order_search_timeout_seconds")
    @classmethod
    def validate_timeout_seconds(cls, value: int) -> int:
        if value < 1:
            raise ValueError("order_search_timeout_seconds must be >= 1")
        return value

    @property
    def workspace_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    def resolve_path(self, value: str) -> Path:
        path = Path(value)
        if path.is_absolute():
            return path
        return self.workspace_root / path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
