# WhiteList Minecraft Discord

Versión alternativa del bot para gestionar la whitelist de un servidor Minecraft Vanilla vía RCON, usando **py-cord** y **slash commands**.

## Instalación

```bash
pip install -r requirements.txt
```

## Variables de entorno

| Variable | Requerida | Descripción |
| --- | --- | --- |
| `DISCORD_TOKEN` | Sí | Token del bot de Discord. |
| `DISCORD_CHANNEL_ID` | No | Canal donde se permite usar los comandos. |
| `DISCORD_ROLE_IDS` | No | IDs de roles permitidos, separados por coma. |
| `DISCORD_GUILD_IDS` | No | IDs de servidores para registrar los slash commands solo ahí durante desarrollo. |
| `WHITELIST_JSON_PATH` | Sí | Ruta al `whitelist.json` del servidor. |
| `DISCORD_EMBED_TITLE` | No | Nombre mostrado como autor del embed. |
| `DISCORD_EMBED_LOGO_URL` | No | URL del logo del embed. |
| `RCON_HOST` | Sí | Host del servidor RCON. |
| `RCON_PORT` | Sí | Puerto del RCON. |
| `RCON_PASSWORD` | Sí | Contraseña del RCON. |
| `RCON_TIMEOUT_SECONDS` | Sí | Tiempo máximo de espera para RCON. |

### `DISCORD_GUILD_IDS`

- **Con IDs configurados**: los comandos se registran solo en esos servidores y aparecen casi al instante.
- **Sin IDs**: los comandos se registran globalmente, pero Discord puede tardar hasta una hora en propagarlos.

## Comandos

- `/whitelist_add jugador:<nombre>`: añade un jugador a la whitelist.
- `/whitelist_del jugador:<nombre>`: elimina un jugador de la whitelist.
- `/whitelist_list`: muestra la whitelist actual.

## Notas

- `DISCORD_CHANNEL_ID` y `DISCORD_ROLE_IDS` son opcionales.
- Los errores e informaciones de control se responden en modo ephemeral.
- Las acciones exitosas de añadir y eliminar se publican en el canal.
