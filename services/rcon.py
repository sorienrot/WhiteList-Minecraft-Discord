from __future__ import annotations

from contextlib import contextmanager

from mcrcon import MCRcon

from config import Settings


@contextmanager
def rcon_connection(settings: Settings):
    connection = MCRcon(
        settings.rcon_host,
        settings.rcon_password,
        settings.rcon_port,
        timeout=settings.rcon_timeout_seconds,
    )
    connection.connect()
    try:
        yield connection
    finally:
        connection.disconnect()


def reload_whitelist(settings: Settings) -> None:
    with rcon_connection(settings) as connection:
        connection.command("whitelist reload")
