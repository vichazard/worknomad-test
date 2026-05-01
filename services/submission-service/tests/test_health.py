from fastapi.testclient import TestClient
from submission_service.main import app


def test_healthcheck() -> None:
    client = TestClient(app)
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["service"] == "submission-service"
