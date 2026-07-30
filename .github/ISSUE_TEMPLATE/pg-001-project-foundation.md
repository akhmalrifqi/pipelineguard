---
name: PG-001 Project Foundation
title: "PG-001: Establish project foundation and backend engineering setup"
about: Track the Stage 1 PipelineGuard engineering foundation
labels: enhancement, backend, infrastructure
assignees: ""
---

## Background

PipelineGuard requires a clean engineering foundation before business features are implemented.

## Scope

- FastAPI modular monolith foundation.
- PostgreSQL connectivity with SQLAlchemy 2.x and Psycopg 3.
- Alembic baseline migration.
- Root, liveness, and readiness endpoints.
- Structured logging and request ID middleware.
- Standard exception handling.
- Unit and PostgreSQL integration tests.
- Docker development environment and GitHub Actions CI.

## Acceptance Criteria

- [ ] `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload` starts the API.
- [ ] PostgreSQL reports healthy in Docker Compose.
- [ ] Root and health endpoints return the documented responses.
- [ ] Readiness returns HTTP 503 when PostgreSQL is unavailable.
- [ ] Alembic baseline migration applies successfully.
- [ ] Ruff format and lint checks pass.
- [ ] MyPy passes.
- [ ] Unit and PostgreSQL integration tests pass.
- [ ] Docker image builds successfully.
- [ ] No real secrets are committed.

## Out of Scope

Authentication, users, workspaces, uploads, profiling, quality rules, anomaly detection, Celery, Redis, React, Kubernetes, Terraform, and production deployment.

## Technical Notes

- Use Python 3.11.
- Use synchronous SQLAlchemy consistently.
- Keep `DATABASE_URL` mandatory and environment-driven.
- Do not replace PostgreSQL integration testing with SQLite.

## Checklist

- [ ] Application foundation
- [ ] Database foundation
- [ ] Alembic baseline
- [ ] Middleware and logging
- [ ] Exception handling
- [ ] Tests
- [ ] Docker
- [ ] CI
- [ ] Documentation
