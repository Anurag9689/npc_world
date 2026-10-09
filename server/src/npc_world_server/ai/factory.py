from __future__ import annotations

from npc_world_server.ai.fake import FakeAIProvider
from npc_world_server.ai.litellm_provider import LiteLLMProvider
from npc_world_server.ai.provider import AIProvider
from npc_world_server.config import Settings


def create_ai_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider == "fake":
        return FakeAIProvider()

    if settings.bedrock_mantle_api_key is None:
        raise ValueError("BEDROCK_MANTLE_API_KEY is required for LiteLLM")

    return LiteLLMProvider(
        api_key=settings.bedrock_mantle_api_key.get_secret_value(),
        timeout_seconds=settings.ai_timeout_seconds,
        api_base=settings.bedrock_mantle_api_base,
    )
