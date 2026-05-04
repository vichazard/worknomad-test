from submission_service.schemas import SubmissionCreateForm


def classify_submission(payload: SubmissionCreateForm) -> tuple[str, str]:
    if payload.age < 18:
        return ("review_required", "Applicant is under 18")
    if payload.description and "urgent" in payload.description.lower():
        return ("priority", "Description contains urgent keyword")
    return ("standard", "Default rules-based classification")
