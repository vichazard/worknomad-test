from fastapi import HTTPException, status

from submission_service.config import settings


def validate_description(description: str | None) -> None:
    if not description:
        return

    lowered = description.lower()
    for keyword in settings.blocked_description_keywords:
        if keyword.lower() in lowered:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Description contains blocked content",
            )
