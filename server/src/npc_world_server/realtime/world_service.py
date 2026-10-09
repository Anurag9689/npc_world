from __future__ import annotations

import asyncio
import contextlib
import json
import time
from dataclasses import dataclass, field
from uuid import UUID

import structlog
from fastapi import WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from npc_world_server.config import Settings
from npc_world_server.db.world_repository import StoredPlayer, WorldRepository
from npc_world_server.npc.service import NPCService
from npc_world_server.realtime.protocol import (
    ChatMessage,
    InteractMessage,
    MoveMessage,
    NPCTalkMessage,
    client_message_adapter,
)
from npc_world_server.realtime.simulation import PlayerState

logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class Connection:
    websocket: WebSocket
    player: PlayerState
    send_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def send(self, payload: dict[str, object]) -> None:
        async with self.send_lock:
            await self.websocket.send_json(payload)


class WorldService:
    WORLD_WIDTH = 1920.0
    WORLD_HEIGHT = 1080.0

    def __init__(
        self,
        repository: WorldRepository,
        npc_service: NPCService,
        settings: Settings,
    ) -> None:
        self._repository = repository
        self._npc_service = npc_service
        self._tick_rate = settings.world_tick_rate
        self._broadcast_rate = min(settings.world_broadcast_rate, settings.world_tick_rate)
        self._speed = settings.player_speed
        self._chat_radius_squared = settings.proximity_chat_radius**2
        self._save_interval = settings.position_save_interval_seconds
        self._connections: dict[UUID, Connection] = {}
        self._connections_lock = asyncio.Lock()
        self._tick_task: asyncio.Task[None] | None = None
        self._proactive_tasks: dict[UUID, asyncio.Task[None]] = {}
        self._npc_talk_tasks: dict[UUID, asyncio.Task[None]] = {}
        self._running = False

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._tick_task = asyncio.create_task(self._tick_loop(), name="world-tick")

    async def stop(self) -> None:
        self._running = False
        if self._tick_task is not None:
            self._tick_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._tick_task
            self._tick_task = None
        tasks = [*self._proactive_tasks.values(), *self._npc_talk_tasks.values()]
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._proactive_tasks.clear()
        self._npc_talk_tasks.clear()
        await self._persist_positions()

    async def serve(
        self,
        websocket: WebSocket,
        *,
        player_id: UUID,
        display_name: str,
    ) -> None:
        stored = await self._repository.get_or_create_player(
            player_id=player_id,
            display_name=display_name,
        )
        player = PlayerState(
            id=stored.id,
            display_name=stored.display_name,
            x=stored.position_x,
            y=stored.position_y,
        )
        connection = Connection(websocket=websocket, player=player)
        await websocket.accept()

        previous: Connection | None
        async with self._connections_lock:
            previous = self._connections.get(player_id)
            self._connections[player_id] = connection
            snapshot = [item.player.to_payload() for item in self._connections.values()]

        if previous is not None:
            logger.warning("duplicate_player_connection", player_id=str(player_id))
            with contextlib.suppress(RuntimeError):
                await previous.websocket.close(code=4001, reason="Connected from another client")

        entities = await self._repository.list_entities()
        history = await self._repository.list_recent_events()
        npcs = await self._npc_service.list_npcs()
        await connection.send(
            {
                "type": "welcome",
                "player_id": str(player.id),
                "world": {
                    "slug": "main",
                    "name": "First Light",
                    "width": self.WORLD_WIDTH,
                    "height": self.WORLD_HEIGHT,
                },
                "players": snapshot,
                "entities": [
                    {
                        "id": str(entity.id),
                        "kind": entity.kind,
                        "x": entity.position_x,
                        "y": entity.position_y,
                        "properties": entity.properties,
                    }
                    for entity in entities
                ],
                "history": [
                    {
                        "event_type": event.event_type,
                        "payload": event.payload,
                        "created_at": event.created_at.isoformat(),
                    }
                    for event in history
                ],
                "npcs": [npc.public_payload() for npc in npcs],
            }
        )
        await self._broadcast(
            {"type": "presence", "event": "joined", "player": player.to_payload()},
            exclude={player.id},
        )
        logger.info("player_connected", player_id=str(player.id), display_name=player.display_name)

        try:
            while True:
                raw = await websocket.receive_text()
                await self._handle_message(connection, raw)
        except WebSocketDisconnect:
            pass
        finally:
            await self._disconnect(connection)

    async def _handle_message(self, connection: Connection, raw: str) -> None:
        try:
            payload = json.loads(raw)
            message = client_message_adapter.validate_python(payload)
        except (json.JSONDecodeError, ValidationError):
            await connection.send(
                {"type": "error", "code": "invalid_message", "message": "Invalid message"}
            )
            return

        if isinstance(message, MoveMessage):
            connection.player.set_input(
                sequence=message.sequence,
                x=message.direction.x,
                y=message.direction.y,
            )
            return

        if isinstance(message, ChatMessage):
            await self._send_proximity_chat(connection, message.text.strip())
            return

        if isinstance(message, InteractMessage):
            await self._interact(connection, message.entity_id)
            return

        if isinstance(message, NPCTalkMessage):
            self._schedule_npc_talk(connection, message)

    async def _interact(self, connection: Connection, entity_id: UUID) -> None:
        entities = await self._repository.list_entities()
        entity = next((item for item in entities if item.id == entity_id), None)
        if entity is not None:
            distance_squared = (connection.player.x - entity.position_x) ** 2 + (
                connection.player.y - entity.position_y
            ) ** 2
            if distance_squared > 100**2:
                await connection.send(
                    {"type": "error", "code": "too_far", "message": "Move closer to interact"}
                )
                return
            text = str(entity.properties.get("text", "Nothing happens."))
            await connection.send(
                {
                    "type": "interaction",
                    "entity_id": str(entity.id),
                    "kind": entity.kind,
                    "text": text,
                }
            )
            return

        try:
            reply = await self._npc_service.begin_interaction(
                npc_id=entity_id,
                player=connection.player,
            )
        except LookupError:
            await connection.send(
                {"type": "error", "code": "unknown_entity", "message": "That object is gone"}
            )
            return
        except PermissionError as exc:
            await connection.send({"type": "error", "code": "too_far", "message": str(exc)})
            return
        await connection.send(reply.payload())

    def _schedule_npc_talk(self, connection: Connection, message: NPCTalkMessage) -> None:
        existing = self._npc_talk_tasks.get(connection.player.id)
        if existing is not None and not existing.done():
            busy_task = asyncio.create_task(
                connection.send(
                    {"type": "error", "code": "npc_busy", "message": "Mira is still thinking"}
                )
            )
            busy_task.add_done_callback(lambda completed: completed.exception())
            return
        task = asyncio.create_task(
            self._process_npc_talk(connection, message),
            name=f"npc-talk-{connection.player.id}",
        )
        self._npc_talk_tasks[connection.player.id] = task
        player_id = connection.player.id

        def clear_talk_task(completed: asyncio.Task[None]) -> None:
            if self._npc_talk_tasks.get(player_id) is completed:
                self._npc_talk_tasks.pop(player_id, None)
            if not completed.cancelled() and (error := completed.exception()) is not None:
                logger.error(
                    "npc_talk_task_failed",
                    player_id=str(player_id),
                    error_type=type(error).__name__,
                )

        task.add_done_callback(clear_talk_task)

    async def _process_npc_talk(
        self,
        connection: Connection,
        message: NPCTalkMessage,
    ) -> None:
        await connection.send(
            {"type": "npc_thinking", "npc_id": str(message.npc_id), "npc_name": "Mira"}
        )
        try:
            reply = await self._npc_service.talk(
                npc_id=message.npc_id,
                player=connection.player,
                text=message.text.strip(),
            )
        except (LookupError, PermissionError) as exc:
            await connection.send({"type": "error", "code": "npc_unavailable", "message": str(exc)})
            return
        await connection.send(reply.payload())

    async def _send_proximity_chat(self, sender: Connection, text: str) -> None:
        if not text:
            return
        payload: dict[str, object] = {
            "type": "chat",
            "sender_id": str(sender.player.id),
            "display_name": sender.player.display_name,
            "text": text,
        }
        async with self._connections_lock:
            recipients = [
                connection
                for connection in self._connections.values()
                if sender.player.distance_squared_to(connection.player) <= self._chat_radius_squared
            ]
        await self._send_many(recipients, payload)

    async def _disconnect(self, connection: Connection) -> None:
        removed = False
        async with self._connections_lock:
            current = self._connections.get(connection.player.id)
            if current is connection:
                del self._connections[connection.player.id]
                removed = True
        if not removed:
            return

        for tasks in (self._proactive_tasks, self._npc_talk_tasks):
            task = tasks.pop(connection.player.id, None)
            if task is not None:
                task.cancel()
        connection.player.input_x = 0
        connection.player.input_y = 0
        await self._repository.save_positions([self._stored_player(connection.player)])
        await self._broadcast(
            {"type": "presence", "event": "left", "player_id": str(connection.player.id)}
        )
        logger.info("player_disconnected", player_id=str(connection.player.id))

    async def _tick_loop(self) -> None:
        tick_interval = 1 / self._tick_rate
        broadcast_every = max(1, self._tick_rate // self._broadcast_rate)
        last_tick = time.monotonic()
        last_save = last_tick
        tick_number = 0
        while self._running:
            started = time.monotonic()
            delta = min(started - last_tick, 0.25)
            last_tick = started

            async with self._connections_lock:
                connections = list(self._connections.values())
                for connection in connections:
                    connection.player.advance(
                        delta_seconds=delta,
                        speed=self._speed,
                        world_width=self.WORLD_WIDTH,
                        world_height=self.WORLD_HEIGHT,
                    )
                snapshot = [connection.player.to_payload() for connection in connections]

            tick_number += 1
            if connections and tick_number % broadcast_every == 0:
                await self._send_many(
                    connections,
                    {"type": "state", "server_time": time.time(), "players": snapshot},
                )
            if started - last_save >= self._save_interval:
                await self._persist_positions()
                last_save = started

            if connections and tick_number % (self._tick_rate * 5) == 0:
                for connection in connections:
                    self._schedule_proactive(connection)

            elapsed = time.monotonic() - started
            await asyncio.sleep(max(0, tick_interval - elapsed))

    def _schedule_proactive(self, connection: Connection) -> None:
        existing = self._proactive_tasks.get(connection.player.id)
        if existing is not None and not existing.done():
            return
        task = asyncio.create_task(
            self._process_proactive(connection),
            name=f"npc-proactive-{connection.player.id}",
        )
        self._proactive_tasks[connection.player.id] = task
        player_id = connection.player.id

        def clear_proactive_task(completed: asyncio.Task[None]) -> None:
            if self._proactive_tasks.get(player_id) is completed:
                self._proactive_tasks.pop(player_id, None)

        task.add_done_callback(clear_proactive_task)

    async def _process_proactive(self, connection: Connection) -> None:
        try:
            reply = await self._npc_service.maybe_proactive(connection.player)
        except Exception:
            logger.exception("npc_proactive_failed", player_id=str(connection.player.id))
            return
        if reply is None:
            return
        async with self._connections_lock:
            still_connected = self._connections.get(connection.player.id) is connection
        if still_connected:
            await connection.send(reply.payload())

    async def _persist_positions(self) -> None:
        async with self._connections_lock:
            players = [
                self._stored_player(connection.player) for connection in self._connections.values()
            ]
        await self._repository.save_positions(players)

    @staticmethod
    def _stored_player(player: PlayerState) -> StoredPlayer:
        return StoredPlayer(
            id=player.id,
            display_name=player.display_name,
            position_x=player.x,
            position_y=player.y,
        )

    async def _broadcast(
        self,
        payload: dict[str, object],
        *,
        exclude: set[UUID] | None = None,
    ) -> None:
        excluded = exclude or set()
        async with self._connections_lock:
            recipients = [
                connection
                for player_id, connection in self._connections.items()
                if player_id not in excluded
            ]
        await self._send_many(recipients, payload)

    @staticmethod
    async def _send_many(
        recipients: list[Connection],
        payload: dict[str, object],
    ) -> None:
        if recipients:
            await asyncio.gather(
                *(connection.send(payload) for connection in recipients),
                return_exceptions=True,
            )
