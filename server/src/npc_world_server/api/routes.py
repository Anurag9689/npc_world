from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, WebSocket
from pydantic import BaseModel

from npc_world_server import __version__
from npc_world_server.config import get_settings
from npc_world_server.npc.service import NPCService
from npc_world_server.realtime.world_service import WorldService

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
    ai_provider: str


@router.get("/health", response_model=HealthResponse, tags=["operations"])
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        version=__version__,
        environment=settings.environment,
        ai_provider=settings.ai_provider,
    )


@router.websocket("/ws/world/main")
async def world_socket(
    websocket: WebSocket,
    player_id: UUID,
    display_name: Annotated[str, Query(min_length=1, max_length=32)],
) -> None:
    clean_name = display_name.strip()
    if not clean_name:
        await websocket.close(code=1008, reason="Display name cannot be blank")
        return
    service: WorldService = websocket.app.state.world_service
    await service.serve(
        websocket,
        player_id=player_id,
        display_name=clean_name,
    )


@router.get("/debug/npcs/{npc_id}/players/{player_id}", tags=["development"])
async def inspect_npc_player(
    request: Request,
    npc_id: UUID,
    player_id: UUID,
) -> dict[str, object]:
    if get_settings().environment == "production":
        raise HTTPException(status_code=404, detail="Not found")
    service: NPCService = request.app.state.npc_service
    try:
        return await service.inspect(npc_id=npc_id, player_id=player_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
