import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


class ConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    discord_token: str
    discord_channel_id: int | None
    discord_role_ids: set[int]
    discord_message_content_intent: bool
    command_prefix: str
    whitelist_path: Path
    embed_title: str
    embed_logo_url: str
    rcon_host: str
    rcon_port: int
    rcon_password: str
    rcon_timeout_seconds: float


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigurationError(f"La variable {name} es obligatoria.")
    return value


def _parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(f"Valor booleano invalido: {value}")


def _parse_optional_int(name: str) -> int | None:
    raw = os.getenv(name, "").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} debe ser un entero.") from exc


def _parse_int_set(name: str) -> set[int]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return set()

    parsed: set[int] = set()
    for part in raw.split(","):
        chunk = part.strip()
        if not chunk:
            continue
        try:
            parsed.add(int(chunk))
        except ValueError as exc:
            raise ConfigurationError(
                f"{name} contiene '{chunk}', pero debe tener solo IDs enteros separados por coma."
            ) from exc
    return parsed


def load_settings() -> Settings:
    load_dotenv()

    whitelist_raw_path = _required_env("WHITELIST_JSON_PATH")
    whitelist_path = Path(whitelist_raw_path).expanduser()
    if not whitelist_path.is_absolute():
        whitelist_path = (Path.cwd() / whitelist_path).resolve()

    command_prefix = os.getenv("DISCORD_COMMAND_PREFIX", ">").strip() or ">"
    embed_title = os.getenv("DISCORD_EMBED_TITLE", "Whitelist Minecraft").strip() or "Whitelist Minecraft"
    embed_logo_url = os.getenv("DISCORD_EMBED_LOGO_URL", "").strip()

    try:
        rcon_port = int(os.getenv("RCON_PORT", "25575"))
    except ValueError as exc:
        raise ConfigurationError("RCON_PORT debe ser un entero.") from exc

    try:
        rcon_timeout_seconds = float(os.getenv("RCON_TIMEOUT_SECONDS", "6"))
    except ValueError as exc:
        raise ConfigurationError("RCON_TIMEOUT_SECONDS debe ser numerico.") from exc

    return Settings(
        discord_token=_required_env("DISCORD_TOKEN"),
        discord_channel_id=_parse_optional_int("DISCORD_CHANNEL_ID"),
        discord_role_ids=_parse_int_set("DISCORD_ROLE_IDS"),
        discord_message_content_intent=_parse_bool(
            os.getenv("DISCORD_MESSAGE_CONTENT_INTENT", "true")
        ),
        command_prefix=command_prefix,
        whitelist_path=whitelist_path,
        embed_title=embed_title,
        embed_logo_url=embed_logo_url,
        rcon_host=_required_env("RCON_HOST"),
        rcon_port=rcon_port,
        rcon_password=_required_env("RCON_PASSWORD"),
        rcon_timeout_seconds=rcon_timeout_seconds,
    )
