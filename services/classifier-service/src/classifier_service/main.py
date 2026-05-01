from fastapi import FastAPI

app = FastAPI(title="Classifier Service", version="0.1.0")


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "service": "classifier-service"}
