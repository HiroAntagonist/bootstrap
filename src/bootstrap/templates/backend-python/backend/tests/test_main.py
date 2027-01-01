# ABOUTME: Tests for the backend's HTTP endpoints.
# ABOUTME: Calls the application directly, without starting a server.

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_reports_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0", "runtime": "python"}


def test_unknown_path_is_not_found():
    assert client.get("/missing").status_code == 404
