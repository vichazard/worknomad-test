from pydantic import BaseModel


class ServiceInfo(BaseModel):
    name: str
    version: str = "0.1.0"
