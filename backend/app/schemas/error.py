from typing import Any

from backend.app.schemas.common import APIModel


class ErrorDetail(APIModel):
    code: str
    message: str
    details: dict[str, Any] | list[Any] | None = None


class ErrorResponse(APIModel):
    error: ErrorDetail
    request_id: str
