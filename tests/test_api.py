from fastapi.testclient import TestClient

from app.main import app
from app.core.security import decode_access_token, create_access_token, hash_password, verify_password

client = TestClient(app)


def test_root_returns_application_metadata() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "name": "Restaurant Management SaaS API",
        "version": "0.1.0",
    }


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_password_hashing_and_access_token() -> None:
    password_hash = hash_password("correct horse battery staple")

    assert password_hash != "correct horse battery staple"
    assert verify_password("correct horse battery staple", password_hash)
    assert not verify_password("wrong password", password_hash)

    token = create_access_token("user-123", {"role": "owner"})
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user-123"
    assert payload["role"] == "owner"
