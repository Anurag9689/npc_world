"""Exercise two realtime clients against the actual app and development database."""

from __future__ import annotations

import asyncio
import json
import time
from contextlib import AsyncExitStack
from typing import Any, cast
from uuid import uuid4

import uvicorn
from websockets.asyncio.client import ClientConnection, connect

from npc_world_server.main import app

HOST = "127.0.0.1"
PORT = 8765


async def receive_type(
    connection: ClientConnection,
    expected_type: str,
    *,
    timeout_seconds: float = 5,
) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        raw = await asyncio.wait_for(connection.recv(), timeout=remaining)
        payload = cast(dict[str, Any], json.loads(raw))
        if payload.get("type") == expected_type:
            return payload
    raise TimeoutError(f"Did not receive message type {expected_type!r}")


async def wait_for_server(server: uvicorn.Server, task: asyncio.Task[None]) -> None:
    for _ in range(100):
        if server.started:
            return
        if task.done():
            await task
            raise RuntimeError("Server stopped during startup")
        await asyncio.sleep(0.05)
    raise TimeoutError("Server did not start")


async def run_smoke_test() -> None:
    config = uvicorn.Config(app, host=HOST, port=PORT, log_level="warning")
    server = uvicorn.Server(config)
    server_task = asyncio.create_task(server.serve())
    await wait_for_server(server, server_task)

    first_id = uuid4()
    second_id = uuid4()
    first_url = f"ws://{HOST}:{PORT}/ws/world/main?player_id={first_id}&display_name=Smoke-A"
    second_url = f"ws://{HOST}:{PORT}/ws/world/main?player_id={second_id}&display_name=Smoke-B"

    try:
        async with connect(first_url) as first, connect(second_url) as second:
            first_welcome = await receive_type(first, "welcome")
            await receive_type(second, "welcome")
            assert first_welcome["history"]
            start_x = next(
                player["x"] for player in first_welcome["players"] if player["id"] == str(first_id)
            )

            await first.send(
                json.dumps({"type": "move", "sequence": 1, "direction": {"x": 1, "y": 0}})
            )
            moved_x = start_x
            while moved_x <= start_x + 5:
                state = await receive_type(first, "state")
                moved_x = next(
                    player["x"] for player in state["players"] if player["id"] == str(first_id)
                )
            await first.send(
                json.dumps({"type": "move", "sequence": 2, "direction": {"x": 0, "y": 0}})
            )

            await first.send(json.dumps({"type": "chat", "text": "Hello nearby"}))
            first_chat = await receive_type(first, "chat")
            second_chat = await receive_type(second, "chat")
            assert first_chat["text"] == "Hello nearby"
            assert second_chat["sender_id"] == str(first_id)

            await first.send(
                json.dumps(
                    {
                        "type": "interact",
                        "entity_id": "00000000-0000-0000-0000-000000000101",
                    }
                )
            )
            interaction = await receive_type(first, "interaction")
            assert interaction["text"] == "Welcome to First Light"

        await asyncio.sleep(0.2)
        async with connect(first_url) as reconnected:
            welcome = await receive_type(reconnected, "welcome")
            persisted_x = next(
                player["x"] for player in welcome["players"] if player["id"] == str(first_id)
            )
            assert persisted_x > start_x + 5

        async with AsyncExitStack() as stack:
            load_clients: list[ClientConnection] = []
            last_welcome: dict[str, Any] = {}
            for index in range(10):
                load_id = uuid4()
                load_url = (
                    f"ws://{HOST}:{PORT}/ws/world/main?player_id={load_id}"
                    f"&display_name=Load-{index + 1}"
                )
                connection = await stack.enter_async_context(connect(load_url))
                load_clients.append(connection)
                last_welcome = await receive_type(connection, "welcome")
            assert len(load_clients) == 10
            assert len(last_welcome["players"]) == 10

        print("multiplayer smoke test passed")
    finally:
        server.should_exit = True
        await server_task


if __name__ == "__main__":
    asyncio.run(run_smoke_test())
