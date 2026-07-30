# PipelineGuard

A production-oriented data quality and pipeline observability platform built with FastAPI, PostgreSQL, Celery, Redis, React, and Docker.

> **Current status:** Stage 1 provides only the repository and backend engineering foundation. Authentication, workspaces, uploads, profiling, quality rules, anomaly detection, Celery, Redis, and React are not implemented.

## Technology Stack

- Python 3.11
- FastAPI and Uvicorn
- PostgreSQL 16
- SQLAlchemy 2.x and Psycopg 3
- Alembic
- Pydantic v2 and Pydantic Settings
- Pytest and HTTPX-backed FastAPI TestClient
- Ruff and MyPy
- Docker and Docker Compose
- GitHub Actions

The backend uses synchronous SQLAlchemy consistently. Database-facing endpoints are regular `def` handlers, allowing FastAPI to execute blocking work in its thread pool. This keeps the foundation straightforward without mixing synchronous and asynchronous database patterns.

## Prerequisites

- Windows 10
- Python 3.11
- Git
- Visual Studio Code
- Docker Desktop with Docker Compose v2

## Local Setup with a Virtual Environment

```powershell
git clone https://github.com/<your-github-username>/pipelineguard.git
Set-Location pipelineguard
git switch -c feature/PG-001-project-foundation

py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1

python --version
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pip check

Copy-Item .env.example .env
```

Start PostgreSQL for local development:

```powershell
docker compose up -d db
docker compose ps
```

Apply the baseline migration:

```powershell
python -m alembic upgrade head
python -m alembic current
```

Start the API:

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

Test the endpoints from a second PowerShell terminal:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/"
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/live"
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/ready"
```

Test request ID propagation:

```powershell
$response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/health/live" `
    -Headers @{ "X-Request-ID" = "pg-local-test-001" }

$response.Headers["X-Request-ID"]
```

## Docker Setup

Prepare the environment file:

```powershell
Copy-Item .env.example .env
```

Validate and build the development services:

```powershell
docker compose config
docker compose build api
```

Start PostgreSQL, run migrations, and start the API:

```powershell
docker compose up -d db
docker compose run --rm api python -m alembic upgrade head
docker compose up -d api
docker compose ps
```

View logs:

```powershell
docker compose logs -f api
docker compose logs -f db
```

Inspect the current migration from the API container:

```powershell
docker compose exec api python -m alembic current
```

Stop the services without deleting database data:

```powershell
docker compose down
```

**Destructive development database reset:**

```powershell
docker compose down -v --remove-orphans
```

The API container connects to PostgreSQL through the Compose service hostname `db`, not `localhost`.

The Compose configuration is development-oriented and uses Uvicorn hot reload plus a source bind mount. The Dockerfile default command does not use hot reload and is a safer baseline for a future production deployment, but production deployment is outside Stage 1.

## Environment Configuration

Configuration is loaded from process environment variables and `.env` through Pydantic Settings. `DATABASE_URL` is mandatory and has no password-bearing source-code default.

Never commit `.env`. The committed `.env.example` contains disposable development examples only.

Key variables:

- `APP_NAME`: public application name.
- `APP_VERSION`: current application version.
- `ENVIRONMENT`: `local`, `development`, `test`, `staging`, or `production`.
- `DEBUG`: framework debug mode; production rejects `true`.
- `LOG_LEVEL`: structured logging threshold.
- `API_V1_PREFIX`: API version prefix.
- `DATABASE_URL`: required SQLAlchemy URL using `postgresql+psycopg://`.
- `DATABASE_POOL_SIZE`: persistent connection pool size.
- `DATABASE_MAX_OVERFLOW`: temporary overflow connections.
- `DATABASE_POOL_RECYCLE_SECONDS`: connection recycle interval.
- `DATABASE_CONNECT_TIMEOUT_SECONDS`: PostgreSQL connection timeout.
- `CORS_ALLOWED_ORIGINS`: JSON array of explicitly permitted origins.
- `CORS_ALLOWED_METHODS`: JSON array of permitted methods.
- `CORS_ALLOWED_HEADERS`: JSON array of permitted request headers.
- `CORS_ALLOW_CREDENTIALS`: whether credentialed cross-origin requests are permitted.
- `API_PORT`: API host port used by Docker Compose.
- `POSTGRES_HOST_PORT`: PostgreSQL host port used by Docker Compose.
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`: development database initialization values.
- `TEST_DATABASE_URL`: dedicated PostgreSQL integration-test URL.

For passwords containing reserved URL characters, URL-encode the password inside `DATABASE_URL`.

## Database Migration Commands

```powershell
# Create a migration after adding or changing ORM models.
python -m alembic revision --autogenerate -m "describe schema change"

# Apply every pending migration.
python -m alembic upgrade head

# Show the current revision.
python -m alembic current

# Show detailed migration history.
python -m alembic history --verbose

# Roll back one migration.
python -m alembic downgrade -1
```

Stage 1 includes an empty baseline revision. It establishes Alembic version tracking without creating business tables.

## Running Tests

Run unit tests without PostgreSQL:

```powershell
python -m pytest tests/unit
```

Run the full suite with a dedicated PostgreSQL test service:

```powershell
docker compose -f docker-compose.test.yml up -d db-test

