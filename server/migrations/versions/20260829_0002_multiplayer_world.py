"""Add the persistent multiplayer world.

Revision ID: 20260829_0002
Revises: 20260828_0001
"""

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision: str = "20260829_0002"
down_revision: str | Sequence[str] | None = "20260828_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MAIN_WORLD_ID = UUID("00000000-0000-0000-0000-000000000001")
WELCOME_SIGN_ID = UUID("00000000-0000-0000-0000-000000000101")


def upgrade() -> None:
    op.create_table(
        "worlds",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("width", sa.Float(), nullable=False),
        sa.Column("height", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "player_characters",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("world_id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.String(length=32), nullable=False),
        sa.Column("position_x", sa.Float(), nullable=False),
        sa.Column("position_y", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["world_id"], ["worlds.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_player_characters_world_id",
        "player_characters",
        ["world_id"],
        unique=False,
    )
    op.create_table(
        "world_entities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("world_id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(length=50), nullable=False),
        sa.Column("position_x", sa.Float(), nullable=False),
        sa.Column("position_y", sa.Float(), nullable=False),
        sa.Column("properties", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["world_id"], ["worlds.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_world_entities_world_id",
        "world_entities",
        ["world_id"],
        unique=False,
    )

    worlds = sa.table(
        "worlds",
        sa.column("id", sa.Uuid()),
        sa.column("slug", sa.String()),
        sa.column("name", sa.String()),
        sa.column("width", sa.Float()),
        sa.column("height", sa.Float()),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        worlds,
        [
            {
                "id": MAIN_WORLD_ID,
                "slug": "main",
                "name": "First Light",
                "width": 1920.0,
                "height": 1080.0,
                "created_at": datetime.now(UTC),
            }
        ],
    )
    op.execute(
        sa.text(
            "INSERT INTO world_entities "
            "(id, world_id, kind, position_x, position_y, properties) VALUES "
            f"('{WELCOME_SIGN_ID}', '{MAIN_WORLD_ID}', 'sign', 640.0, 280.0, "
            '\'{"text": "Welcome to First Light"}\'::json)'
        )
    )


def downgrade() -> None:
    op.drop_index("ix_world_entities_world_id", table_name="world_entities")
    op.drop_table("world_entities")
    op.drop_index("ix_player_characters_world_id", table_name="player_characters")
    op.drop_table("player_characters")
    op.drop_table("worlds")
