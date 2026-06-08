from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mojang import MojangAPI


class WhitelistError(Exception):
    pass


class WhitelistPlayerAlreadyExists(WhitelistError):
    pass


class WhitelistPlayerNotFound(WhitelistError):
    pass


class WhitelistPlayerNotWhitelisted(WhitelistError):
    pass


def _load_entries(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError("Whitelist JSON must contain a list")
    return data


def _save_entries(path: Path, entries: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(entries, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def _format_uuid(raw_uuid: str) -> str:
    normalized = raw_uuid.replace("-", "")
    return (
        f"{normalized[:8]}-{normalized[8:12]}-{normalized[12:16]}-"
        f"{normalized[16:20]}-{normalized[20:32]}"
    )


def get_whitelist_entries(path: str) -> list[dict[str, Any]]:
    return _load_entries(Path(path))


def add_player(path: str, player: str) -> str:
    whitelist_path = Path(path)
    entries = _load_entries(whitelist_path)

    if any(entry.get("name") == player for entry in entries):
        raise WhitelistPlayerAlreadyExists(player)

    uuid = MojangAPI.get_uuid(player, timestamp=None)
    if uuid is None:
        raise WhitelistPlayerNotFound(player)

    entries.append({"uuid": _format_uuid(uuid), "name": player})
    _save_entries(whitelist_path, entries)
    return uuid


def remove_player(path: str, player: str) -> str:
    whitelist_path = Path(path)
    entries = _load_entries(whitelist_path)

    for index, entry in enumerate(entries):
        if entry.get("name") == player:
            uuid = MojangAPI.get_uuid(player, timestamp=None)
            if uuid is None:
                raise WhitelistPlayerNotFound(player)
            del entries[index]
            _save_entries(whitelist_path, entries)
            return uuid

    raise WhitelistPlayerNotWhitelisted(player)
