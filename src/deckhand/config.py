"""Configuration loading and validation (TOML)."""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR"})


class ConfigError(ValueError):
    """The configuration file is invalid. The message says what and where."""


@dataclass(frozen=True, slots=True)
class GeneralConfig:
    log_level: str = "INFO"
    brightness: int = 60  # master brightness, percent


@dataclass(frozen=True, slots=True)
class DevicesConfig:
    contextual_serial: str | None = None  # pin the MK.2 role to one device
    global_serial: str | None = None  # pin the Stream Deck + role to one device


@dataclass(frozen=True, slots=True)
class Config:
    general: GeneralConfig = field(default_factory=GeneralConfig)
    devices: DevicesConfig = field(default_factory=DevicesConfig)
    pinned: tuple[str, ...] = ()  # logical application ids, in display order


def default_config_path() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "deckhand" / "config.toml"


def load_config(path: Path | None = None) -> Config:
    """Load a config file. A missing file at the default location yields the defaults."""
    target = path or default_config_path()
    if not target.exists():
        if path is None:
            return Config()
        raise ConfigError(f"config file not found: {target}")
    try:
        data = tomllib.loads(target.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{target}: invalid TOML: {exc}") from exc
    return parse_config(data)


def parse_config(data: Mapping[str, Any]) -> Config:
    unknown = set(data) - {"general", "devices", "apps"}
    if unknown:
        raise ConfigError(f"unknown section(s): {', '.join(sorted(unknown))}")

    general = _section(data, "general", {"log_level", "brightness"})
    log_level = str(general.get("log_level", "INFO")).upper()
    if log_level not in LOG_LEVELS:
        raise ConfigError(f"general.log_level must be one of {sorted(LOG_LEVELS)}")
    brightness = general.get("brightness", 60)
    valid = isinstance(brightness, int) and not isinstance(brightness, bool)
    if not valid or not 0 <= brightness <= 100:
        raise ConfigError("general.brightness must be an integer between 0 and 100")

    devices = _section(data, "devices", {"contextual_serial", "global_serial"})
    for key, value in devices.items():
        if not isinstance(value, str):
            raise ConfigError(f"devices.{key} must be a string")

    apps = _section(data, "apps", {"pinned"})
    pinned = apps.get("pinned", [])
    if not isinstance(pinned, list) or not all(isinstance(p, str) for p in pinned):
        raise ConfigError("apps.pinned must be a list of strings")

    return Config(
        general=GeneralConfig(log_level=log_level, brightness=brightness),
        devices=DevicesConfig(
            contextual_serial=devices.get("contextual_serial"),
            global_serial=devices.get("global_serial"),
        ),
        pinned=tuple(pinned),
    )


def _section(data: Mapping[str, Any], name: str, allowed: set[str]) -> Mapping[str, Any]:
    section = data.get(name, {})
    if not isinstance(section, dict):
        raise ConfigError(f"[{name}] must be a table")
    unknown = set(section) - allowed
    if unknown:
        raise ConfigError(f"unknown key(s) in [{name}]: {', '.join(sorted(unknown))}")
    return section
