from classifier_service.schemas import ClassifyRequest


def classify(payload: ClassifyRequest) -> tuple[str, str]:
    if payload.age < 18:
        return ("review_required", "Applicant is under 18")
    if payload.description and "urgent" in payload.description.lower():
        return ("priority", "Description contains urgent keyword")
    return ("standard", "Default rules-based classification")
