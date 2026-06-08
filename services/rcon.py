import asyncio

from mcrcon import MCRcon


class RconReloadError(RuntimeError):
    pass


class RconService:
    def __init__(self, host: str, port: int, password: str, timeout_seconds: float = 6) -> None:
        self._host = host
        self._port = port
        self._password = password
        self._timeout_seconds = timeout_seconds

    def _reload_sync(self) -> None:
        mcr = MCRcon(self._host, self._password, self._port)
        try:
            mcr.connect()
            mcr.command("/whitelist reload")
        finally:
            mcr.disconnect()

    async def reload_whitelist(self) -> None:
        try:
            await asyncio.wait_for(asyncio.to_thread(self._reload_sync), timeout=self._timeout_seconds)
        except TimeoutError as exc:
            raise RconReloadError(
                f"Timeout de {self._timeout_seconds}s al conectar por RCON."
            ) from exc
        except OSError as exc:
            raise RconReloadError(f"Error de red en RCON: {exc}") from exc
        except (RuntimeError, ValueError) as exc:
            raise RconReloadError(f"Error ejecutando RCON: {exc}") from exc
