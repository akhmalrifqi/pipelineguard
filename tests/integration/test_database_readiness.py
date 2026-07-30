import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

pytestmark = pytest.mark.integration


def test_readiness_uses_a_real_postgresql_database(
    client: TestClient,
    test_database_url: str,
) -> None:
    verification_engine = create_engine(test_database_url, pool_pre_ping=True)
    try:
        with verification_engine.connect() as connection:
            assert connection.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        verification_engine.dispose()

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {"database": "up"},
    }
