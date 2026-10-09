from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from npc_world_server.db.models import (
    NPC,
    NPCConversation,
    NPCDecisionTrace,
    NPCMemory,
    NPCMessage,
    NPCRelationship,
)
from npc_world_server.db.world_repository import MAIN_WORLD_ID

MIRA_ID = UUID("00000000-0000-0000-0000-000000001001")
RELATIONSHIP_FIELDS = (
    "familiarity",
    "trust",
    "affection",
    "respect",
    "fear",
    "obligation",
    "grievance",
)


@dataclass(frozen=True, slots=True)
class NPCSnapshot:
    id: UUID
    name: str
    biography: str
    personality: dict[str, Any]
    values: dict[str, Any]
    current_goal: str
    position_x: float
    position_y: float

    def public_payload(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "name": self.name,
            "x": self.position_x,
            "y": self.position_y,
            "role": "Botanist",
        }


@dataclass(frozen=True, slots=True)
class RelationshipSnapshot:
    familiarity: float
    trust: float
    affection: float
    respect: float
    fear: float
    obligation: float
    grievance: float
    interaction_count: int
    last_interaction_at: datetime | None
    last_proactive_at: datetime | None

    def dimensions(self) -> dict[str, float]:
        return {field: float(getattr(self, field)) for field in RELATIONSHIP_FIELDS}


@dataclass(frozen=True, slots=True)
class MemorySnapshot:
    id: UUID
    memory_type: str
    summary: str
    importance: float
    emotional_valence: float
    created_at: datetime


@dataclass(frozen=True, slots=True)
class MessageSnapshot:
    role: str
    content: str
    initiated_by_npc: bool
    created_at: datetime


@dataclass(frozen=True, slots=True)
class NPCContext:
    npc: NPCSnapshot
    relationship: RelationshipSnapshot
    memories: list[MemorySnapshot]
    recent_messages: list[MessageSnapshot]


class NPCRepository(Protocol):
    async def list_npcs(self) -> list[NPCSnapshot]: ...

    async def load_context(self, *, npc_id: UUID, player_id: UUID) -> NPCContext: ...

    async def record_exchange(
        self,
        *,
        npc_id: UUID,
        player_id: UUID,
        player_text: str,
        npc_reply: str,
        memory: dict[str, Any] | None,
        relationship_delta: dict[str, float],
        model: str,
        trace_context: dict[str, object],
        raw_output: str,
        parsed_output: dict[str, object],
        latency_ms: int,
    ) -> RelationshipSnapshot: ...

    async def record_proactive_message(
        self,
        *,
        npc_id: UUID,
        player_id: UUID,
        message: str,
    ) -> None: ...

    async def inspect(self, *, npc_id: UUID, player_id: UUID) -> dict[str, object]: ...


