"""Health endpoints, documentation, and browser CORS behavior."""

from fastapi.testclient import TestClient

import app.main as main
from app.core.config import settings

client = TestClient(main.app)
prefix = settings.API_V1_PREFIX.rstrip("/")


def test_health_does_not_require_database(monkeypatch):
    def fail():
        raise AssertionError("liveness must not query the database")
    monkeypatch.setattr(main, "check_database_connection", fail)
    response = client.get(f"{prefix}/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_database_ready(monkeypatch):
    monkeypatch.setattr(main, "check_database_connection", lambda: True)
    response = client.get(f"{prefix}/health/database")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_database_unavailable(monkeypatch):
    monkeypatch.setattr(main, "check_database_connection", lambda: False)
    response = client.get(f"{prefix}/health/database")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_openapi_and_swagger():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == settings.APP_NAME
    assert schema["info"]["version"] == settings.APP_VERSION
    assert f"{prefix}/health" in schema["paths"]
    assert f"{prefix}/health/database" in schema["paths"]
    assert client.get("/docs").status_code == 200
    assert "swagger-ui" in client.get("/docs").text.lower()


def test_cors_allowed_and_disallowed():
    origin = "http://localhost:5173"
    assert origin in settings.CORS_ORIGINS
    headers = {"Origin": origin, "Access-Control-Request-Method": "GET"}
    response = client.options(f"{prefix}/health", headers=headers)
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert "access-control-allow-credentials" not in response.headers
    assert client.get(f"{prefix}/health", headers={"Origin": origin}).headers["access-control-allow-origin"] == origin
    headers["Origin"] = "https://untrusted.example"
    response = client.options(f"{prefix}/health", headers=headers)
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
    assert "access-control-allow-origin" not in client.get(f"{prefix}/health", headers={"Origin": headers["Origin"]}).headers
