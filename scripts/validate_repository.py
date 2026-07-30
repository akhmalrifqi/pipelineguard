"""Validate PipelineGuard repository configuration and source integrity."""

from __future__ import annotations

import ast
import json
import re
import sys
import tomllib
from collections.abc import Callable
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - exercised only without development dependencies
    yaml = None

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_UVICORN_TARGET = "backend.app.main:app"
REQUIRED_ENVIRONMENT_VARIABLES = {
    "APP_NAME",
    "APP_VERSION",
    "ENVIRONMENT",
    "DEBUG",
    "LOG_LEVEL",
    "API_V1_PREFIX",
    "DOCS_URL",
    "REDOC_URL",
    "OPENAPI_URL",
    "DATABASE_URL",
    "DATABASE_POOL_SIZE",
    "DATABASE_MAX_OVERFLOW",
    "DATABASE_POOL_RECYCLE_SECONDS",
    "DATABASE_CONNECT_TIMEOUT_SECONDS",
    "CORS_ALLOWED_ORIGINS",
    "CORS_ALLOWED_METHODS",
    "CORS_ALLOWED_HEADERS",
    "CORS_ALLOW_CREDENTIALS",
    "API_PORT",
    "POSTGRES_HOST_PORT",
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "TEST_DATABASE_URL",
}
TEXT_FILE_SUFFIXES = {
    ".dockerfile",
    ".ini",
    ".json",
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
UVICORN_MODULE_PATTERN = re.compile(r"backend\.app\.main(?::app)?")
EXCLUDED_DIRECTORY_NAMES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "htmlcov",
    "venv",
}


class ValidationFailure(Exception):
    """Raised when one or more repository checks fail."""


def _relative(path: Path) -> str:
    return path.relative_to(REPOSITORY_ROOT).as_posix()


def _is_excluded(path: Path) -> bool:
    return any(part in EXCLUDED_DIRECTORY_NAMES for part in path.relative_to(REPOSITORY_ROOT).parts)


def _iter_files(*suffixes: str) -> list[Path]:
    suffix_set = set(suffixes)
    return sorted(
        path
        for path in REPOSITORY_ROOT.rglob("*")
        if (path.is_file() and not _is_excluded(path) and path.suffix.lower() in suffix_set)
    )


def _parse_json_files(errors: list[str]) -> None:
    for path in _iter_files(".json"):
        try:
            with path.open(encoding="utf-8") as file_handle:
                json.load(file_handle)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid JSON in {_relative(path)}: {exc}")


def _parse_toml(errors: list[str]) -> None:
    path = REPOSITORY_ROOT / "pyproject.toml"
    try:
        with path.open("rb") as file_handle:
            tomllib.load(file_handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"Invalid TOML in {_relative(path)}: {exc}")


def _parse_yaml_files(errors: list[str]) -> None:
    yaml_paths = _iter_files(".yaml", ".yml")
    if yaml is None:
        if yaml_paths:
            errors.append(
                "PyYAML is required to validate YAML files; install development dependencies."
            )
        return

    for path in yaml_paths:
        try:
            with path.open(encoding="utf-8") as file_handle:
                list(yaml.safe_load_all(file_handle))
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            errors.append(f"Invalid YAML in {_relative(path)}: {exc}")


def _parse_python_files(errors: list[str]) -> None:
    for path in _iter_files(".py"):
        try:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append(f"Invalid Python source in {_relative(path)}: {exc}")


def _check_python_markdown_fences(errors: list[str]) -> None:
    markdown_fence = "`" * 3
    for path in _iter_files(".py"):
        source = path.read_text(encoding="utf-8")
        if markdown_fence in source:
            errors.append(f"Markdown fence found in Python source: {_relative(path)}")


def _is_text_candidate(path: Path) -> bool:
    return (
        path.name in {"Dockerfile", ".dockerignore", ".env.example", ".gitignore"}
        or path.suffix.lower() in TEXT_FILE_SUFFIXES
    )


def _check_uvicorn_targets(errors: list[str]) -> None:
    matches_found = 0
    for path in sorted(REPOSITORY_ROOT.rglob("*")):
        if (
            not path.is_file()
            or _is_excluded(path)
            or path.suffix.lower() == ".py"
            or not _is_text_candidate(path)
        ):
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue

        for line_number, line in enumerate(content.splitlines(), start=1):
            for match in UVICORN_MODULE_PATTERN.finditer(line):
                matches_found += 1
                if match.group(0) != EXPECTED_UVICORN_TARGET:
                    errors.append(
                        "Invalid Uvicorn target "
                        f"in {_relative(path)}:{line_number}: {match.group(0)}"
                    )

    if matches_found == 0:
        errors.append("No Uvicorn application target was found in repository text files.")


def _read_dotenv_keys(path: Path) -> set[str]:
    keys: set[str] = set()
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _ = line.split("=", maxsplit=1)
        normalized_key = key.strip()
        if normalized_key:
            keys.add(normalized_key)
    return keys


def _check_environment_example(errors: list[str]) -> None:
    path = REPOSITORY_ROOT / ".env.example"
    if not path.is_file():
        errors.append("Missing .env.example")
        return

    try:
        present_variables = _read_dotenv_keys(path)
    except (OSError, UnicodeError) as exc:
        errors.append(f"Cannot read .env.example: {exc}")
        return

    missing_variables = sorted(REQUIRED_ENVIRONMENT_VARIABLES - present_variables)
    if missing_variables:
        errors.append("Missing required variables in .env.example: " + ", ".join(missing_variables))


def validate_repository() -> None:
    """Run all repository validation checks and raise on failure."""
    errors: list[str] = []
    checks: tuple[tuple[str, Callable[[list[str]], None]], ...] = (
        ("JSON", _parse_json_files),
        ("TOML", _parse_toml),
        ("YAML", _parse_yaml_files),
        ("Python syntax", _parse_python_files),
        ("Python Markdown fences", _check_python_markdown_fences),
        ("Uvicorn targets", _check_uvicorn_targets),
        ("environment example", _check_environment_example),
    )

    for _, check in checks:
        check(errors)

    if errors:
        formatted_errors = "\n".join(f"- {error}" for error in errors)
        raise ValidationFailure(f"Repository validation failed:\n{formatted_errors}")


def main() -> int:
    try:
        validate_repository()
    except ValidationFailure as exc:
        print(exc, file=sys.stderr)
        return 1

    print("REPOSITORY_VALIDATION_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
