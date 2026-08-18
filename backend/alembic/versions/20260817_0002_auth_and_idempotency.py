"""Add auth ownership and research-run idempotency.

Revision ID: 20260817_0002
Revises: 20260805_0001
Create Date: 2026-08-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260817_0002"
down_revision: str | None = "20260805_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("projects", sa.Column("owner_id", sa.String(length=36), nullable=True))
    op.create_index(op.f("ix_projects_owner_id"), "projects", ["owner_id"])
    op.create_foreign_key("fk_projects_owner_id_users", "projects", "users", ["owner_id"], ["id"])

    op.add_column(
        "research_runs",
        sa.Column("idempotency_key", sa.String(length=120), nullable=True),
    )
    op.create_index(
        op.f("ix_research_runs_idempotency_key"),
        "research_runs",
        ["idempotency_key"],
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_research_runs_idempotency_key"), table_name="research_runs")
    op.drop_column("research_runs", "idempotency_key")
    op.drop_constraint("fk_projects_owner_id_users", "projects", type_="foreignkey")
    op.drop_index(op.f("ix_projects_owner_id"), table_name="projects")
    op.drop_column("projects", "owner_id")
