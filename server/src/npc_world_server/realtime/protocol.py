from __future__ import annotations

from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, TypeAdapter


class Direction(BaseModel):
    x: float = Field(ge=-1, le=1)
    y: float = Field(ge=-1, le=1)


class MoveMessage(BaseModel):
    type: Literal["move"]
    sequence: int = Field(ge=0)
    direction: Direction


class ChatMessage(BaseModel):
    type: Literal["chat"]
    text: str = Field(min_length=1, max_length=300)


class InteractMessage(BaseModel):
    type: Literal["interact"]
    entity_id: UUID


class NPCTalkMessage(BaseModel):
    type: Literal["npc_talk"]
    npc_id: UUID
    text: str = Field(min_length=1, max_length=500)


ClientMessage = Annotated[
    MoveMessage | ChatMessage | InteractMessage | NPCTalkMessage,
    Field(discriminator="type"),
]
client_message_adapter: TypeAdapter[ClientMessage] = TypeAdapter(ClientMessage)
