from fastapi.testclient import TestClient

from backend.app.schemas.root import RootResponse


def test_root_endpoint_returns_public_metadata(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    payload = RootResponse.model_validate(response.json())
    assert payload.application == "PipelineGuard API"
    assert payload.version == "0.1.0"
    assert payload.environment == "test"
    assert payload.documentation_url == "/docs"
    assert "database_url" not in response.text
    assert "password" not in response.text.lower()
