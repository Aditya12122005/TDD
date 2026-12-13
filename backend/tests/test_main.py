
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_success():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "Event Ticket Booking System"
    }


def test_cors_allows_configured_frontend_origin():
    response = client.options(
        "/api/auth/me",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
