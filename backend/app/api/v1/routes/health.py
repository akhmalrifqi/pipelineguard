from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from backend.app.db.health import DatabaseHealthChecker, get_database_health_checker
from backend.app.schemas.health import HealthCheckResponse, ReadinessResponse

router = APIRouter()


@router.get(
    "/live",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness check",
)
def liveness() -> HealthCheckResponse:
    """Confirm that the API process is running."""
    return HealthCheckResponse(status="ok", service="pipelineguard-api")


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": ReadinessResponse,
            "description": "The API is running, but PostgreSQL is unavailable.",
        }
    },
    summary="Readiness check",
)
def readiness(
    response: Response,
    database_checker: Annotated[
        DatabaseHealthChecker,
        Depends(get_database_health_checker),
    ],
) -> ReadinessResponse:
    """Confirm that the API can connect to PostgreSQL."""
    if database_checker():
        return ReadinessResponse(status="ready", checks={"database": "up"})

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return ReadinessResponse(status="not_ready", checks={"database": "down"})
