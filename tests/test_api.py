from fastapi.testclient import TestClient

from app.main import app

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