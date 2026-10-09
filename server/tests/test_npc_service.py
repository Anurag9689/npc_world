from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from pydantic import ValidationError

from npc_world_server.ai.fake import FakeAIProvider
from npc_world_server.config import Settings
from npc_world_server.npc.repository import (
    MIRA_ID,
    MemorySnapshot,
    NPCContext,
    NPCSnapshot,
    RelationshipSnapshot,
)
from npc_world_server.npc.service import DialogueDecision, NPCService, RelationshipDelta
from npc_world_server.realtime.simulation import PlayerState

PLAYER_ID = UUID("20000000-0000-0000-0000-000000000001")


class FakeNPCRepository:
    def __init__(self) -> None:
        self.npc = NPCSnapshot(
            id=MIRA_ID,
            name="Mira",
            biography="A botanist.",
            personality={"curious": 0.9},
            values={"honesty": 0.8},
            current_goal="Learn about newcomers.",
            position_x=760,
            position_y=360,
        )
        self.relationship = RelationshipSnapshot(
            familiarity=0,
            trust=0.1,
            affection=0,
            respect=0,
            fear=0,
            obligation=0,
            grievance=0,
            interaction_count=0,
            last_interaction_at=None,
            last_proactive_at=None,
        )
        self.memories: list[MemorySnapshot] = []
        self.recorded_exchange: dict[str, Any] | None = None

    async def list_npcs(self) -> list[NPCSnapshot]:
        return [self.npc]

    async def load_context(self, *, npc_id: UUID, player_id: UUID) -> NPCContext:
        assert npc_id == MIRA_ID
        assert player_id == PLAYER_ID
        return NPCContext(
            npc=self.npc,
            relationship=self.relationship,
            memories=self.memories,
            recent_messages=[],
        )

    async def record_exchange(self, **kwargs: Any) -> RelationshipSnapshot:
        self.recorded_exchange = kwargs
        deltas = kwargs["relationship_delta"]
        self.relationship = replace(
            self.relationship,
            familiarity=self.relationship.familiarity + deltas.get("familiarity", 0),
            trust=self.relationship.trust + deltas.get("trust", 0),
            interaction_count=self.relationship.interaction_count + 1,
            last_interaction_at=datetime.now(UTC),
        )
        memory = kwargs.get("memory")
        if memory:
            self.memories.append(
                MemorySnapshot(
                    id=UUID("30000000-0000-0000-0000-000000000001"),
                    memory_type=memory["memory_type"],
                    summary=memory["summary"],
                    importance=memory["importance"],
                    emotional_valence=memory["emotional_valence"],
                    created_at=datetime.now(UTC),
                )
            )
        return self.relationship

    async def record_proactive_message(
        self,
        *,
        npc_id: UUID,
        player_id: UUID,
        message: str,
    ) -> None:
        assert message
        self.relationship = replace(
            self.relationship,
            last_proactive_at=datetime.now(UTC),
        )

    async def inspect(self, *, npc_id: UUID, player_id: UUID) -> dict[str, object]:
        return {}


def settings() -> Settings:
    return Settings(_env_file=None, ai_provider="fake")


@pytest.mark.asyncio
async def test_dialogue_records_memory_and_relationship_change() -> None:
    repository = FakeNPCRepository()
    service = NPCService(repository, FakeAIProvider(), settings())
    player = PlayerState(id=PLAYER_ID, display_name="Anurag", x=700, y=360)

    reply = await service.talk(
        npc_id=MIRA_ID,
        player=player,
        text="I want to grow a garden here.",
    )

    assert reply.npc_name == "Mira"
    assert "interesting" in reply.text.lower()
    assert repository.recorded_exchange is not None
    assert repository.recorded_exchange["memory"]["summary"]
    assert reply.relationship.familiarity == pytest.approx(0.04)
    assert reply.relationship.trust == pytest.approx(0.11)


@pytest.mark.asyncio
async def test_mira_initiates_only_once_per_cooldown() -> None:
    repository = FakeNPCRepository()
    service = NPCService(repository, FakeAIProvider(), settings())
    player = PlayerState(id=PLAYER_ID, display_name="Anurag", x=700, y=360)

    first = await service.maybe_proactive(player)
    second = await service.maybe_proactive(player)

    assert first is not None
    assert first.initiated_by_npc
    assert "Mira" in first.text
    assert second is None


@pytest.mark.asyncio
async def test_dialogue_requires_physical_proximity() -> None:
    repository = FakeNPCRepository()
    service = NPCService(repository, FakeAIProvider(), settings())
    far_player = PlayerState(id=PLAYER_ID, display_name="Anurag", x=100, y=100)

    with pytest.raises(PermissionError, match="closer"):
        await service.talk(npc_id=MIRA_ID, player=far_player, text="Can you hear me?")


@pytest.mark.asyncio
async def test_mira_greeting_changes_with_relationship() -> None:
    repository = FakeNPCRepository()
    service = NPCService(repository, FakeAIProvider(), settings())
    player = PlayerState(id=PLAYER_ID, display_name="Anurag", x=700, y=360)

    repository.relationship = replace(repository.relationship, trust=0.7)
    trusted = await service.begin_interaction(npc_id=MIRA_ID, player=player)
    repository.relationship = replace(repository.relationship, trust=0.1, grievance=0.6)
    aggrieved = await service.begin_interaction(npc_id=MIRA_ID, player=player)

    assert "someone I trust" in trusted.text
    assert "speak plainly" in aggrieved.text


def test_relationship_delta_rejects_large_model_proposals() -> None:
    with pytest.raises(ValidationError):
        RelationshipDelta(trust=0.9)


def test_dialogue_decision_normalizes_string_memory() -> None:
    decision = DialogueDecision.model_validate(
        {
            "reply": "Tell me more.",
            "memory": "The player wants to grow a garden.",
            "relationship_delta": {"trust": 0.03},
            "intent": "learn",
        }
    )

    assert decision.memory is not None
    assert decision.memory.summary == "The player wants to grow a garden."
    assert decision.memory.importance == 0.5


def test_dialogue_decision_normalizes_glm_memory_aliases() -> None:
    decision = DialogueDecision.model_validate(
        {
            "reply": "What would you like to grow?",
            "memory": {
                "topic": "player_goal",
                "content": "The player wants to grow a garden.",
                "importance": 0.7,
            },
            "relationship_delta": {"trust": 0.02},
            "intent": "learn",
        }
    )

    assert decision.memory is not None
    assert decision.memory.memory_type == "player_goal"
    assert decision.memory.summary == "The player wants to grow a garden."
    assert decision.memory.emotional_valence == 0


def test_dialogue_decision_normalizes_glm_fact_object_and_long_intent() -> None:
    decision = DialogueDecision.model_validate(
        {
            "reply": "What would you like to grow?",
            "memory": {"player_intention": "Wants to grow a garden."},
            "relationship_delta": {"respect": 0.03},
            "intent": "Understand the player's gardening motivation and values in much more detail"
            * 2,
        }
    )

    assert decision.memory is not None
    assert decision.memory.memory_type == "player_intention"
    assert decision.memory.summary == "Wants to grow a garden."
    assert len(decision.intent) == 80
