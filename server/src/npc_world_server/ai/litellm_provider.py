from __future__ import annotations

import asyncio
import os
from collections.abc import Awaitable, Callable
from typing import Any

from npc_world_server.ai.provider import AIRequest, AIResponse


class LiteLLMProvider:
    """Server-only adapter for LiteLLM's Responses API."""

    def __init__(self, *, api_key: str, timeout_seconds: float, api_base: str) -> None:
        self._api_key = api_key
        self._timeout_seconds = timeout_seconds
        self._api_base = api_base.rstrip("/")

    async def generate(self, request: AIRequest) -> AIResponse:
        try:
            import litellm
        except ImportError as exc:
            raise RuntimeError("LiteLLM provider requires the optional 'ai' dependency") from exc

        # LiteLLM's Bedrock Mantle integration reads this server-side variable.
        os.environ["BEDROCK_MANTLE_API_KEY"] = self._api_key
        if request.model.startswith("bedrock_mantle/anthropic."):
            return await self._generate_anthropic_messages(litellm, request)
        if request.model.startswith("bedrock_mantle/zai."):
            return await self._generate_chat_completion(litellm, request)

        call: Callable[..., Awaitable[Any]] = litellm.aresponses
        raw = await asyncio.wait_for(
            call(
                model=request.model,
                instructions=request.instructions,
                input=request.input,
                timeout=self._timeout_seconds,
            ),
            timeout=self._timeout_seconds + 1,
        )
        text = _extract_output_text(raw)
        return AIResponse(text=text, model=request.model, provider="litellm", raw=raw)

    async def _generate_chat_completion(self, litellm: Any, request: AIRequest) -> AIResponse:
        """Route OpenAI-compatible chat models through Chat Completions."""
        call: Callable[..., Awaitable[Any]] = litellm.acompletion
        raw = await asyncio.wait_for(
            call(
                model=request.model,
                api_key=self._api_key,
                messages=[
                    {"role": "system", "content": request.instructions},
                    {"role": "user", "content": request.input},
                ],
                max_tokens=800,
                response_format={"type": "json_object"},
                timeout=self._timeout_seconds,
            ),
            timeout=self._timeout_seconds + 1,
        )
        text = _extract_chat_text(raw)
        return AIResponse(text=text, model=request.model, provider="litellm", raw=raw)

    async def _generate_anthropic_messages(self, litellm: Any, request: AIRequest) -> AIResponse:
        """Route Claude through Bedrock Mantle's Anthropic-native Messages API."""
        model_id = request.model.removeprefix("bedrock_mantle/")
        call: Callable[..., Awaitable[Any]] = litellm.acompletion
        raw = await asyncio.wait_for(
            call(
                model=f"anthropic/{model_id}",
                api_base=f"{self._api_base}/anthropic",
                api_key=self._api_key,
                messages=[
                    {"role": "system", "content": request.instructions},
                    {"role": "user", "content": request.input},
                ],
                max_tokens=800,
                timeout=self._timeout_seconds,
            ),
            timeout=self._timeout_seconds + 1,
        )
        text = _extract_chat_text(raw)
        return AIResponse(text=text, model=request.model, provider="litellm", raw=raw)


def _extract_output_text(response: Any) -> str:
    output_text = getattr(response, "output_text", None)
    if isinstance(output_text, str):
        return output_text

    if isinstance(response, dict):
        dict_output = response.get("output_text")
        if isinstance(dict_output, str):
            return dict_output

    raise RuntimeError("LiteLLM response did not contain output_text")


def _extract_chat_text(response: Any) -> str:
    choices = getattr(response, "choices", None)
    if choices:
        content = getattr(getattr(choices[0], "message", None), "content", None)
        if isinstance(content, str):
            return content

    if isinstance(response, dict):
        dict_choices = response.get("choices")
        if isinstance(dict_choices, list) and dict_choices:
            message = dict_choices[0].get("message", {})
            content = message.get("content")
            if isinstance(content, str):
                return content

    raise RuntimeError("LiteLLM chat response did not contain message text")
