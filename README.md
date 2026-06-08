# WhiteList Minecraft-Discord

Bot de Discord para gestionar la `whitelist.json` de un servidor Minecraft Vanilla y recargarla via RCON.

## Requisitos

- Python 3.11+
- Un bot de Discord con `Message Content Intent` habilitado
- RCON activo en el servidor de Minecraft

## Instalacion

1. Crea y activa un entorno virtual.
2. Instala dependencias:

```bash
pip install -r requirements.txt
```

3. Copia el ejemplo de entorno:

```bash
copy .env.example .env
```

4. Edita `.env` con tus valores reales.

## Variables de entorno

| Variable | Descripcion |
| --- | --- |
| `DISCORD_TOKEN` | Token del bot de Discord (obligatoria). |
| `DISCORD_COMMAND_PREFIX` | Prefijo de comandos (por defecto `>`). |
| `DISCORD_CHANNEL_ID` | ID del canal permitido. Si se omite, cualquier canal. |
| `DISCORD_ROLE_IDS` | IDs de roles permitidos, separados por coma. Si se omite, cualquier rol. |
| `DISCORD_MESSAGE_CONTENT_INTENT` | Debe ser `true` para comandos con prefijo. |
| `WHITELIST_JSON_PATH` | Ruta al archivo `whitelist.json` (obligatoria). |
| `DISCORD_EMBED_TITLE` | Titulo del autor en embeds. |
| `DISCORD_EMBED_LOGO_URL` | URL del icono de embed. |
| `RCON_HOST` | Host de RCON (obligatoria). |
| `RCON_PORT` | Puerto de RCON (`25575` por defecto). |
| `RCON_PASSWORD` | Password de RCON (obligatoria). |
| `RCON_TIMEOUT_SECONDS` | Timeout de recarga RCON en segundos. |

## Ejecucion

```bash
python main.py
```

## Comandos

- `>whitelist add <nombre>`
- `>whitelist del <nombre>`
- `>whitelist list`

## Notas tecnicas

- El bot usa bloqueo async para evitar carreras al modificar `whitelist.json`.
- Las escrituras del JSON son atomicas y generan backup en `whitelist.json.bak`.
- El reload RCON se ejecuta fuera del event loop para no bloquear Discord.
