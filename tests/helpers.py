"""Shared builders for tests."""

from __future__ import annotations

from deckhand.core.model import Action, AppEntry


def make_app(
    app_id: str, n_actions: int = 3, running: bool = True, pinned: bool = False
) -> AppEntry:
    return AppEntry(
        app_id=app_id,
        name=app_id.title(),
        icon=app_id,
        actions=tuple(Action(f"{app_id}.{i}", f"A{i}") for i in range(n_actions)),
        running=running,
        pinned=pinned,
    )
