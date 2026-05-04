from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SUBMISSION_",
        env_file=str(SERVICE_ROOT / ".env"),
        extra="ignore",
    )

    auth_service_url: str = "http://localhost:8001"
    classifier_service_url: str = "http://localhost:8003"
    storage_bucket: str = "worknomad-submissions"
    storage_endpoint_url: str | None = "http://localhost:9000"
    storage_region: str = "us-east-1"
    storage_access_key: str = "minioadmin"
    storage_secret_key: str = "minioadmin"
    storage_use_ssl: bool = False
    storage_connect_max_attempts: int = 30
    storage_connect_backoff_seconds: float = 0.2
    max_photo_size_bytes: int = 5 * 1024 * 1024
    submission_rate_limit_window_seconds: int = 60
    submission_rate_limit_max_requests: int = 20
    blocked_description_keywords: list[str] = Field(
        default_factory=lambda: ["hate", "violence", "terror", "abuse"]
    )


settings = Settings()
