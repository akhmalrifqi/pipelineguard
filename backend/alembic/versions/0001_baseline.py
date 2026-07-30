"""Create the PipelineGuard baseline revision.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-07-30 00:00:00
"""

from collections.abc import Sequence

revision: str = "0001_baseline"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Establish the migration baseline without business tables."""


def downgrade() -> None:
    """Remove the migration baseline without dropping business data."""
