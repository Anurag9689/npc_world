"""Exercise Mira dialogue and persistence against the real app and development database."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any, cast
from uuid import UUID, uuid4

import httpx
import uvicorn
from websockets.asyncio.client import ClientConnection, connect

from npc_world_server.main import app
from npc_world_server.npc.repository import MIRA_ID

HOST = "127.0.0.1"
PORT = 8766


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


async def inspect(player_id: UUID) -> dict[str, Any]:
    url = f"http://{HOST}:{PORT}/debug/npcs/{MIRA_ID}/players/{player_id}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return cast(dict[str, Any], response.json())


async def run_smoke_test() -> None:
    config = uvicorn.Config(app, host=HOST, port=PORT, log_level="warning")
    server = uvicorn.Server(config)
    server_task = asyncio.create_task(server.serve())
    await wait_for_server(server, server_task)
    player_id = uuid4()
    socket_url = (
        f"ws://{HOST}:{PORT}/ws/world/main?player_id={player_id}"
        "&display_name=Mira-Smoke"
    )

    try:
        async with connect(socket_url) as connection:
            welcome = await receive_type(connection, "welcome")
            mira = next(npc for npc in welcome["npcs"] if npc["id"] == str(MIRA_ID))
            assert mira["name"] == "Mira"

            await connection.send(json.dumps({"type": "interact", "entity_id": str(MIRA_ID)}))
            greeting = await receive_type(connection, "npc_message")
            assert greeting["npc_name"] == "Mira"

            await connection.send(
                json.dumps(
                    {
                        "type": "npc_talk",
                        "npc_id": str(MIRA_ID),
                        "text": "I want to grow a garden here.",
                    }
                )
            )
            await receive_type(connection, "npc_thinking")
            reply = await receive_type(connection, "npc_message", timeout_seconds=35)
            assert reply["npc_name"] == "Mira"
            assert reply["relationship"]

        state = await inspect(player_id)
        assert state["relationship"]["interaction_count"] == 1
        assert state["memories"]
        assert state["recent_messages"][-1]["role"] == "npc"
        assert state["decision_traces"]
        assert "_fallback_error" not in state["decision_traces"][0]["parsed_output"]
        print("Mira NPC smoke test passed")
    finally:
        server.should_exit = True
        await server_task


if __name__ == "__main__":
    asyncio.run(run_smoke_test())
