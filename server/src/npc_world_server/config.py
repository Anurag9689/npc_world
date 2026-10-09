from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_prefix="NPC_WORLD_",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    environment: Literal["local", "test", "staging", "production"] = "local"
    log_level: str = "INFO"
    host: str = "0.0.0.0"
    port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = "postgresql+asyncpg://npc_world:npc_world@localhost:5432/npc_world"
    world_tick_rate: int = Field(default=20, ge=5, le=60)
    world_broadcast_rate: int = Field(default=10, ge=2, le=30)
    player_speed: float = Field(default=180.0, gt=0, le=1000)
    proximity_chat_radius: float = Field(default=320.0, gt=0, le=5000)
    position_save_interval_seconds: float = Field(default=5.0, ge=1, le=60)
    npc_interaction_radius: float = Field(default=140.0, gt=0, le=1000)
    npc_proactive_radius: float = Field(default=280.0, gt=0, le=2000)
    npc_proactive_cooldown_seconds: int = Field(default=300, ge=30, le=86400)

    ai_provider: Literal["fake", "litellm"] = "fake"
    ai_default_model: str = "bedrock_mantle/zai.glm-5"
    ai_high_reasoning_model: str = "bedrock_mantle/zai.glm-5"
    ai_timeout_seconds: float = Field(default=30.0, gt=0, le=120)
    bedrock_mantle_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="BEDROCK_MANTLE_API_KEY",
    )
    bedrock_mantle_api_base: str = Field(
        default="https://bedrock-mantle.us-east-1.api.aws",
        validation_alias="BEDROCK_MANTLE_API_BASE",
    )

    @model_validator(mode="after")
    def require_provider_key(self) -> Settings:
        if self.ai_provider == "litellm" and not self.bedrock_mantle_api_key:
            raise ValueError("BEDROCK_MANTLE_API_KEY is required when AI provider is litellm")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
