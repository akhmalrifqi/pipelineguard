import logging
from collections.abc import Callable

from sqlalchemy import text

from backend.app.db.session import get_engine

logger = logging.getLogger(__name__)
DatabaseHealthChecker = Callable[[], bool]


def check_database_connection() -> bool:
    """Return True when PostgreSQL accepts a simple query."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        logger.warning("database_readiness_check_failed", exc_info=True)
        return False


def get_database_health_checker() -> DatabaseHealthChecker:
    """Provide the database checker as an overridable FastAPI dependency."""
    return check_database_connection
