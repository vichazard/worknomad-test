from dataclasses import dataclass
from io import BytesIO
from uuid import uuid4

import boto3
from fastapi import HTTPException, UploadFile, status

from submission_service.config import settings


@dataclass
class StoredObject:
    key: str
    url: str


class ObjectStorage:
    def __init__(self) -> None:
        self.bucket = settings.storage_bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.storage_endpoint_url,
            region_name=settings.storage_region,
            aws_access_key_id=settings.storage_access_key,
            aws_secret_access_key=settings.storage_secret_key,
            use_ssl=settings.storage_use_ssl,
        )

    def ensure_bucket(self) -> None:
        try:
            self.client.head_bucket(Bucket=self.bucket)
        except Exception:
            self.client.create_bucket(Bucket=self.bucket)

    def upload_photo(self, file: UploadFile) -> StoredObject:
        content = file.file.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Photo file is empty"
            )
        if len(content) > settings.max_photo_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Photo exceeds maximum allowed size",
            )

        extension = (file.filename or "upload.bin").split(".")[-1].lower()
        object_key = f"submissions/{uuid4()}.{extension}"
        self.client.upload_fileobj(
            Fileobj=BytesIO(content),
            Bucket=self.bucket,
            Key=object_key,
            ExtraArgs={"ContentType": file.content_type or "application/octet-stream"},
        )
        url = f"{self.client.meta.endpoint_url}/{self.bucket}/{object_key}"
        return StoredObject(key=object_key, url=url)
