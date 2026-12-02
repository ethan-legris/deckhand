"""Hardware-free demo: renders representative layouts to PNG.

Used to produce the screenshots in the README, and as a quick visual check while
iterating on layout rules or icons.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from PIL import Image

from deckhand.core.model import Action, AppDefinition, AppEntry, Layout
from deckhand.devices.base import MK2_SPEC, PLUS_SPEC, DeviceSpec
from deckhand.devices.virtual import VirtualDeck
from deckhand.layout import (
    ContextualLayoutEngine,
    GlobalLayoutEngine,
    LayoutState,
    build_roster,
)
from deckhand.modules.catalog import CATALOG, DISCORD, GLOBAL_ACTIONS, STEAM, YOUTUBE_MUSIC
from deckhand.render.keys import KeyRenderer

Scenario = tuple[DeviceSpec, Layout, dict[str, AppEntry]]

_LONG_APP = AppDefinition(
    app_id="demo",
    name="Demo",
    icon="demo",
    actions=tuple(Action(f"a{i}", f"Action {i}") for i in range(1, 9)),
)


def _contextual(
    definitions: Iterable[AppDefinition],
    running: set[str],
    pinned: list[str],
    state: LayoutState,
) -> Scenario:
    apps = build_roster(definitions, running, pinned)
    layout = ContextualLayoutEngine(MK2_SPEC.grid).compute(apps, state)
    return MK2_SPEC, layout, {a.app_id: a for a in apps}


def _inline() -> Scenario:
    return _contextual(
        [YOUTUBE_MUSIC, DISCORD, STEAM],
        running={"youtube_music", "discord"},
        pinned=["discord", "steam"],
        state=LayoutState(),
    )


def _picker() -> Scenario:
    return _contextual(
        CATALOG,
        running={"youtube_music", "discord", "ide"},
        pinned=["discord", "steam"],
        state=LayoutState(selected_app="discord"),
    )


def _scroll() -> Scenario:
    return _contextual(
        [_LONG_APP], running={"demo"}, pinned=[], state=LayoutState(pages={"demo": 1})
    )


def _global() -> Scenario:
    layout = GlobalLayoutEngine(PLUS_SPEC.grid).compute(GLOBAL_ACTIONS, LayoutState())
    return PLUS_SPEC, layout, {}


SCENARIOS: dict[str, Callable[[], Scenario]] = {
    "inline": _inline,
    "picker": _picker,
    "scroll": _scroll,
    "global": _global,
}


def render_scenario(name: str, scale: int = 2) -> Image.Image:
    spec, layout, apps = SCENARIOS[name]()
    deck = VirtualDeck(spec)
    renderer = KeyRenderer(spec.key_size)
    for index, image in enumerate(renderer.render_layout(layout, apps)):
        deck.set_key_image(index, image)
    return deck.snapshot(scale=scale)


def render_scenarios(out: Path, names: list[str] | None = None, scale: int = 2) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name in names or list(SCENARIOS):
        path = out / f"layout-{name}.png"
        render_scenario(name, scale).save(path)
        written.append(path)
    return written
