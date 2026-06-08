import discord
from discord.ext import commands

from config import Settings
from services.rcon import RconReloadError, RconService
from services.whitelist import (
    MojangLookupError,
    MojangUserNotFoundError,
    UserAlreadyWhitelistedError,
    UserNotWhitelistedError,
    WhitelistService,
    WhitelistStorageError,
)


def _user_has_required_role(ctx: commands.Context, required_roles: set[int]) -> bool:
    if not required_roles:
        return True

    author_roles = getattr(ctx.author, "roles", [])
    return any(role.id in required_roles for role in author_roles)


def _base_embed(settings: Settings, title: str, description: str) -> discord.Embed:
    embed = discord.Embed(title=title, description=description)
    if settings.embed_title:
        if settings.embed_logo_url:
            embed.set_author(name=settings.embed_title, icon_url=settings.embed_logo_url)
        else:
            embed.set_author(name=settings.embed_title)
    return embed


def _avatar_url(uuid_value: str) -> str:
    return f"https://crafatar.com/avatars/{uuid_value.replace('-', '')}"


def setup_commands(
    bot: commands.Bot,
    settings: Settings,
    whitelist_service: WhitelistService,
    rcon_service: RconService,
) -> None:
    @bot.command(name="whitelist")
    async def whitelist(ctx: commands.Context, action: str | None = None, player: str | None = None) -> None:
        if settings.discord_channel_id is not None and ctx.channel.id != settings.discord_channel_id:
            await ctx.send("Este comando solo puede ejecutarse en el canal configurado.")
            return

        if not _user_has_required_role(ctx, settings.discord_role_ids):
            await ctx.send("No tienes permisos para ejecutar este comando.")
            return

        if action is None:
            await ctx.send(
                f"Uso: {settings.command_prefix}whitelist add <nombre> | "
                f"{settings.command_prefix}whitelist del <nombre> | "
                f"{settings.command_prefix}whitelist list"
            )
            return

        normalized = action.lower().strip()
        if normalized in {"add"}:
            if not player:
                await ctx.send("Debes indicar un nombre de jugador.")
                return
            try:
                created = await whitelist_service.add_player(player)
            except ValueError as exc:
                await ctx.send(str(exc))
                return
            except UserAlreadyWhitelistedError:
                await ctx.send("Ese usuario ya esta en la whitelist.")
                return
            except MojangUserNotFoundError:
                await ctx.send(f"El usuario '{player}' no existe en Mojang.")
                return
            except MojangLookupError as exc:
                await ctx.send(f"No se pudo consultar Mojang: {exc}")
                return
            except WhitelistStorageError as exc:
                await ctx.send(f"No se pudo guardar la whitelist: {exc}")
                return

            try:
                await rcon_service.reload_whitelist()
                reload_status = "Se recargo la whitelist en el servidor."
            except RconReloadError as exc:
                reload_status = (
                    "Jugador agregado, pero no se pudo recargar whitelist por RCON. "
                    f"Detalle: {exc}"
                )

            embed = _base_embed(
                settings,
                title=created["name"],
                description=f"Se ha anadido a la whitelist.\n{reload_status}",
            )
            embed.set_thumbnail(url=_avatar_url(created["uuid"]))
            await ctx.send(embed=embed)
            return

        if normalized in {"del", "remove"}:
            if not player:
                await ctx.send("Debes indicar un nombre de jugador.")
                return
            try:
                removed = await whitelist_service.remove_player(player)
            except ValueError as exc:
                await ctx.send(str(exc))
                return
            except UserNotWhitelistedError:
                await ctx.send("Ese usuario no esta en la whitelist.")
                return
            except WhitelistStorageError as exc:
                await ctx.send(f"No se pudo actualizar la whitelist: {exc}")
                return

            try:
                await rcon_service.reload_whitelist()
                reload_status = "Se recargo la whitelist en el servidor."
            except RconReloadError as exc:
                reload_status = (
                    "Jugador eliminado, pero no se pudo recargar whitelist por RCON. "
                    f"Detalle: {exc}"
                )

            embed = _base_embed(
                settings,
                title=removed["name"],
                description=f"Se ha eliminado de la whitelist.\n{reload_status}",
            )
            embed.set_thumbnail(url=_avatar_url(removed["uuid"]))
            await ctx.send(embed=embed)
            return

        if normalized == "list":
            try:
                players = await whitelist_service.list_players()
            except WhitelistStorageError as exc:
                await ctx.send(f"No se pudo leer la whitelist: {exc}")
                return

            if not players:
                await ctx.send("La whitelist esta vacia.")
                return

            names = ", ".join(player["name"] for player in players)
            await ctx.send(f"Jugadores en whitelist ({len(players)}): {names}")
            return

        await ctx.send("Accion invalida. Usa add, del o list.")
