from __future__ import annotations

import asyncio
import json
import math
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

import structlog
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from npc_world_server.ai import AIProvider, AIRequest
from npc_world_server.config import Settings
from npc_world_server.npc.repository import (
    MIRA_ID,
    NPCContext,
    NPCRepository,
    NPCSnapshot,
    RelationshipSnapshot,
    context_as_trace,
)
from npc_world_server.realtime.simulation import PlayerState

logger = structlog.get_logger(__name__)


class MemoryProposal(BaseModel):
    memory_type: str = Field(default="episodic", max_length=30)
    summary: str = Field(min_length=1, max_length=500)
    importance: float = Field(default=0.5, ge=0, le=1)
    emotional_valence: float = Field(default=0, ge=-1, le=1)
    details: dict[str, object] = Field(default_factory=dict)


class RelationshipDelta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    familiarity: float = Field(default=0, ge=-0.1, le=0.1)
    trust: float = Field(default=0, ge=-0.1, le=0.1)
    affection: float = Field(default=0, ge=-0.1, le=0.1)
    respect: float = Field(default=0, ge=-0.1, le=0.1)
    fear: float = Field(default=0, ge=-0.1, le=0.1)
    obligation: float = Field(default=0, ge=-0.1, le=0.1)
    grievance: float = Field(default=0, ge=-0.1, le=0.1)


