from pydantic import BaseModel, Field


class ClassifyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    age: int = Field(ge=0, le=120)
    place_of_living: str = Field(min_length=1, max_length=255)
    gender: str = Field(min_length=1, max_length=64)
    country_of_origin: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=2000)


class ClassifyResponse(BaseModel):
    result: str
    reason: str
