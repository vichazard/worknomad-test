from pathlib import Path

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


settings = Settings()
