from classifier_service.main import app
from fastapi.testclient import TestClient


def test_classify_default() -> None:
    client = TestClient(app)
    response = client.post(
        "/classify",
        json={
            "name": "Alex",
            "age": 25,
            "place_of_living": "Berlin",
            "gender": "male",
            "country_of_origin": "DE",
            "description": "normal request",
        },
    )
    assert response.status_code == 200
    assert response.json()["result"] == "standard"


def test_classify_underage() -> None:
    client = TestClient(app)
    response = client.post(
        "/classify",
        json={
            "name": "Sam",
            "age": 16,
            "place_of_living": "Berlin",
            "gender": "male",
            "country_of_origin": "DE",
            "description": None,
        },
    )
    assert response.status_code == 200
    assert response.json()["result"] == "review_required"
