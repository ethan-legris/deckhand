"""Mutable UI state kept between layout computations."""

from __future__ import annotations

from dataclasses import dataclass, field

from deckhand.core.intents import Intent, Scroll, Select


@dataclass(slots=True)
class LayoutState:
    """What the user navigated to: the selected application and per-scope page numbers."""

    selected_app: str | None = None
    pages: dict[str, int] = field(default_factory=dict)

    def apply(self, intent: Intent) -> None:
        """Update navigation state for intents that only affect the UI."""
        match intent:
            case Select(app_id):
                self.selected_app = app_id
            case Scroll(scope, delta):
                self.pages[scope] = max(0, self.pages.get(scope, 0) + delta)
            case _:
                pass
