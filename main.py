import sys

import discord
from discord.ext import commands

from bot.commands import setup_commands
from config import ConfigurationError, Settings, load_settings
from services.rcon import RconService
from services.whitelist import WhitelistService


def build_bot(settings: Settings) -> commands.Bot:
    intents = discord.Intents.default()
    intents.message_content = settings.discord_message_content_intent
    if not intents.message_content:
        raise ConfigurationError(
            "DISCORD_MESSAGE_CONTENT_INTENT=false. Los comandos con prefijo requieren activarlo "
            "tambien en el Developer Portal de Discord."
        )

    bot = commands.Bot(
        command_prefix=settings.command_prefix,
        description="Bot de gestion de whitelist Minecraft-Discord",
        intents=intents,
    )

    whitelist_service = WhitelistService(settings.whitelist_path)
    rcon_service = RconService(
        host=settings.rcon_host,
        port=settings.rcon_port,
        password=settings.rcon_password,
        timeout_seconds=settings.rcon_timeout_seconds,
    )
    setup_commands(bot, settings, whitelist_service, rcon_service)

    @bot.event
    async def on_ready() -> None:
        print(f"Bot conectado como {bot.user}.")

    @bot.event
    async def on_command_error(ctx: commands.Context, error: commands.CommandError) -> None:
        if isinstance(error, commands.CommandNotFound):
            return
        await ctx.send(f"Error ejecutando comando: {error}")

    return bot


def main() -> int:
    try:
        settings = load_settings()
        bot = build_bot(settings)
    except ConfigurationError as exc:
        print(f"Error de configuracion: {exc}", file=sys.stderr)
        return 1

    bot.run(settings.discord_token)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
