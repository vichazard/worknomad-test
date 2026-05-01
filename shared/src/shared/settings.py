import os
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
ENV_FILE = os.getenv("SERVICE_ENV_FILE", str(ROOT_DIR / ".env"))


class SharedSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    database_url: str = Field(validation_alias=AliasChoices("DATABASE_URL", "APP_DATABASE_URL"))


settings = SharedSettings()  # type: ignore[call-arg]
