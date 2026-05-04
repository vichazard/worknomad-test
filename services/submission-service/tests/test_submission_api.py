import os
from pathlib import Path

from fastapi.testclient import TestClient

DB_FILE = Path("/tmp/submission_service_test.db")
if DB_FILE.exists():
    DB_FILE.unlink()

os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{DB_FILE}"

import submission_service.deps as deps_module  # noqa: E402
import submission_service.main as app_module  # noqa: E402
from submission_service.db import Base, engine  # noqa: E402
from submission_service.storage import StoredObject  # noqa: E402


class FakeStorage:
    def ensure_bucket(self) -> None:
        return None

    def upload_photo(self, _file) -> StoredObject:
        return StoredObject(
            key="submissions/fake-object.jpg",
            url="http://localhost:9000/worknomad-submissions/submissions/fake-object.jpg",
        )


def _fake_classify_submission(_payload) -> tuple[str, str]:
    return ("standard", "Default rules-based classification")


app_module.storage = FakeStorage()
app_module.classify_submission = _fake_classify_submission
Base.metadata.create_all(bind=engine)
client = TestClient(app_module.app)


def _token(role: str, email: str = "user@example.com") -> str:
    return f"{role}:{email}"


def _fake_fetch_userinfo(token: str) -> dict:
    role, email = token.split(":", maxsplit=1)
    return {"email": email, "role": role}


deps_module.fetch_userinfo = _fake_fetch_userinfo


def test_create_submission_and_admin_filter() -> None:
    user_token = _token(role="user")
    response = client.post(
        "/submissions",
        headers={"Authorization": f"Bearer {user_token}"},
        files={"photo": ("face.jpg", b"img-bytes", "image/jpeg")},
        data={
            "name": "Alex",
            "age": "25",
            "place_of_living": "Berlin",
            "gender": "male",
            "country_of_origin": "DE",
            "description": "normal request",
        },
    )
    assert response.status_code == 201
    assert response.json()["classification_result"] == "standard"

    admin_token = _token(role="admin", email="admin@example.com")
    admin_response = client.get(
        "/admin/submissions?gender=male&country=DE",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert admin_response.status_code == 200
    assert len(admin_response.json()) >= 1


def test_admin_endpoint_requires_admin_role() -> None:
    user_token = _token(role="user")
    response = client.get(
        "/admin/submissions",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert response.status_code == 403


def test_submission_rejects_blocked_description_keyword() -> None:
    user_token = _token(role="user")
    response = client.post(
        "/submissions",
        headers={"Authorization": f"Bearer {user_token}"},
        files={"photo": ("face.jpg", b"img-bytes", "image/jpeg")},
        data={
            "name": "Alex",
            "age": "25",
            "place_of_living": "Berlin",
            "gender": "male",
            "country_of_origin": "DE",
            "description": "contains violence keyword",
        },
    )
    assert response.status_code == 400


def test_admin_can_read_another_users_submission() -> None:
    owner_token = _token(role="user", email="owner@example.com")
    create_response = client.post(
        "/submissions",
        headers={"Authorization": f"Bearer {owner_token}"},
        files={"photo": ("face.jpg", b"img-bytes", "image/jpeg")},
        data={
            "name": "Pat",
            "age": "30",
            "place_of_living": "Munich",
            "gender": "female",
            "country_of_origin": "DE",
            "description": "normal",
        },
    )
    assert create_response.status_code == 201
    submission_id = create_response.json()["id"]

    admin_token = _token(role="admin", email="admin@example.com")
    read_response = client.get(
        f"/submissions/{submission_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert read_response.status_code == 200
