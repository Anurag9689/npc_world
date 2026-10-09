from pydantic import SecretStr

from npc_world_server.config import Settings


def test_secret_is_not_exposed_by_repr() -> None:
    secret_value = "test-secret-that-must-not-appear"
    settings = Settings(
        _env_file=None,
        ai_provider="fake",
        bedrock_mantle_api_key=SecretStr(secret_value),
    )

    assert secret_value not in repr(settings)
    assert "**********" in repr(settings)
