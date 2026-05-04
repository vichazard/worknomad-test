from typing import Annotated

from fastapi import Depends
from shared.auth import fetch_userinfo as shared_fetch_userinfo
from shared.auth import get_bearer_token, get_user_email, require_admin_role
from sqlalchemy.orm import Session

from submission_service.config import settings
from submission_service.db import get_db
from submission_service.rate_limit import submission_rate_limiter


def fetch_userinfo(token: str) -> dict:
    return shared_fetch_userinfo(token=token, auth_service_url=settings.auth_service_url)


def get_current_user(token: Annotated[str, Depends(get_bearer_token)]) -> dict:
    return fetch_userinfo(token)


def require_admin(current_user: Annotated[dict, Depends(get_current_user)]) -> dict:
    return require_admin_role(current_user)


def get_submitter_email(current_user: Annotated[dict, Depends(get_current_user)]) -> str:
    return get_user_email(current_user)


def enforce_submission_rate_limit(
    submitter_email: Annotated[str, Depends(get_submitter_email)],
) -> None:
    submission_rate_limiter(lambda: submitter_email)


DbSession = Annotated[Session, Depends(get_db)]
