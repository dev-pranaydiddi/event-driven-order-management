"""Create the initial schema baseline.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-11-26
"""

revision: str = "0001_baseline"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Establish a migration baseline before domain tables are introduced."""


def downgrade() -> None:
    """Remove the migration baseline."""

