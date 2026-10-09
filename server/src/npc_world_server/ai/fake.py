from __future__ import annotations

import hashlib
import json

from npc_world_server.ai.provider import AIRequest, AIResponse


class FakeAIProvider:
    """Deterministic provider for tests and offline development."""

    async def generate(self, request: AIRequest) -> AIResponse:
        if request.purpose == "npc_dialogue":
            return AIResponse(
                text=json.dumps(
                    {
                        "reply": "That is interesting. Tell me what makes it matter to you.",
                        "memory": {
                            "memory_type": "episodic",
                            "summary": "The player shared something they consider important.",
                            "importance": 0.45,
                            "emotional_valence": 0.1,
                            "details": {},
                        },
                        "relationship_delta": {
                            "familiarity": 0.04,
                            "trust": 0.01,
                        },
                        "intent": "learn_about_player",
                    }
                ),
                model=request.model,
                provider="fake",
            )
        digest = hashlib.sha256(
            f"{request.purpose}\n{request.instructions}\n{request.input}".encode()
        ).hexdigest()[:12]
        return AIResponse(
            text=f"fake-response-{digest}",
            model=request.model,
            provider="fake",
        )
