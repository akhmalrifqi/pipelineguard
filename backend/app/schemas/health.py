from typing import Literal

from backend.app.schemas.common import APIModel


class HealthCheckResponse(APIModel):
    status: Literal["ok"]
    service: Literal["pipelineguard-api"]


class ReadinessResponse(APIModel):
    status: Literal["ready", "not_ready"]
    checks: dict[str, Literal["up", "down"]]
