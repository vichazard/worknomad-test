from fastapi import FastAPI

from classifier_service.rules import classify
from classifier_service.schemas import ClassifyRequest, ClassifyResponse

app = FastAPI(title="Classifier Service", version="0.1.0")


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "service": "classifier-service"}


@app.post("/classify", response_model=ClassifyResponse)
def classify_submission(payload: ClassifyRequest) -> ClassifyResponse:
    result, reason = classify(payload)
    return ClassifyResponse(result=result, reason=reason)
