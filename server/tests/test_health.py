import httpx
import pytest

from npc_world_server.config import get_settings
from npc_world_server.main import app


@pytest.mark.asyncio
async def test_health_endpoint() -> None:
    settings = get_settings()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "version": "0.1.0",
        "environment": settings.environment,
        "ai_provider": settings.ai_provider,
    }
