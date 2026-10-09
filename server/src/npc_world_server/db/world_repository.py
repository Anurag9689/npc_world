from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from npc_world_server.db.models import PlayerCharacter, World, WorldEntity, WorldEvent

MAIN_WORLD_ID = UUID("00000000-0000-0000-0000-000000000001")


@dataclass(frozen=True, slots=True)
class StoredPlayer:
    id: UUID
    display_name: str
    position_x: float
    position_y: float


@dataclass(frozen=True, slots=True)
class StoredEntity:
    id: UUID
    kind: str
    position_x: float
    position_y: float
    properties: dict[str, object]


@dataclass(frozen=True, slots=True)
class StoredWorldEvent:
    event_type: str
    payload: dict[str, object]
    created_at: datetime


class WorldRepository(Protocol):
    async def get_or_create_player(
        self,
        *,
        player_id: UUID,
        display_name: str,
    ) -> StoredPlayer: ...

    async def save_positions(self, players: Iterable[StoredPlayer]) -> None: ...

    async def list_entities(self) -> list[StoredEntity]: ...

    async def list_recent_events(self, *, limit: int = 20) -> list[StoredWorldEvent]: ...


class PostgresWorldRepository:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self._sessions = sessions

    async def get_or_create_player(
        self,
        *,
        player_id: UUID,
        display_name: str,
    ) -> StoredPlayer:
        now = datetime.now(UTC)
        async with self._sessions() as session:
            player = await session.get(PlayerCharacter, player_id)
            if player is None:
                player = PlayerCharacter(
                    id=player_id,
                    world_id=MAIN_WORLD_ID,
                    display_name=display_name,
                    position_x=640.0,
                    position_y=360.0,
                    created_at=now,
                    updated_at=now,
                    last_seen_at=now,
                )
                session.add(player)
            else:
                player.display_name = display_name
                player.last_seen_at = now
                player.updated_at = now
            await session.commit()
            return StoredPlayer(
                id=player.id,
                display_name=player.display_name,
                position_x=player.position_x,
                position_y=player.position_y,
            )

    async def save_positions(self, players: Iterable[StoredPlayer]) -> None:
        player_list = list(players)
        if not player_list:
            return

        now = datetime.now(UTC)
        async with self._sessions() as session:
            for stored in player_list:
                player = await session.get(PlayerCharacter, stored.id)
                if player is None:
                    continue
                player.position_x = stored.position_x
                player.position_y = stored.position_y
                player.display_name = stored.display_name
                player.updated_at = now
                player.last_seen_at = now
            await session.commit()

    async def list_entities(self) -> list[StoredEntity]:
        async with self._sessions() as session:
            result = await session.scalars(
                select(WorldEntity)
                .where(WorldEntity.world_id == MAIN_WORLD_ID)
                .order_by(WorldEntity.kind, WorldEntity.id)
            )
            return [
                StoredEntity(
                    id=entity.id,
                    kind=entity.kind,
                    position_x=entity.position_x,
                    position_y=entity.position_y,
                    properties=dict(entity.properties),
                )
                for entity in result
            ]

    async def list_recent_events(self, *, limit: int = 20) -> list[StoredWorldEvent]:
        async with self._sessions() as session:
            result = await session.scalars(
                select(WorldEvent)
                .where(WorldEvent.world_id == MAIN_WORLD_ID)
                .order_by(WorldEvent.created_at.desc())
                .limit(limit)
            )
            events = [
                StoredWorldEvent(
                    event_type=event.event_type,
                    payload=dict(event.payload),
                    created_at=event.created_at,
                )
                for event in result
            ]
            events.reverse()
            return events


async def get_main_world(
    sessions: async_sessionmaker[AsyncSession],
) -> World | None:
    async with sessions() as session:
        return await session.get(World, MAIN_WORLD_ID)
