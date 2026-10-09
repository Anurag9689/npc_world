from __future__ import annotations

import math
from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class PlayerState:
    id: UUID
    display_name: str
    x: float
    y: float
    input_x: float = 0.0
    input_y: float = 0.0
    last_sequence: int = -1

    def set_input(self, *, sequence: int, x: float, y: float) -> bool:
        if sequence <= self.last_sequence:
            return False
        magnitude = math.hypot(x, y)
        if magnitude > 1:
            x /= magnitude
            y /= magnitude
        self.input_x = x
        self.input_y = y
        self.last_sequence = sequence
        return True

    def advance(
        self,
        *,
        delta_seconds: float,
        speed: float,
        world_width: float,
        world_height: float,
        radius: float = 18.0,
    ) -> None:
        self.x = min(
            world_width - radius,
            max(radius, self.x + self.input_x * speed * delta_seconds),
        )
        self.y = min(
            world_height - radius,
            max(radius, self.y + self.input_y * speed * delta_seconds),
        )

    def distance_squared_to(self, other: PlayerState) -> float:
        return (self.x - other.x) ** 2 + (self.y - other.y) ** 2

    def to_payload(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "display_name": self.display_name,
            "x": round(self.x, 3),
            "y": round(self.y, 3),
            "sequence": self.last_sequence,
        }
