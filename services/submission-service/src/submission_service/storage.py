import time
from dataclasses import dataclass
from io import BytesIO
from uuid import uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException, UploadFile, status

from submission_service.config import settings

# MinIO on Docker: use path-style so requests go to `minio:9000`, not `bucket.minio:9000`.
_S3_CLIENT_CONFIG = Config(
    signature_version="s3v4",
    s3={"addressing_style": "path"},
    connect_timeout=5,
    read_timeout=30,
    retries={"max_attempts": 3, "mode": "standard"},
)


def _fatal_storage_startup_error(exc: ClientError) -> bool:
    code = (exc.response.get("Error") or {}).get("Code")
    return code in {"403", "AccessDenied", "InvalidAccessKeyId", "SignatureDoesNotMatch"}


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
            config=_S3_CLIENT_CONFIG,
        )

    def ensure_bucket(self) -> None:
        last_error: Exception | None = None
        for attempt in range(1, settings.storage_connect_max_attempts + 1):
            try:
                self.client.head_bucket(Bucket=self.bucket)
                return
            except ClientError as exc:
                if _fatal_storage_startup_error(exc):
                    raise
                code = (exc.response.get("Error") or {}).get("Code")
                if code in {"404", "NoSuchBucket", "NotFound"}:
                    self.client.create_bucket(Bucket=self.bucket)
                    return
                last_error = exc
            except BotoCoreError as exc:
                last_error = exc

            if attempt < settings.storage_connect_max_attempts:
                time.sleep(settings.storage_connect_backoff_seconds)

        msg = (
            "Could not reach object storage at startup after "
            f"{settings.storage_connect_max_attempts} attempts"
        )
        if last_error is not None:
            raise RuntimeError(msg) from last_error
        raise RuntimeError(msg)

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
