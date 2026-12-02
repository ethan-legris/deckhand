"""Device contract and hardware specifications."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from PIL import Image

from deckhand.core.model import Grid


@dataclass(frozen=True, slots=True)
class DeviceSpec:
    """Static capabilities of a device model."""

    model: str
    grid: Grid
    key_size: int  # square key image edge, in pixels
    dials: int = 0
    strip_size: tuple[int, int] | None = None  # touch strip (width, height), if any


MK2_SPEC = DeviceSpec(model="Stream Deck MK.2", grid=Grid(5, 3), key_size=72)
PLUS_SPEC = DeviceSpec(
    model="Stream Deck +", grid=Grid(4, 2), key_size=120, dials=4, strip_size=(800, 100)
)

KeyCallback = Callable[[int, bool], None]


class DeckDevice(Protocol):
    """What the rest of Deckhand needs from a deck, real or virtual."""

    @property
    def spec(self) -> DeviceSpec: ...

    def set_key_image(self, index: int, image: Image.Image) -> None: ...

    def set_brightness(self, percent: int) -> None: ...

    def clear(self) -> None: ...

    def on_key(self, callback: KeyCallback) -> None:
        """Register `callback(index, pressed)`. Called from any thread."""
        ...

    def close(self) -> None: ...
