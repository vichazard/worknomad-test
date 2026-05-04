from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status

from submission_service.classifier import classify_submission
from submission_service.deps import (
    DbSession,
    enforce_submission_rate_limit,
    get_current_user,
    get_submitter_email,
    require_admin,
)
from submission_service.models import Submission
from submission_service.safety import validate_description
from submission_service.schemas import SubmissionCreateForm, SubmissionResponse
from submission_service.storage import ObjectStorage

storage: ObjectStorage | None = None


def get_storage() -> ObjectStorage:
    global storage
    if storage is None:
        storage = ObjectStorage()
    return storage


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    get_storage().ensure_bucket()
    yield


app = FastAPI(title="Submission Service", version="0.1.0", lifespan=lifespan)


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "service": "submission-service"}


@app.post("/submissions", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
def create_submission(
    db: DbSession,
    submitter_email: Annotated[str, Depends(get_submitter_email)],
    _: Annotated[None, Depends(enforce_submission_rate_limit)],
    name: Annotated[str, Form(...)],
    age: Annotated[int, Form(...)],
    place_of_living: Annotated[str, Form(...)],
    gender: Annotated[str, Form(...)],
    country_of_origin: Annotated[str, Form(...)],
    photo: Annotated[UploadFile, File(...)],
    description: Annotated[str | None, Form()] = None,
) -> SubmissionResponse:
    if photo.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported image type"
        )

    form = SubmissionCreateForm(
        name=name,
        age=age,
        place_of_living=place_of_living,
        gender=gender,
        country_of_origin=country_of_origin,
        description=description,
    )
    validate_description(form.description)
    classification_result, classification_reason = classify_submission(form)
    stored_photo = get_storage().upload_photo(photo)

    submission = Submission(
        submitter_email=submitter_email,
        name=form.name,
        age=form.age,
        place_of_living=form.place_of_living,
        gender=form.gender,
        country_of_origin=form.country_of_origin,
        description=form.description,
        photo_object_key=stored_photo.key,
        photo_url=stored_photo.url,
        classification_result=classification_result,
        classification_reason=classification_reason,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return SubmissionResponse.model_validate(submission)


@app.get("/submissions/{submission_id}", response_model=SubmissionResponse)
def get_submission(
    submission_id: UUID,
    db: DbSession,
    current_user: Annotated[dict, Depends(get_current_user)],
) -> SubmissionResponse:
    submission = db.get(Submission, submission_id)
    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")
    is_admin = current_user.get("role") == "admin"
    if submission.submitter_email != current_user.get("email") and not is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return SubmissionResponse.model_validate(submission)


@app.get("/admin/submissions", response_model=list[SubmissionResponse])
def admin_list_submissions(
    db: DbSession,
    _: Annotated[dict, Depends(require_admin)],
    age_min: int | None = Query(default=None, ge=0, le=120),
    age_max: int | None = Query(default=None, ge=0, le=120),
    gender: str | None = None,
    location: str | None = None,
    country: str | None = None,
    q: str | None = None,
) -> list[SubmissionResponse]:
    query = db.query(Submission)
    if age_min is not None:
        query = query.filter(Submission.age >= age_min)
    if age_max is not None:
        query = query.filter(Submission.age <= age_max)
    if gender:
        query = query.filter(Submission.gender.ilike(gender))
    if location:
        query = query.filter(Submission.place_of_living.ilike(f"%{location}%"))
    if country:
        query = query.filter(Submission.country_of_origin.ilike(f"%{country}%"))
    if q:
        query = query.filter(
            (Submission.name.ilike(f"%{q}%")) | (Submission.description.ilike(f"%{q}%"))
        )
    items = query.order_by(Submission.created_at.desc()).all()
    return [SubmissionResponse.model_validate(item) for item in items]
