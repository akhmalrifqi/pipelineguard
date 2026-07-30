from fastapi.testclient import TestClient

from backend.app.db.health import get_database_health_checker
from backend.app.main import app
from backend.app.schemas.health import HealthCheckResponse, ReadinessResponse


def test_liveness_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    payload = HealthCheckResponse.model_validate(response.json())
    assert payload.status == "ok"
    assert payload.service == "pipelineguard-api"


def test_readiness_endpoint_when_database_is_available(client: TestClient) -> None:
    app.dependency_overrides[get_database_health_checker] = lambda: lambda: True

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    payload = ReadinessResponse.model_validate(response.json())
    assert payload.status == "ready"
    assert payload.checks == {"database": "up"}


def test_readiness_endpoint_when_database_is_unavailable(client: TestClient) -> None:
    app.dependency_overrides[get_database_health_checker] = lambda: lambda: False

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    payload = ReadinessResponse.model_validate(response.json())
    assert payload.status == "not_ready"
    assert payload.checks == {"database": "down"}