$env:TEST_DATABASE_URL = "postgresql+psycopg://pipelineguard_test:pipelineguard_test_password@localhost:55432/pipelineguard_test"
$env:DATABASE_URL = $env:TEST_DATABASE_URL

python -m alembic upgrade head
python -m pytest

Remove-Item Env:DATABASE_URL
Remove-Item Env:TEST_DATABASE_URL

docker compose -f docker-compose.test.yml down
```

Run only PostgreSQL integration tests:

```powershell
python -m pytest -m integration
```

Generate terminal and HTML coverage reports:

```powershell
python -m pytest `
    --cov=backend.app `
    --cov-report=term-missing `
    --cov-report=html
```

Open the HTML report:

```powershell
Start-Process .\htmlcov\index.html
```

No minimum coverage percentage is claimed during Stage 1.

## Formatting, Linting, and Type Checking

Validate repository configuration and source integrity:

```powershell
python scripts/validate_repository.py
python -m compileall -q backend tests scripts
```

Run formatting, linting, and type checks:

```powershell
python -m ruff format --check .
python -m ruff check .
python -m mypy backend
```

Apply formatting and safe lint fixes:

```powershell
python -m ruff format .
python -m ruff check --fix .
```

Enable optional pre-commit hooks:

```powershell
python -m pre_commit install
python -m pre_commit run --all-files
```

## API Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Public application metadata |
| `GET` | `/api/v1/health/live` | Process liveness |
| `GET` | `/api/v1/health/ready` | PostgreSQL readiness |

Interactive documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`

## Initial Project Structure

```text
pipelineguard/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/
│   └── pull_request_template.md
├── .vscode/
├── backend/
│   ├── alembic/
│   └── app/
│       ├── api/
│       ├── core/
│       ├── db/
│       ├── middleware/
│       ├── schemas/
│       └── main.py
├── scripts/
│   └── validate_repository.py
├── tests/
│   ├── integration/
│   └── unit/
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── alembic.ini
├── docker-compose.test.yml
├── docker-compose.yml
├── Dockerfile
├── LICENSE
└── pyproject.toml
```

## Troubleshooting

### PowerShell blocks virtual environment activation

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### PostgreSQL port 5432 is already in use

Change both host-facing values in `.env`:

```dotenv
POSTGRES_HOST_PORT=5433
DATABASE_URL=postgresql+psycopg://pipelineguard:pipelineguard_dev_password@localhost:5433/pipelineguard
```

Then restart the database:

```powershell
docker compose down
docker compose up -d db
```

The API container still uses `db:5432` internally.

### API port 8000 is already in use

Set a different Compose host port in `.env`:

```dotenv
API_PORT=8001
```

For a local Uvicorn process, use:

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Docker daemon is not running

Open Docker Desktop, wait until the engine is running, then check:

```powershell
docker version
docker info
docker compose version
```

### PostgreSQL is not ready

```powershell
docker compose ps
docker compose logs db
docker compose exec db pg_isready -U pipelineguard -d pipelineguard
```

### Readiness returns HTTP 503

Confirm that local execution uses `localhost` in `.env` and Compose execution uses the `db` hostname override. Restart the service after changing environment values:

```powershell
docker compose restart api
```

### Migration fails

```powershell
python -m alembic history --verbose
python -m alembic current
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/ready"
```

For a disposable development database only:

```powershell
# DESTRUCTIVE

docker compose down -v --remove-orphans
docker compose up -d db
docker compose run --rm api python -m alembic upgrade head
```

### Python cannot import `backend`

Run commands from the repository root, activate the virtual environment, and reinstall the editable package:

```powershell
Get-Location
Get-ChildItem
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### `.env` is not loaded

```powershell
Get-ChildItem -Force .env*
Copy-Item .env.example .env
```

Run the application from the repository root because `.env` is resolved relative to the working directory.

### CORS variables fail validation

Use JSON arrays:

```dotenv
CORS_ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:5173"]
```

Do not use an unquoted comma-separated value.

### Ruff or MyPy is unavailable

```powershell
python -m pip install -e ".[dev]"
python -m ruff --version
python -m mypy --version
```

### Tests skip the PostgreSQL integration test

Start the dedicated test service and set both URLs before running the suite:

```powershell
docker compose -f docker-compose.test.yml up -d db-test

$env:TEST_DATABASE_URL = "postgresql+psycopg://pipelineguard_test:pipelineguard_test_password@localhost:55432/pipelineguard_test"
$env:DATABASE_URL = $env:TEST_DATABASE_URL

python -m alembic upgrade head
python -m pytest -m integration -vv
```

## Development Roadmap

1. **Stage 1:** repository, API foundation, PostgreSQL, migrations, health checks, tests, Docker, and CI.
2. **Future reviewed stages:** authentication, workspaces, datasets, profiling, rules, observability, anomaly detection, background processing, and frontend delivery.

Future stages are intentionally absent from this branch.

## Security Notes

- `.env` and local secret files are ignored by Git.
- `DATABASE_URL` is required from the environment.
- CORS uses an explicit allowlist.
- Production configuration rejects debug mode and wildcard origins.
- Standard error responses do not expose stack traces.
- Application code does not intentionally log request bodies, authorization headers, access tokens, database passwords, or uploaded file contents. Exception logging must be reviewed whenever new integrations are added.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
