"""Static catalogue of supported applications and their features.

Behaviour (calling Discord's IPC, MPRIS, ...) will live in per-application modules; this
file only describes *what is offered*, which is all the layout engines need.
Desktop ids are examples: verify them with `gio list-apps` on your machine.
"""

from __future__ import annotations

from deckhand.core.model import Action, AppDefinition

YOUTUBE_MUSIC = AppDefinition(
    app_id="youtube_music",
    name="YouTube Music",
    icon="youtube_music",
    desktop_ids=("youtube-music.desktop",),
    actions=(
        Action("play_pause", "Play", "play_pause"),
        Action("previous", "Prev", "previous"),
        Action("next", "Next", "next"),
    ),
)

DISCORD = AppDefinition(
    app_id="discord",
    name="Discord",
    icon="discord",
    desktop_ids=("discord.desktop", "com.discordapp.Discord.desktop"),
    actions=(
        Action("focus", "Show"),
        Action("mute", "Mute"),
        Action("deafen", "Deafen"),
        Action("status", "Status"),
    ),
)

STEAM = AppDefinition(
    app_id="steam",
    name="Steam",
    icon="steam",
    desktop_ids=("com.valvesoftware.Steam.desktop", "steam.desktop"),
    actions=(
        Action("focus", "Show"),
        Action("status", "Status"),
        Action("launch_last", "Last game"),
    ),
)

IDE = AppDefinition(
    app_id="ide",
    name="IDE",
    icon="ide",
    desktop_ids=("code.desktop",),
    actions=(Action("toggle_terminal", "Terminal"),),
)

CATALOG: tuple[AppDefinition, ...] = (YOUTUBE_MUSIC, DISCORD, STEAM, IDE)

GLOBAL_ACTIONS: tuple[Action, ...] = (
    Action("lock", "Lock"),
    Action("screenshot", "Capture"),
    Action("brightness_down", "Bright -"),
    Action("brightness_up", "Bright +"),
    Action("weather", "Weather"),
    Action("clock", "Clock"),
    Action("pc_stats", "PC"),
    Action("pi_stats", "Pi"),
    Action("steam_download", "Steam DL"),
    Action("discord_pings", "Pings"),
)
