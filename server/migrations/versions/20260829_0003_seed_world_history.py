"""Seed the first persistent world-history event.

Revision ID: 20260829_0003
Revises: 20260829_0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260829_0003"
down_revision: str | Sequence[str] | None = "20260829_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        sa.text(
            "INSERT INTO world_events (id, world_id, event_type, payload, created_at) VALUES "
            "('00000000-0000-0000-0000-000000000201', "
            "'00000000-0000-0000-0000-000000000001', 'world.founded', "
            '\'{"summary": "The settlement of First Light was founded."}\'::json, '
            "CURRENT_TIMESTAMP)"
        )
    )


def downgrade() -> None:
    op.execute(
        sa.text("DELETE FROM world_events WHERE id = '00000000-0000-0000-0000-000000000201'")
    )
