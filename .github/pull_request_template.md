## Summary

Establishes PipelineGuard Stage 1: project foundation and engineering setup.

## Changes

- FastAPI modular application foundation.
- Environment-driven PostgreSQL configuration.
- SQLAlchemy session and Alembic baseline.
- Root, liveness, and readiness endpoints.
- Request ID middleware, structured logging, and standard error responses.
- Unit and PostgreSQL integration tests.
- Docker development services and CI validation.

## Testing

```text
python -m ruff format --check .
python -m ruff check .
python -m mypy backend
python -m alembic upgrade head
python -m alembic current
python -m pytest
```

## Evidence

- [ ] `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload` starts successfully.
- [ ] `docker compose ps` shows `db` healthy and `api` running.
- [ ] `GET /` succeeds.
- [ ] `GET /api/v1/health/live` succeeds.
- [ ] `GET /api/v1/health/ready` succeeds with PostgreSQL available.
- [ ] Response contains `X-Request-ID`.
- [ ] Ruff, MyPy, Alembic, and Pytest outputs are attached.
- [ ] GitHub Actions is green.

## Checklist

- [ ] Scope remains limited to Stage 1.
- [ ] No authentication, user, workspace, dataset, background-job, or frontend features were added.
- [ ] No real secret is committed.
- [ ] PostgreSQL is used for integration testing.
- [ ] README setup instructions were verified.

## Known Limitations

- No business tables or business endpoints exist yet.
- Docker Compose is development-oriented and uses hot reload.
- Production deployment is outside Stage 1.
