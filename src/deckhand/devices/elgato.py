"""Adapter for real Elgato devices, built on `python-elgato-streamdeck`.

Requires the optional `hardware` extra and the udev rule in `packaging/udev/`.
This module is intentionally thin and is *not* covered by automated tests (it needs
hardware); everything above it is tested against `VirtualDeck`.
"""

from __future__ import annotations

from typing import Any

from PIL import Image

from deckhand.core.model import Grid
from deckhand.devices.base import MK2_SPEC, PLUS_SPEC, DeviceSpec, KeyCallback

_SPECS = {spec.model: spec for spec in (MK2_SPEC, PLUS_SPEC)}


class ElgatoDeck:
    """Wraps a `StreamDeck` object behind the `DeckDevice` protocol."""

    def __init__(self, deck: Any) -> None:
        self._deck = deck
        self._spec = self._detect_spec(deck)
        self._callbacks: list[KeyCallback] = []
        deck.open()
        deck.reset()
        deck.set_key_callback(self._dispatch)

    @staticmethod
    def _detect_spec(deck: Any) -> DeviceSpec:
        spec = _SPECS.get(deck.deck_type())
        if spec is not None:
            return spec
        # Unknown model: build a spec from what the library reports.
        rows, cols = deck.key_layout()
        size = deck.key_image_format()["size"][0]
        return DeviceSpec(deck.deck_type(), Grid(cols, rows), size)

    @property
    def spec(self) -> DeviceSpec:
        return self._spec

    @property
    def serial(self) -> str:
        return str(self._deck.get_serial_number())

    def set_key_image(self, index: int, image: Image.Image) -> None:
        from StreamDeck.ImageHelpers import PILHelper

        native = PILHelper.to_native_key_format(self._deck, image.convert("RGB"))
        self._deck.set_key_image(index, native)

    def set_brightness(self, percent: int) -> None:
        self._deck.set_brightness(max(0, min(100, percent)))

    def clear(self) -> None:
        self._deck.reset()

    def on_key(self, callback: KeyCallback) -> None:
        self._callbacks.append(callback)

    def close(self) -> None:
        self._deck.reset()
        self._deck.close()

    def _dispatch(self, _deck: Any, key: int, state: bool) -> None:
        # Called from the library's reader thread.
        for callback in self._callbacks:
            callback(key, state)


def enumerate_decks() -> list[ElgatoDeck]:
    """Open every connected, supported Stream Deck."""
    try:
        from StreamDeck.DeviceManager import DeviceManager
    except ImportError as exc:  # pragma: no cover - depends on the optional extra
        raise RuntimeError(
            "python-elgato-streamdeck is missing: pip install 'deckhand-sd[hardware]'"
        ) from exc
    return [ElgatoDeck(deck) for deck in DeviceManager().enumerate()]
