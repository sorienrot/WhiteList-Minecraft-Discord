from __future__ import annotations

import sys

import discord

from bot import register_commands
from config import ConfigError, load_settings


def main() -> None:
    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    bot = discord.Bot(intents=discord.Intents.default())
    register_commands(bot, settings)

    @bot.event
    async def on_ready() -> None:
        print(f"Bot conectado como {bot.user}")

    bot.run(settings.discord_token)


if __name__ == "__main__":
    main()