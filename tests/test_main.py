"""
Automated tests for the Nectarine API.

Validates application metadata and health check endpoints
to ensure they return the expected HTTP status and JSON response.
"""

from fastapi import status
from fastapi.testclient import TestClient

from backend.main import app


# Create an HTTP test client for the FastAPI application.
client = TestClient(app)


def test_root_endpoint() -> None:
    """
    Verify that the root endpoint returns application metadata.
    """

    # Send a GET request to the application root.
    response = client.get("/")

    # Verify that the request completed successfully.
    assert response.status_code == status.HTTP_200_OK

    # Validate the complete response against the expected API contract.
    assert response.json() == {
        "application": "Nectarine API",
        "version": app.version,
        "status": "running",
    }


def test_health_check_endpoint() -> None:
    """
    Verify that the health endpoint reports a healthy service.
    """

    response = client.get("/api/health")

    assert response.status_code == status.HTTP_200_OK

    assert response.json() == {
        "status": "healthy",
        "service": "Nectarine Backend",
    }