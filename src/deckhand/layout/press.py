"""Translate a key press into an intent, using the layout currently on screen."""

from __future__ import annotations

from deckhand.core.intents import Intent, Launch, Noop, RunAction, Scroll, Select
from deckhand.core.model import Layout, SlotKind


def resolve_press(layout: Layout, index: int) -> Intent:
    """What should happen when key `index` is pressed on `layout`."""
    slot = layout.slots[index]
    match slot.kind:
        case SlotKind.APP if slot.app_id is not None:
            return Select(slot.app_id) if slot.running else Launch(slot.app_id)
        case SlotKind.ACTION if slot.action is not None:
            return RunAction(slot.action.id, slot.app_id)
        case SlotKind.SCROLL_PREV | SlotKind.SCROLL_NEXT if slot.enabled and slot.app_id:
            return Scroll(slot.app_id, -1 if slot.kind is SlotKind.SCROLL_PREV else 1)
        case _:
            return Noop()
