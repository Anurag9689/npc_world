import sys
from types import SimpleNamespace

import pytest

from npc_world_server.ai import AIRequest, create_ai_provider
from npc_world_server.ai.litellm_provider import LiteLLMProvider
from npc_world_server.config import Settings


@pytest.mark.asyncio
async def test_fake_provider_is_deterministic() -> None:
    settings = Settings(_env_file=None, ai_provider="fake")
    provider = create_ai_provider(settings)
    request = AIRequest(
        purpose="test",
        instructions="Stay in character.",
        input="Hello, Mira.",
        model=settings.ai_default_model,
    )

    first = await provider.generate(request)
    second = await provider.generate(request)

    assert first == second
    assert first.provider == "fake"
    assert first.text.startswith("fake-response-")


def test_litellm_provider_requires_secret() -> None:
    with pytest.raises(ValueError, match="BEDROCK_MANTLE_API_KEY"):
        Settings(_env_file=None, ai_provider="litellm")


@pytest.mark.asyncio
async def test_litellm_adapter_uses_responses_api(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    async def fake_responses(**kwargs: object) -> SimpleNamespace:
        captured.update(kwargs)
        return SimpleNamespace(output_text="Hello from Mira")

    monkeypatch.setitem(sys.modules, "litellm", SimpleNamespace(aresponses=fake_responses))
    monkeypatch.setenv("BEDROCK_MANTLE_API_KEY", "test-key")
    provider = LiteLLMProvider(
        api_key="test-key",
        timeout_seconds=5,
        api_base="https://bedrock-mantle.us-east-1.api.aws",
    )
    request = AIRequest(
        purpose="dialogue",
        instructions="Speak as Mira.",
        input="Hello.",
        model="bedrock_mantle/global.anthropic.claude-sonnet-4-6",
    )

    response = await provider.generate(request)

    assert response.text == "Hello from Mira"
    assert response.provider == "litellm"
    assert captured == {
        "model": request.model,
        "instructions": request.instructions,
        "input": request.input,
        "timeout": 5,
    }


@pytest.mark.asyncio
async def test_litellm_adapter_routes_claude_to_messages_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    async def fake_completion(**kwargs: object) -> SimpleNamespace:
        captured.update(kwargs)
        message = SimpleNamespace(content='{"reply":"Hello"}')
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setitem(sys.modules, "litellm", SimpleNamespace(acompletion=fake_completion))
    provider = LiteLLMProvider(
        api_key="test-key",
        timeout_seconds=5,
        api_base="https://bedrock-mantle.us-east-1.api.aws",
    )
    request = AIRequest(
        purpose="dialogue",
        instructions="Speak as Mira.",
        input="Hello.",
        model="bedrock_mantle/anthropic.claude-sonnet-5",
    )

    response = await provider.generate(request)

    assert response.text == '{"reply":"Hello"}'
    assert captured == {
        "model": "anthropic/anthropic.claude-sonnet-5",
        "api_base": "https://bedrock-mantle.us-east-1.api.aws/anthropic",
        "api_key": "test-key",
        "messages": [
            {"role": "system", "content": "Speak as Mira."},
            {"role": "user", "content": "Hello."},
        ],
        "max_tokens": 800,
        "timeout": 5,
    }


@pytest.mark.asyncio
async def test_litellm_adapter_routes_glm_to_chat_completions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    async def fake_completion(**kwargs: object) -> SimpleNamespace:
        captured.update(kwargs)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="Hello from Mira"))]
        )

    monkeypatch.setitem(sys.modules, "litellm", SimpleNamespace(acompletion=fake_completion))
    provider = LiteLLMProvider(
        api_key="test-key",
        timeout_seconds=5,
        api_base="https://bedrock-mantle.us-east-1.api.aws",
    )
    request = AIRequest(
        purpose="dialogue",
        instructions="Speak as Mira.",
        input="Hello.",
        model="bedrock_mantle/zai.glm-5",
    )

    response = await provider.generate(request)

    assert response.text == "Hello from Mira"
    assert captured == {
        "model": request.model,
        "api_key": "test-key",
        "messages": [
            {"role": "system", "content": "Speak as Mira."},
            {"role": "user", "content": "Hello."},
        ],
        "max_tokens": 800,
        "response_format": {"type": "json_object"},
        "timeout": 5,
    }
