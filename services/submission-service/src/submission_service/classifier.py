import httpx
from fastapi import HTTPException, status

from submission_service.config import settings
from submission_service.schemas import SubmissionCreateForm


def classify_submission(payload: SubmissionCreateForm) -> tuple[str, str]:
    try:
        response = httpx.post(
            f"{settings.classifier_service_url}/classify",
            json=payload.model_dump(),
            timeout=5.0,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Classifier service unavailable",
        ) from exc

    if response.status_code != status.HTTP_200_OK:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Classifier service returned an error",
        )

    data = response.json()
    return (str(data["result"]), str(data["reason"]))
