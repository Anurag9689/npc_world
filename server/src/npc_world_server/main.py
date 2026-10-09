from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from npc_world_server import __version__
from npc_world_server.ai import create_ai_provider
from npc_world_server.api.routes import router
from npc_world_server.config import get_settings
from npc_world_server.db.session import create_engine, create_session_factory
from npc_world_server.db.world_repository import PostgresWorldRepository
from npc_world_server.logging import configure_logging
from npc_world_server.npc.repository import PostgresNPCRepository
from npc_world_server.npc.service import NPCService
from npc_world_server.realtime.world_service import WorldService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    logger = structlog.get_logger(__name__)
    logger.info(
        "server_started",
        environment=settings.environment,
        ai_provider=settings.ai_provider,
    )
    engine = create_engine(settings)
    sessions = create_session_factory(engine)
    npc_service = NPCService(
        PostgresNPCRepository(sessions),
        create_ai_provider(settings),
        settings,
    )
    world_service = WorldService(PostgresWorldRepository(sessions), npc_service, settings)
    app.state.database_engine = engine
    app.state.npc_service = npc_service
    app.state.world_service = world_service
    await world_service.start()
    try:
        yield
    finally:
        try:
            await world_service.stop()
        finally:
            await engine.dispose()
        logger.info("server_stopped")


def create_app() -> FastAPI:
    app = FastAPI(
        title="NPC World Server",
        version=__version__,
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()
