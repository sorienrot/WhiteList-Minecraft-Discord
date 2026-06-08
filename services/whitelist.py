import asyncio
import json
import os
from pathlib import Path
from typing import TypedDict
from uuid import UUID

from mojang import MojangAPI


class WhitelistStorageError(RuntimeError):
    pass


class UserAlreadyWhitelistedError(RuntimeError):
    pass


class UserNotWhitelistedError(RuntimeError):
    pass


class MojangUserNotFoundError(RuntimeError):
    pass


class MojangLookupError(RuntimeError):
    pass


class WhitelistEntry(TypedDict):
    uuid: str
    name: str


class WhitelistService:
    def __init__(self, whitelist_path: Path) -> None:
        self._path = whitelist_path
        self._backup_path = self._path.with_suffix(f"{self._path.suffix}.bak")
        self._lock = asyncio.Lock()

    @staticmethod
    def _normalize_player_name(player_name: str) -> str:
        normalized = player_name.strip()
        if not normalized:
            raise ValueError("El nombre del jugador no puede estar vacio.")
        return normalized

    @staticmethod
    def _normalize_uuid(uuid_value: str) -> str:
        return str(UUID(uuid_value))

    @staticmethod
    def _lookup_uuid_sync(player_name: str) -> str:
        try:
            raw_uuid = MojangAPI.get_uuid(player_name, timestamp=None)
        except OSError as exc:
            raise MojangLookupError(str(exc)) from exc

        if not raw_uuid:
            raise MojangUserNotFoundError(player_name)
        return str(UUID(raw_uuid))

    async def _lookup_uuid(self, player_name: str) -> str:
        try:
            return await asyncio.to_thread(self._lookup_uuid_sync, player_name)
        except ValueError as exc:
            raise MojangLookupError(f"UUID invalido recibido para {player_name}.") from exc

    def _read_entries_sync(self) -> list[WhitelistEntry]:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self._path.write_text("[]", encoding="utf-8")
            return []

        try:
            content = self._path.read_text(encoding="utf-8")
        except OSError as exc:
            raise WhitelistStorageError(f"No se pudo leer {self._path}: {exc}") from exc

        if not content.strip():
            return []

        try:
            raw = json.loads(content)
        except json.JSONDecodeError as exc:
            raise WhitelistStorageError(f"JSON invalido en {self._path}: {exc}") from exc

        if not isinstance(raw, list):
            raise WhitelistStorageError("El archivo whitelist debe contener una lista JSON.")

        entries: list[WhitelistEntry] = []
        for index, item in enumerate(raw):
            if not isinstance(item, dict):
                raise WhitelistStorageError(f"Entrada #{index} invalida: no es un objeto JSON.")

            uuid_value = item.get("uuid")
            name_value = item.get("name")
            if not isinstance(uuid_value, str) or not isinstance(name_value, str):
                raise WhitelistStorageError(
                    f"Entrada #{index} invalida: debe contener campos string 'uuid' y 'name'."
                )

            try:
                normalized_uuid = self._normalize_uuid(uuid_value)
            except ValueError as exc:
                raise WhitelistStorageError(f"Entrada #{index} con UUID invalido.") from exc

            normalized_name = self._normalize_player_name(name_value)
            entries.append(WhitelistEntry(uuid=normalized_uuid, name=normalized_name))

        return entries

    def _write_entries_sync(self, entries: list[WhitelistEntry]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(entries, ensure_ascii=False, indent=2)
        temp_path = self._path.with_suffix(f"{self._path.suffix}.tmp")

        try:
            if self._path.exists():
                self._backup_path.write_text(self._path.read_text(encoding="utf-8"), encoding="utf-8")
            temp_path.write_text(serialized, encoding="utf-8")
            os.replace(temp_path, self._path)
        except OSError as exc:
            raise WhitelistStorageError(f"No se pudo escribir {self._path}: {exc}") from exc
        finally:
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)

    async def add_player(self, player_name: str) -> WhitelistEntry:
        normalized_name = self._normalize_player_name(player_name)
        resolved_uuid = await self._lookup_uuid(normalized_name)

        async with self._lock:
            entries = await asyncio.to_thread(self._read_entries_sync)
            existing = next(
                (item for item in entries if item["name"].lower() == normalized_name.lower()),
                None,
            )
            if existing:
                raise UserAlreadyWhitelistedError(normalized_name)

            created = WhitelistEntry(uuid=resolved_uuid, name=normalized_name)
            entries.append(created)
            await asyncio.to_thread(self._write_entries_sync, entries)
            return created

    async def remove_player(self, player_name: str) -> WhitelistEntry:
        normalized_name = self._normalize_player_name(player_name)

        async with self._lock:
            entries = await asyncio.to_thread(self._read_entries_sync)
            index = next(
                (i for i, item in enumerate(entries) if item["name"].lower() == normalized_name.lower()),
                -1,
            )
            if index < 0:
                raise UserNotWhitelistedError(normalized_name)

            removed = entries.pop(index)
            await asyncio.to_thread(self._write_entries_sync, entries)
            return removed

    async def list_players(self) -> list[WhitelistEntry]:
        async with self._lock:
            entries = await asyncio.to_thread(self._read_entries_sync)
        return sorted(entries, key=lambda entry: entry["name"].lower())
