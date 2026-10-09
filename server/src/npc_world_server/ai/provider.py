from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class AIRequest:
    purpose: str
    instructions: str
    input: str
    model: str
    response_schema: dict[str, Any] | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AIResponse:
    text: str
    model: str
    provider: str
    raw: Any = field(default=None, repr=False)


class AIProvider(Protocol):
    async def generate(self, request: AIRequest) -> AIResponse:
        """Generate a response without exposing provider details to game systems."""
        ...
