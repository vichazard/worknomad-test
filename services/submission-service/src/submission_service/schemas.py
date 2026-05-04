from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SubmissionCreateForm(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    age: int = Field(ge=0, le=120)
    place_of_living: str = Field(min_length=1, max_length=255)
    gender: str = Field(min_length=1, max_length=64)
    country_of_origin: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=2000)


class SubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    submitter_email: str
    name: str
    age: int
    place_of_living: str
    gender: str
    country_of_origin: str
    description: str | None
    photo_object_key: str
    photo_url: str
    classification_result: str
    classification_reason: str
    created_at: datetime
