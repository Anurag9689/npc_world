from uuid import UUID

import pytest
from pydantic import ValidationError

from npc_world_server.realtime.protocol import (
    ChatMessage,
    InteractMessage,
    MoveMessage,
    NPCTalkMessage,
    client_message_adapter,
)
from npc_world_server.realtime.simulation import PlayerState

PLAYER_ID = UUID("10000000-0000-0000-0000-000000000001")


def test_protocol_parses_move_and_chat_messages() -> None:
    move = client_message_adapter.validate_python(
        {"type": "move", "sequence": 7, "direction": {"x": 1, "y": -0.5}}
    )
    chat = client_message_adapter.validate_python({"type": "chat", "text": "Hello"})

    assert isinstance(move, MoveMessage)
    assert move.sequence == 7
    assert isinstance(chat, ChatMessage)
    assert chat.text == "Hello"

    interaction = client_message_adapter.validate_python(
        {
            "type": "interact",
            "entity_id": "00000000-0000-0000-0000-000000000101",
        }
    )
    assert isinstance(interaction, InteractMessage)

    npc_talk = client_message_adapter.validate_python(
        {
            "type": "npc_talk",
            "npc_id": "00000000-0000-0000-0000-000000001001",
            "text": "What are you studying?",
        }
    )
    assert isinstance(npc_talk, NPCTalkMessage)


def test_protocol_rejects_unknown_and_oversized_messages() -> None:
    with pytest.raises(ValidationError):
        client_message_adapter.validate_python({"type": "teleport", "x": 9000})
    with pytest.raises(ValidationError):
        client_message_adapter.validate_python({"type": "chat", "text": "x" * 301})


def test_player_input_is_ordered_normalized_and_server_bounded() -> None:
    player = PlayerState(id=PLAYER_ID, display_name="Mira", x=90, y=90)

    assert player.set_input(sequence=2, x=1, y=1)
    assert not player.set_input(sequence=1, x=-1, y=-1)
    assert player.input_x == pytest.approx(2**-0.5)
    assert player.input_y == pytest.approx(2**-0.5)

    player.advance(
        delta_seconds=100,
        speed=180,
        world_width=1920,
        world_height=1080,
    )

    assert player.x == 1902
    assert player.y == 1062


def test_distance_is_symmetric() -> None:
    first = PlayerState(id=PLAYER_ID, display_name="A", x=10, y=20)
    second = PlayerState(
        id=UUID("10000000-0000-0000-0000-000000000002"),
        display_name="B",
        x=13,
        y=24,
    )

    assert first.distance_squared_to(second) == 25
    assert second.distance_squared_to(first) == 25
