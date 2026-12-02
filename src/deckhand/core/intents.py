"""Intents: what a key press means, decided by the layout and executed by the controller."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Noop:
    """The key does nothing (empty or disabled)."""


@dataclass(frozen=True, slots=True)
class Launch:
    """Start an application that is not running."""

    app_id: str


@dataclass(frozen=True, slots=True)
class Select:
    """Make an application the one whose features are displayed."""

    app_id: str


@dataclass(frozen=True, slots=True)
class Scroll:
    """Move a paginated list. `scope` is an application id or the global scope."""

    scope: str
    delta: int


@dataclass(frozen=True, slots=True)
class RunAction:
    """Execute a feature. `app_id` is None for global controls."""

    action_id: str
    app_id: str | None = None


Intent = Noop | Launch | Select | Scroll | RunAction
