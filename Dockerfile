FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system pipelineguard \
    && adduser --system \
        --ingroup pipelineguard \
        --home /home/pipelineguard \
        pipelineguard

COPY pyproject.toml README.md LICENSE ./

RUN python -c "import subprocess, sys, tomllib; data = tomllib.load(open('pyproject.toml', 'rb')); requirements = data['build-system']['requires'] + data['project']['dependencies']; subprocess.check_call([sys.executable, '-m', 'pip', 'install', *requirements])"

COPY backend ./backend
COPY alembic.ini ./alembic.ini

RUN python -m pip install --no-deps --no-build-isolation . \
    && chown -R pipelineguard:pipelineguard /app

USER pipelineguard

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
