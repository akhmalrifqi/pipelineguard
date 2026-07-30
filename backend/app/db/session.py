from collections.abc import Generator
from threading import RLock

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.config import get_settings

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None
_engine_lock = RLock()


def get_engine() -> Engine:
    """Create and return the process-wide SQLAlchemy engine lazily."""
    global _engine

    if _engine is None:
        with _engine_lock:
            if _engine is None:
                settings = get_settings()
                _engine = create_engine(
                    settings.database_url,
                    pool_pre_ping=True,
                    pool_size=settings.database_pool_size,
                    max_overflow=settings.database_max_overflow,
                    pool_recycle=settings.database_pool_recycle_seconds,
                    connect_args={
                        "connect_timeout": settings.database_connect_timeout_seconds,
                    },
                )
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Create and return the process-wide SQLAlchemy session factory lazily."""
    global _session_factory

    if _session_factory is None:
        with _engine_lock:
            if _session_factory is None:
                _session_factory = sessionmaker(
                    bind=get_engine(),
                    class_=Session,
                    autoflush=False,
                    expire_on_commit=False,
                )
    return _session_factory


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and always close it after the request."""
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def dispose_engine() -> None:
    """Dispose the engine during application shutdown without creating it."""
    global _engine, _session_factory

    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None
