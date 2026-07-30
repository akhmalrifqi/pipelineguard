from uuid import UUID

from fastapi.testclient import TestClient

REQUEST_ID_HEADER = "X-Request-ID"


def test_valid_client_request_id_is_returned(client: TestClient) -> None:
    request_id = "pg-client-123"

    response = client.get("/api/v1/health/live", headers={REQUEST_ID_HEADER: request_id})

    assert response.status_code == 200
    assert response.headers[REQUEST_ID_HEADER] == request_id


def test_invalid_client_request_id_is_replaced(client: TestClient) -> None:
    response = client.get(
        "/api/v1/health/live",
        headers={REQUEST_ID_HEADER: "invalid request id with spaces"},
    )

    assert response.status_code == 200
    generated_request_id = response.headers[REQUEST_ID_HEADER]
    assert generated_request_id != "invalid request id with spaces"
    assert str(UUID(generated_request_id)) == generated_request_id
