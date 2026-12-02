"""Decide which applications are shown, and in what order."""

from __future__ import annotations

from collections.abc import Collection, Iterable, Sequence

from deckhand.core.model import AppDefinition, AppEntry


def build_roster(
    definitions: Iterable[AppDefinition],
    running: Collection[str],
    pinned: Sequence[str],
) -> list[AppEntry]:
    """Combine static definitions with runtime state.

    An application is shown when it is pinned or running. Pinned applications come first,
    in the order of `pinned`; running-but-unpinned ones follow in definition order.
    Pinned ids without a definition are ignored.
    """
    by_id = {d.app_id: d for d in definitions}
    ordered: list[str] = [app_id for app_id in dict.fromkeys(pinned) if app_id in by_id]
    ordered += [app_id for app_id in by_id if app_id in running and app_id not in ordered]

    pinned_set = set(pinned)
    return [
        AppEntry(
            app_id=d.app_id,
            name=d.name,
            icon=d.icon,
            actions=d.actions,
            running=d.app_id in running,
            pinned=d.app_id in pinned_set,
        )
        for d in (by_id[app_id] for app_id in ordered)
    ]
