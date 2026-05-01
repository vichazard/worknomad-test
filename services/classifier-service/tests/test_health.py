from classifier_service.main import app
from fastapi.testclient import TestClient


def test_healthcheck() -> None:
    client = TestClient(app)
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["service"] == "classifier-service"
