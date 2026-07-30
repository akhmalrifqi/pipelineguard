import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

UNIT_TEST_DATABASE_URL = (
    "postgresql+psycopg://pipelineguard_test:"
    "pipelineguard_test_password@localhost:55432/pipelineguard_test"
)

os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DEBUG", "false")
os.environ.setdefault("LOG_LEVEL", "CRITICAL")
os.environ.setdefault("CORS_ALLOWED_ORIGINS", "[]")
os.environ.setdefault("DATABASE_URL", os.getenv("TEST_DATABASE_URL", UNIT_TEST_DATABASE_URL))

from backend.app.core.config import get_settings  # noqa: E402
from backend.app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Generator[None, None, None]:
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def test_database_url() -> str:
    value = os.getenv("TEST_DATABASE_URL")
    if not value:
        pytest.skip("TEST_DATABASE_URL is not set; PostgreSQL integration test skipped.")
    return value


@pytest.fixture(scope="session", autouse=True)
def clear_settings_cache_after_tests() -> Generator[None, None, None]:
    yield
    get_settings.cache_clear()
