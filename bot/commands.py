from __future__ import annotations

from typing import Iterable

import discord

from config import Settings
from services.rcon import reload_whitelist
from services.whitelist import (
    WhitelistPlayerAlreadyExists,
    WhitelistPlayerNotFound,
    WhitelistPlayerNotWhitelisted,
    add_player,
    get_whitelist_entries,
    remove_player,
)


def _command_kwargs(settings: Settings) -> dict[str, object]:
    kwargs: dict[str, object] = {}
    if settings.discord_guild_ids:
        kwargs["guild_ids"] = settings.discord_guild_ids
    return kwargs


def _has_required_roles(user: discord.Member | discord.User, role_ids: Iterable[int]) -> bool:
    user_roles = getattr(user, "roles", ())
    user_role_ids = {role.id for role in user_roles}
    return any(role_id in user_role_ids for role_id in role_ids)


def _embed(settings: Settings, title: str, description: str) -> discord.Embed:
    embed = discord.Embed(title=title, description=description)
    author_kwargs: dict[str, str] = {}
    if settings.discord_embed_title:
        author_kwargs["name"] = settings.discord_embed_title
    if settings.discord_embed_logo_url:
        author_kwargs["icon_url"] = settings.discord_embed_logo_url
    if author_kwargs:
        embed.set_author(**author_kwargs)
    return embed


def _thumbnail_embed(settings: Settings, title: str, description: str, uuid: str) -> discord.Embed:
    embed = _embed(settings, title, description)
    embed.set_thumbnail(url=f"https://crafatar.com/avatars/{uuid}")
    return embed


async def _deny(ctx: discord.ApplicationContext, message: str) -> None:
    await ctx.respond(message, ephemeral=True)


def _check_access(ctx: discord.ApplicationContext, settings: Settings) -> str | None:
    if settings.discord_channel_id is not None and ctx.channel_id != settings.discord_channel_id:
        return "Este comando no se puede usar en este canal."

    if settings.discord_role_ids:
        if not isinstance(ctx.user, (discord.Member, discord.User)):
            return "No se puede verificar tu acceso en este contexto."
        if not _has_required_roles(ctx.user, settings.discord_role_ids):
            return "No tienes permisos para usar este comando."

    return None


def register_commands(bot: discord.Bot, settings: Settings) -> None:
    command_kwargs = _command_kwargs(settings)

    @bot.slash_command(name="whitelist_add", description="Añadir un jugador a la whitelist", **command_kwargs)
    async def whitelist_add(ctx: discord.ApplicationContext, jugador: str) -> None:
        error = _check_access(ctx, settings)
        if error is not None:
            await _deny(ctx, error)
            return

        try:
            uuid = add_player(settings.whitelist_json_path, jugador)
            reload_whitelist(settings)
            await ctx.respond(embed=_thumbnail_embed(settings, jugador, "Se le ha añadido a la whitelist", uuid))
        except WhitelistPlayerAlreadyExists:
            await _deny(ctx, "Este usuario ya existe en la whitelist.")
        except WhitelistPlayerNotFound:
            await _deny(ctx, f"El usuario {jugador} no existe.")

    @bot.slash_command(name="whitelist_del", description="Eliminar un jugador de la whitelist", **command_kwargs)
    async def whitelist_del(ctx: discord.ApplicationContext, jugador: str) -> None:
        error = _check_access(ctx, settings)
        if error is not None:
            await _deny(ctx, error)
            return

        try:
            uuid = remove_player(settings.whitelist_json_path, jugador)
            reload_whitelist(settings)
            await ctx.respond(embed=_thumbnail_embed(settings, jugador, "Se le ha eliminado de la whitelist", uuid))
        except WhitelistPlayerNotWhitelisted:
            await _deny(ctx, "No existe ese usuario en la lista.")
        except WhitelistPlayerNotFound:
            await _deny(ctx, f"El usuario {jugador} no existe.")

    @bot.slash_command(name="whitelist_list", description="Listar los jugadores en la whitelist", **command_kwargs)
    async def whitelist_list(ctx: discord.ApplicationContext) -> None:
        error = _check_access(ctx, settings)
        if error is not None:
            await _deny(ctx, error)
            return

        entries = get_whitelist_entries(settings.whitelist_json_path)
        if not entries:
            await ctx.respond("No hay jugadores en la whitelist.", ephemeral=True)
            return

        lines = [entry.get("name", "desconocido") for entry in entries]
        description = "\n".join(f"- {name}" for name in lines)
        if len(description) > 3900:
            description = description[:3900] + "\n..."

        embed = _embed(settings, "Whitelist", description)
        await ctx.respond(embed=embed, ephemeral=True)
