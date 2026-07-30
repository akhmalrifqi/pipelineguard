import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.router import api_router
from backend.app.core.config import get_settings
from backend.app.core.error_handlers import register_exception_handlers
from backend.app.core.logging import configure_logging
from backend.app.db.session import dispose_engine
from backend.app.middleware.request_id import RequestIDMiddleware
from backend.app.schemas.root import RootResponse

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    logger.info(
        "application_started",
        extra={
            "application": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
        },
    )
    yield
    dispose_engine()
    logger.info("application_stopped")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allowed_methods,
    allow_headers=settings.cors_allowed_headers,
)
app.add_middleware(RequestIDMiddleware)

register_exception_handlers(app)
app.include_router(api_router)


@app.get("/", response_model=RootResponse, tags=["root"], summary="API information")
def root() -> RootResponse:
    """Return non-sensitive application metadata."""
    return RootResponse(
        application=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        documentation_url=settings.docs_url,
    )
