import os
from pathlib import Path

from fastapi.testclient import TestClient

DB_FILE = Path("/tmp/auth_service_test.db")
if DB_FILE.exists():
    DB_FILE.unlink()
os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{DB_FILE}"
os.environ["AUTH_JWT_SECRET"] = "test-secret-at-least-32-characters"

from auth_service.db import Base, engine  # noqa: E402
from auth_service.main import app  # noqa: E402

Base.metadata.create_all(bind=engine)


def test_register_login_and_me() -> None:
    client = TestClient(app)

    register_response = client.post(
        "/auth/register",
        json={
            "email": "user@example.com",
            "password": "verysecure123",
            "role": "admin",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["role"] == "admin"

    login_response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": "verysecure123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "user@example.com"
    assert me_response.json()["role"] == "admin"


def test_register_duplicate_email_returns_conflict() -> None:
    client = TestClient(app)

    payload = {"email": "duplicate@example.com", "password": "verysecure123"}
    first_response = client.post("/auth/register", json=payload)
    assert first_response.status_code == 201

    second_response = client.post("/auth/register", json=payload)
    assert second_response.status_code == 409
