from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigError(ValueError):
    pass


def _required(name: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        raise ConfigError(f"Missing required environment variable: {name}")
    return value.strip()


def _optional_int(name: str) -> int | None:
    value = os.getenv(name)
    if value is None or not value.strip():
        return None
    try:
        return int(value.strip())
    except ValueError as exc:
        raise ConfigError(f"Environment variable {name} must be an integer") from exc


def _required_int(name: str) -> int:
    value = _required(name)
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError(f"Environment variable {name} must be an integer") from exc


def _optional_csv_ints(name: str) -> list[int] | None:
    value = os.getenv(name)
    if value is None or not value.strip():
        return None

    result: list[int] = []
    for raw_item in value.split(","):
        item = raw_item.strip()
        if not item:
            continue
        try:
            result.append(int(item))
        except ValueError as exc:
            raise ConfigError(f"Environment variable {name} must contain comma-separated integers") from exc
    return result or None


@dataclass(frozen=True)
class Settings:
    discord_token: str
    discord_channel_id: int | None
    discord_role_ids: list[int] | None
    discord_guild_ids: list[int] | None
    whitelist_json_path: str
    discord_embed_title: str
    discord_embed_logo_url: str
    rcon_host: str
    rcon_port: int
    rcon_password: str
    rcon_timeout_seconds: int


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        discord_token=_required("DISCORD_TOKEN"),
        discord_channel_id=_optional_int("DISCORD_CHANNEL_ID"),
        discord_role_ids=_optional_csv_ints("DISCORD_ROLE_IDS"),
        discord_guild_ids=_optional_csv_ints("DISCORD_GUILD_IDS"),
        whitelist_json_path=_required("WHITELIST_JSON_PATH"),
        discord_embed_title=os.getenv("DISCORD_EMBED_TITLE", "Whitelist Minecraft Discord").strip(),
        discord_embed_logo_url=os.getenv("DISCORD_EMBED_LOGO_URL", "").strip(),
        rcon_host=_required("RCON_HOST"),
        rcon_port=_required_int("RCON_PORT"),
        rcon_password=_required("RCON_PASSWORD"),
        rcon_timeout_seconds=_required_int("RCON_TIMEOUT_SECONDS"),
    )
