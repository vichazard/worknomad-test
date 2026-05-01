from fastapi import FastAPI

app = FastAPI(title="Submission Service", version="0.1.0")


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "service": "submission-service"}
