"""Add Mira and the first persistent NPC systems.

Revision ID: 20260830_0004
Revises: 20260829_0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260830_0004"
down_revision: str | Sequence[str] | None = "20260829_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MIRA_ID = "00000000-0000-0000-0000-000000001001"
MAIN_WORLD_ID = "00000000-0000-0000-0000-000000000001"


def upgrade() -> None:
    op.create_table(
        "npcs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("world_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("biography", sa.Text(), nullable=False),
        sa.Column("personality", sa.JSON(), nullable=False),
        sa.Column("values", sa.JSON(), nullable=False),
        sa.Column("current_goal", sa.Text(), nullable=False),
        sa.Column("position_x", sa.Float(), nullable=False),
        sa.Column("position_y", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["world_id"], ["worlds.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_npcs_world_id", "npcs", ["world_id"], unique=False)
    op.create_table(
        "npc_relationships",
        sa.Column("npc_id", sa.Uuid(), nullable=False),
        sa.Column("player_id", sa.Uuid(), nullable=False),
        sa.Column("familiarity", sa.Float(), nullable=False),
        sa.Column("trust", sa.Float(), nullable=False),
        sa.Column("affection", sa.Float(), nullable=False),
        sa.Column("respect", sa.Float(), nullable=False),
        sa.Column("fear", sa.Float(), nullable=False),
        sa.Column("obligation", sa.Float(), nullable=False),
        sa.Column("grievance", sa.Float(), nullable=False),
        sa.Column("interaction_count", sa.Integer(), nullable=False),
        sa.Column("last_interaction_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_proactive_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["npc_id"], ["npcs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["player_characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("npc_id", "player_id"),
    )
    op.create_table(
        "npc_memories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("npc_id", sa.Uuid(), nullable=False),
        sa.Column("player_id", sa.Uuid(), nullable=False),
        sa.Column("memory_type", sa.String(length=30), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("importance", sa.Float(), nullable=False),
        sa.Column("emotional_valence", sa.Float(), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_accessed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["npc_id"], ["npcs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["player_characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_npc_memories_npc_player_created",
        "npc_memories",
        ["npc_id", "player_id", "created_at"],
        unique=False,
    )
    op.create_table(
        "npc_conversations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("npc_id", sa.Uuid(), nullable=False),
        sa.Column("player_id", sa.Uuid(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["npc_id"], ["npcs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["player_characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_npc_conversations_npc_player",
        "npc_conversations",
        ["npc_id", "player_id"],
        unique=True,
    )
    op.create_table(
        "npc_messages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("conversation_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("initiated_by_npc", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["conversation_id"], ["npc_conversations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_npc_messages_conversation_created",
        "npc_messages",
        ["conversation_id", "created_at"],
        unique=False,
    )
    op.create_table(
        "npc_decision_traces",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("npc_id", sa.Uuid(), nullable=False),
        sa.Column("player_id", sa.Uuid(), nullable=False),
        sa.Column("purpose", sa.String(length=50), nullable=False),
        sa.Column("model", sa.String(length=200), nullable=False),
        sa.Column("context", sa.JSON(), nullable=False),
        sa.Column("raw_output", sa.Text(), nullable=False),
        sa.Column("parsed_output", sa.JSON(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["npc_id"], ["npcs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["player_characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_npc_decision_traces_npc_player",
        "npc_decision_traces",
        ["npc_id", "player_id"],
        unique=False,
    )

    op.execute(
        sa.text(
            "INSERT INTO npcs "
            "(id, world_id, name, biography, personality, values, current_goal, "
            "position_x, position_y, created_at, updated_at) VALUES "
            f"('{MIRA_ID}', '{MAIN_WORLD_ID}', 'Mira', "
            "'A patient botanist studying how living systems respond to human intention.', "
            '\'{"curious": 0.9, "warm": 0.72, "cautious": 0.64, '
            '"direct": 0.58}\'::json, '
            '\'{"care_for_living_things": 1.0, "honesty": 0.85, '
            '"curiosity": 0.9, "nonviolence": 0.8}\'::json, '
            "'Learn what the newcomers intend to build in First Light.', "
            "760.0, 360.0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
        )
    )


def downgrade() -> None:
    op.drop_index("ix_npc_decision_traces_npc_player", table_name="npc_decision_traces")
    op.drop_table("npc_decision_traces")
    op.drop_index("ix_npc_messages_conversation_created", table_name="npc_messages")
    op.drop_table("npc_messages")
    op.drop_index("ix_npc_conversations_npc_player", table_name="npc_conversations")
    op.drop_table("npc_conversations")
    op.drop_index("ix_npc_memories_npc_player_created", table_name="npc_memories")
    op.drop_table("npc_memories")
    op.drop_table("npc_relationships")
    op.drop_index("ix_npcs_world_id", table_name="npcs")
    op.drop_table("npcs")
