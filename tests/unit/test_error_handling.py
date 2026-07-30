from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend.app.core.error_handlers import register_exception_handlers
from backend.app.middleware.request_id import RequestIDMiddleware
from backend.app.schemas.error import ErrorResponse


def _create_error_test_app() -> FastAPI:
    test_app = FastAPI()
    test_app.add_middleware(RequestIDMiddleware)
    register_exception_handlers(test_app)
    return test_app


def test_not_found_uses_standard_error_schema(client: TestClient) -> None:
    request_id = "pg-not-found-test"

    response = client.get("/missing-route", headers={"X-Request-ID": request_id})

    assert response.status_code == 404
    payload = ErrorResponse.model_validate(response.json())
    assert payload.error.code == "http_error"
    assert payload.error.message == "Not Found"
    assert payload.request_id == request_id
    assert response.headers["X-Request-ID"] == request_id


def test_unhandled_exception_uses_safe_standard_error_schema() -> None:
    test_app = _create_error_test_app()

    @test_app.get("/explode", response_model=None)
    def explode() -> None:
        raise RuntimeError("sensitive internal stack trace marker")

    request_id = "pg-unhandled-test"
    with TestClient(test_app, raise_server_exceptions=False) as test_client:
        response = test_client.get(
            "/explode",
            headers={"X-Request-ID": request_id},
        )

    assert response.status_code == 500
    payload = ErrorResponse.model_validate(response.json())
    assert payload.error.code == "internal_server_error"
    assert payload.error.message == "An unexpected error occurred."
    assert payload.error.details is None
    assert payload.request_id == request_id
    assert response.headers["X-Request-ID"] == request_id
    assert "RuntimeError" not in response.text
    assert "sensitive internal stack trace marker" not in response.text
    assert "Traceback" not in response.text


def test_http_exception_preserves_retry_after_header() -> None:
    test_app = _create_error_test_app()

    @test_app.get("/rate-limited", response_model=None)
    def rate_limited() -> None:
        raise HTTPException(
            status_code=429,
            detail="Too Many Requests",
            headers={"Retry-After": "60"},
        )

    request_id = "pg-rate-limit-test"
    with TestClient(test_app) as test_client:
        response = test_client.get(
            "/rate-limited",
            headers={"X-Request-ID": request_id},
        )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert response.json()["error"]["code"] == "http_error"
    assert response.json()["request_id"] == request_id
    assert response.headers["X-Request-ID"] == request_id


def test_http_exception_preserves_www_authenticate_header() -> None:
    test_app = _create_error_test_app()

    @test_app.get("/protected", response_model=None)
    def protected() -> None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    request_id = "pg-auth-header-test"
    with TestClient(test_app) as test_client:
        response = test_client.get(
            "/protected",
            headers={"X-Request-ID": request_id},
        )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json()["error"]["code"] == "http_error"
    assert response.json()["request_id"] == request_id
    assert response.headers["X-Request-ID"] == request_id