class PostgresNPCRepository:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self._sessions = sessions

    async def list_npcs(self) -> list[NPCSnapshot]:
        async with self._sessions() as session:
            result = await session.scalars(
                select(NPC).where(NPC.world_id == MAIN_WORLD_ID).order_by(NPC.name)
            )
            return [self._npc_snapshot(npc) for npc in result]

    async def load_context(self, *, npc_id: UUID, player_id: UUID) -> NPCContext:
        async with self._sessions() as session:
            npc = await session.get(NPC, npc_id)
            if npc is None:
                raise LookupError("NPC not found")
            relationship = await self._get_or_create_relationship(session, npc_id, player_id)
            conversation = await self._get_or_create_conversation(session, npc_id, player_id)
            await session.commit()

            memories_result = await session.scalars(
                select(NPCMemory)
                .where(NPCMemory.npc_id == npc_id, NPCMemory.player_id == player_id)
                .order_by(NPCMemory.importance.desc(), NPCMemory.created_at.desc())
                .limit(8)
            )
            messages_result = await session.scalars(
                select(NPCMessage)
                .where(NPCMessage.conversation_id == conversation.id)
                .order_by(NPCMessage.created_at.desc())
                .limit(12)
            )
            memories = list(memories_result)
            messages = list(messages_result)
            messages.reverse()
            return NPCContext(
                npc=self._npc_snapshot(npc),
                relationship=self._relationship_snapshot(relationship),
                memories=[self._memory_snapshot(memory) for memory in memories],
                recent_messages=[self._message_snapshot(message) for message in messages],
            )

    async def record_exchange(
        self,
        *,
        npc_id: UUID,
        player_id: UUID,
        player_text: str,
        npc_reply: str,
        memory: dict[str, Any] | None,
        relationship_delta: dict[str, float],
        model: str,
        trace_context: dict[str, object],
        raw_output: str,
        parsed_output: dict[str, object],
        latency_ms: int,
    ) -> RelationshipSnapshot:
        now = datetime.now(UTC)
        async with self._sessions() as session:
            relationship = await self._get_or_create_relationship(session, npc_id, player_id)
            conversation = await self._get_or_create_conversation(session, npc_id, player_id)
            session.add_all(
                [
                    NPCMessage(
                        id=uuid4(),
                        conversation_id=conversation.id,
                        role="player",
                        content=player_text,
                        initiated_by_npc=False,
                        created_at=now,
                    ),
                    NPCMessage(
                        id=uuid4(),
                        conversation_id=conversation.id,
                        role="npc",
                        content=npc_reply,
                        initiated_by_npc=False,
                        created_at=now + timedelta(microseconds=1),
                    ),
                ]
            )
            conversation.updated_at = now
            relationship.interaction_count += 1
            relationship.last_interaction_at = now
            for field, delta in relationship_delta.items():
                if field not in RELATIONSHIP_FIELDS:
                    continue
                current = float(getattr(relationship, field))
                setattr(relationship, field, min(1.0, max(0.0, current + delta)))

            if memory is not None and str(memory.get("summary", "")).strip():
                session.add(
                    NPCMemory(
                        id=uuid4(),
                        npc_id=npc_id,
                        player_id=player_id,
                        memory_type=str(memory.get("memory_type", "episodic")),
                        summary=str(memory["summary"]).strip()[:500],
                        importance=min(1.0, max(0.0, float(memory.get("importance", 0.5)))),
                        emotional_valence=min(
                            1.0,
                            max(-1.0, float(memory.get("emotional_valence", 0.0))),
                        ),
                        details=dict(memory.get("details", {})),
                        created_at=now,
                        last_accessed_at=now,
                    )
                )

            session.add(
                NPCDecisionTrace(
                    id=uuid4(),
                    npc_id=npc_id,
                    player_id=player_id,
                    purpose="dialogue",
                    model=model,
                    context=trace_context,
                    raw_output=raw_output[:10000],
                    parsed_output=parsed_output,
                    latency_ms=latency_ms,
                    created_at=now,
                )
            )
            await session.commit()
            return self._relationship_snapshot(relationship)

    async def record_proactive_message(
        self,
        *,
        npc_id: UUID,
        player_id: UUID,
        message: str,
    ) -> None:
        now = datetime.now(UTC)
        async with self._sessions() as session:
            relationship = await self._get_or_create_relationship(session, npc_id, player_id)
            conversation = await self._get_or_create_conversation(session, npc_id, player_id)
            relationship.last_proactive_at = now
            relationship.familiarity = min(1.0, relationship.familiarity + 0.01)
            conversation.updated_at = now
            session.add(
                NPCMessage(
                    id=uuid4(),
                    conversation_id=conversation.id,
                    role="npc",
                    content=message,
                    initiated_by_npc=True,
                    created_at=now,
                )
            )
            await session.commit()

    async def inspect(self, *, npc_id: UUID, player_id: UUID) -> dict[str, object]:
        context = await self.load_context(npc_id=npc_id, player_id=player_id)
        async with self._sessions() as session:
            traces_result = await session.scalars(
                select(NPCDecisionTrace)
                .where(
                    NPCDecisionTrace.npc_id == npc_id,
                    NPCDecisionTrace.player_id == player_id,
                )
                .order_by(NPCDecisionTrace.created_at.desc())
                .limit(5)
            )
            traces = list(traces_result)
        return {
            "npc": context.npc.public_payload(),
            "relationship": {
                **context.relationship.dimensions(),
                "interaction_count": context.relationship.interaction_count,
                "last_interaction_at": self._iso(context.relationship.last_interaction_at),
                "last_proactive_at": self._iso(context.relationship.last_proactive_at),
            },
            "memories": [
                {
                    "id": str(memory.id),
                    "type": memory.memory_type,
                    "summary": memory.summary,
                    "importance": memory.importance,
                    "emotional_valence": memory.emotional_valence,
                    "created_at": memory.created_at.isoformat(),
                }
                for memory in context.memories
            ],
            "recent_messages": [
                {
                    "role": message.role,
                    "content": message.content,
                    "initiated_by_npc": message.initiated_by_npc,
                    "created_at": message.created_at.isoformat(),
                }
                for message in context.recent_messages
            ],
            "decision_traces": [
                {
                    "purpose": trace.purpose,
                    "model": trace.model,
                    "context": trace.context,
                    "raw_output": trace.raw_output,
                    "parsed_output": trace.parsed_output,
                    "latency_ms": trace.latency_ms,
                    "created_at": trace.created_at.isoformat(),
                }
                for trace in traces
            ],
        }

    @staticmethod
    async def _get_or_create_relationship(
        session: AsyncSession,
        npc_id: UUID,
        player_id: UUID,
    ) -> NPCRelationship:
        relationship = await session.get(NPCRelationship, (npc_id, player_id))
        if relationship is None:
            relationship = NPCRelationship(
                npc_id=npc_id,
                player_id=player_id,
                familiarity=0.0,
                trust=0.1,
                affection=0.0,
                respect=0.0,
                fear=0.0,
                obligation=0.0,
                grievance=0.0,
                interaction_count=0,
            )
            session.add(relationship)
            await session.flush()
        return relationship

    @staticmethod
    async def _get_or_create_conversation(
        session: AsyncSession,
        npc_id: UUID,
        player_id: UUID,
    ) -> NPCConversation:
        conversation = await session.scalar(
            select(NPCConversation).where(
                NPCConversation.npc_id == npc_id,
                NPCConversation.player_id == player_id,
            )
        )
        if conversation is None:
            now = datetime.now(UTC)
            conversation = NPCConversation(
                id=uuid4(),
                npc_id=npc_id,
                player_id=player_id,
                started_at=now,
                updated_at=now,
            )
            session.add(conversation)
            await session.flush()
        return conversation

    @staticmethod
    def _npc_snapshot(npc: NPC) -> NPCSnapshot:
        return NPCSnapshot(
            id=npc.id,
            name=npc.name,
            biography=npc.biography,
            personality=dict(npc.personality),
            values=dict(npc.values),
            current_goal=npc.current_goal,
            position_x=npc.position_x,
            position_y=npc.position_y,
        )

    @staticmethod
    def _relationship_snapshot(relationship: NPCRelationship) -> RelationshipSnapshot:
        values = {field: float(getattr(relationship, field)) for field in RELATIONSHIP_FIELDS}
        return RelationshipSnapshot(
            **values,
            interaction_count=relationship.interaction_count,
            last_interaction_at=relationship.last_interaction_at,
            last_proactive_at=relationship.last_proactive_at,
        )

    @staticmethod
    def _memory_snapshot(memory: NPCMemory) -> MemorySnapshot:
        return MemorySnapshot(
            id=memory.id,
            memory_type=memory.memory_type,
            summary=memory.summary,
            importance=memory.importance,
            emotional_valence=memory.emotional_valence,
            created_at=memory.created_at,
        )

    @staticmethod
    def _message_snapshot(message: NPCMessage) -> MessageSnapshot:
        return MessageSnapshot(
            role=message.role,
            content=message.content,
            initiated_by_npc=message.initiated_by_npc,
            created_at=message.created_at,
        )

    @staticmethod
    def _iso(value: datetime | None) -> str | None:
        return value.isoformat() if value else None


def context_as_trace(context: NPCContext) -> dict[str, object]:
    return {
        "npc_goal": context.npc.current_goal,
        "relationship": context.relationship.dimensions(),
        "memory_ids": [str(memory.id) for memory in context.memories],
        "recent_message_count": len(context.recent_messages),
    }