class DialogueDecision(BaseModel):
    reply: str = Field(min_length=1, max_length=700)
    memory: MemoryProposal | None = None
    relationship_delta: RelationshipDelta = Field(default_factory=RelationshipDelta)
    intent: str = Field(default="continue_conversation", max_length=80)

    @field_validator("memory", mode="before")
    @classmethod
    def normalize_memory(cls, value: object) -> object:
        if isinstance(value, str) and value.strip():
            return {
                "memory_type": "episodic",
                "summary": value.strip(),
                "importance": 0.5,
                "emotional_valence": 0.0,
                "details": {},
            }
        if isinstance(value, dict):
            normalized = dict(value)
            if "summary" not in normalized and isinstance(normalized.get("content"), str):
                normalized["summary"] = normalized.pop("content")
            if "summary" not in normalized:
                fact = next(
                    (
                        (str(key), item)
                        for key, item in normalized.items()
                        if isinstance(item, str) and item.strip()
                    ),
                    None,
                )
                if fact is not None:
                    normalized["memory_type"] = normalized.get("memory_type", fact[0])
                    normalized["summary"] = fact[1]
            if "memory_type" not in normalized:
                normalized["memory_type"] = normalized.pop("topic", "episodic")
            return normalized
        return value

    @field_validator("intent", mode="before")
    @classmethod
    def normalize_intent(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()[:80] or "continue_conversation"
        return value


@dataclass(frozen=True, slots=True)
class NPCReply:
    npc_id: UUID
    npc_name: str
    text: str
    initiated_by_npc: bool
    relationship: RelationshipSnapshot

    def payload(self) -> dict[str, object]:
        return {
            "type": "npc_message",
            "npc_id": str(self.npc_id),
            "npc_name": self.npc_name,
            "text": self.text,
            "initiated_by_npc": self.initiated_by_npc,
            "relationship": self.relationship.dimensions(),
        }


class NPCService:
    def __init__(
        self,
        repository: NPCRepository,
        ai_provider: AIProvider,
        settings: Settings,
    ) -> None:
        self._repository = repository
        self._ai = ai_provider
        self._model = settings.ai_default_model
        self._interaction_radius_squared = settings.npc_interaction_radius**2
        self._proactive_radius_squared = settings.npc_proactive_radius**2
        self._proactive_cooldown = timedelta(seconds=settings.npc_proactive_cooldown_seconds)
        self._locks: dict[tuple[UUID, UUID], asyncio.Lock] = {}
        self._recent_proactive_checks: dict[tuple[UUID, UUID], float] = {}

    async def list_npcs(self) -> list[NPCSnapshot]:
        return await self._repository.list_npcs()

    async def talk(
        self,
        *,
        npc_id: UUID,
        player: PlayerState,
        text: str,
    ) -> NPCReply:
        lock = self._locks.setdefault((npc_id, player.id), asyncio.Lock())
        async with lock:
            context = await self._repository.load_context(npc_id=npc_id, player_id=player.id)
            self._require_nearby(context.npc, player, self._interaction_radius_squared)
            instructions, prompt = self._dialogue_prompt(context, player.display_name, text)
            request = AIRequest(
                purpose="npc_dialogue",
                instructions=instructions,
                input=prompt,
                model=self._model,
                metadata={"npc_id": str(npc_id), "player_id": str(player.id)},
            )
            started = time.monotonic()
            raw_output = ""
            fallback_error_type: str | None = None
            try:
                response = await self._ai.generate(request)
                raw_output = response.text
                decision = self._parse_decision(raw_output)
            except Exception as exc:
                logger.exception(
                    "npc_dialogue_failed", npc_id=str(npc_id), player_id=str(player.id)
                )
                fallback_error_type = type(exc).__name__
                if not raw_output:
                    raw_output = f"provider_error:{fallback_error_type}"
                decision = self._fallback_decision(text)
            latency_ms = round((time.monotonic() - started) * 1000)
            parsed_output = decision.model_dump(mode="json")
            if fallback_error_type is not None:
                parsed_output["_fallback_error"] = fallback_error_type
            relationship = await self._repository.record_exchange(
                npc_id=npc_id,
                player_id=player.id,
                player_text=text,
                npc_reply=decision.reply,
                memory=(
                    decision.memory.model_dump(mode="json") if decision.memory is not None else None
                ),
                relationship_delta={
                    key: value
                    for key, value in decision.relationship_delta.model_dump().items()
                    if value != 0
                },
                model=self._model,
                trace_context=context_as_trace(context),
                raw_output=raw_output,
                parsed_output=parsed_output,
                latency_ms=latency_ms,
            )
            logger.info(
                "npc_dialogue_completed",
                npc_id=str(npc_id),
                player_id=str(player.id),
                latency_ms=latency_ms,
                intent=decision.intent,
            )
            return NPCReply(
                npc_id=npc_id,
                npc_name=context.npc.name,
                text=decision.reply,
                initiated_by_npc=False,
                relationship=relationship,
            )

    async def begin_interaction(
        self,
        *,
        npc_id: UUID,
        player: PlayerState,
    ) -> NPCReply:
        context = await self._repository.load_context(npc_id=npc_id, player_id=player.id)
        self._require_nearby(context.npc, player, self._interaction_radius_squared)
        if context.relationship.grievance >= 0.35 and context.relationship.trust < 0.35:
            text = (
                f"I remember our history, {player.display_name}. "
                "I'll listen, but I need you to speak plainly."
            )
        elif context.relationship.trust >= 0.6 or context.relationship.affection >= 0.5:
            text = (
                f"I'm glad you're here, {player.display_name}. "
                "There are things in the garden I only want to show someone I trust."
            )
        elif context.memories:
            text = f"Hello again, {player.display_name}. I remember {context.memories[0].summary}"
        elif context.relationship.interaction_count:
            text = f"Good to see you again, {player.display_name}. What have you discovered?"
        else:
            text = (
                f"Hello, {player.display_name}. I'm Mira. I study how living things respond "
                "to this world. What brought you here?"
            )
        return NPCReply(
            npc_id=npc_id,
            npc_name=context.npc.name,
            text=text,
            initiated_by_npc=False,
            relationship=context.relationship,
        )

    async def maybe_proactive(self, player: PlayerState) -> NPCReply | None:
        key = (MIRA_ID, player.id)
        now_monotonic = time.monotonic()
        if now_monotonic - self._recent_proactive_checks.get(key, 0) < 10:
            return None
        self._recent_proactive_checks[key] = now_monotonic

        lock = self._locks.setdefault(key, asyncio.Lock())
        if lock.locked():
            return None
        async with lock:
            context = await self._repository.load_context(npc_id=MIRA_ID, player_id=player.id)
            if not self._is_nearby(context.npc, player, self._proactive_radius_squared):
                return None
            now = datetime.now(UTC)
            if (
                context.relationship.last_proactive_at is not None
                and now - context.relationship.last_proactive_at < self._proactive_cooldown
            ):
                return None

            if context.memories:
                message = (
                    f"{player.display_name}, I was hoping I'd see you. "
                    f"I remember {context.memories[0].summary}"
                )
            elif context.relationship.interaction_count:
                message = (
                    f"Good to see you, {player.display_name}. "
                    "Have you noticed anything unusual in First Light?"
                )
            else:
                message = (
                    f"Hey, {player.display_name}—I don't think we've met. I'm Mira. "
                    "What brought you to First Light?"
                )
            await self._repository.record_proactive_message(
                npc_id=MIRA_ID,
                player_id=player.id,
                message=message,
            )
            refreshed = await self._repository.load_context(npc_id=MIRA_ID, player_id=player.id)
            return NPCReply(
                npc_id=MIRA_ID,
                npc_name=context.npc.name,
                text=message,
                initiated_by_npc=True,
                relationship=refreshed.relationship,
            )

    async def inspect(self, *, npc_id: UUID, player_id: UUID) -> dict[str, object]:
        return await self._repository.inspect(npc_id=npc_id, player_id=player_id)

    @staticmethod
    def _dialogue_prompt(
        context: NPCContext,
        player_name: str,
        player_text: str,
    ) -> tuple[str, str]:
        instructions = (
            "You are Mira, a botanist who physically lives in the persistent world First Light. "
            "Never call yourself an AI or assistant. Be warm, curious, observant, and cautious. "
            "Do not invent memories, actions, objects, or knowledge absent from the supplied "
            "context. "
            "You may disagree, ask questions, or refuse. Keep the spoken reply under 90 words. "
            "Return only one JSON object with keys: reply, memory, relationship_delta, intent. "
            "memory is null unless the player's statement contains a durable fact, promise, help, "
            "betrayal, preference, or personal goal. Relationship deltas must each be between -0.1 "
            "and 0.1."
        )
        prompt_context = {
            "mira": {
                "biography": context.npc.biography,
                "personality": context.npc.personality,
                "values": context.npc.values,
                "current_goal": context.npc.current_goal,
            },
            "player": player_name,
            "relationship": context.relationship.dimensions(),
            "memories": [
                {
                    "type": memory.memory_type,
                    "summary": memory.summary,
                    "importance": memory.importance,
                }
                for memory in context.memories
            ],
            "recent_conversation": [
                {"role": message.role, "content": message.content}
                for message in context.recent_messages
            ],
            "player_says": player_text,
        }
        return instructions, json.dumps(prompt_context, ensure_ascii=False)

    @staticmethod
    def _parse_decision(raw_output: str) -> DialogueDecision:
        text = raw_output.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            text = "\n".join(lines[1:-1]).strip()
        try:
            return DialogueDecision.model_validate_json(text)
        except ValidationError:
            start = text.find("{")
            end = text.rfind("}")
            if start >= 0 and end > start:
                return DialogueDecision.model_validate_json(text[start : end + 1])
            raise

    @staticmethod
    def _fallback_decision(player_text: str) -> DialogueDecision:
        summary = player_text.strip().replace("\n", " ")[:180]
        return DialogueDecision(
            reply="I want to understand that properly. Could you tell me a little more?",
            memory=MemoryProposal(
                memory_type="episodic",
                summary=f"The player said: {summary}",
                importance=0.3,
                emotional_valence=0,
            ),
            relationship_delta=RelationshipDelta(familiarity=0.02),
            intent="clarify_after_fallback",
        )

    @classmethod
    def _require_nearby(
        cls,
        npc: NPCSnapshot,
        player: PlayerState,
        radius_squared: float,
    ) -> None:
        if not cls._is_nearby(npc, player, radius_squared):
            raise PermissionError("Move closer to Mira")

    @staticmethod
    def _is_nearby(
        npc: NPCSnapshot,
        player: PlayerState,
        radius_squared: float,
    ) -> bool:
        return (
            math.dist((npc.position_x, npc.position_y), (player.x, player.y)) ** 2 <= radius_squared
        )
