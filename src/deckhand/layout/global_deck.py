"""Layout engine for the always-the-same deck (Stream Deck +)."""

from __future__ import annotations

from collections.abc import Sequence

from deckhand.core.model import Action, Grid, Layout, LayoutMode, Slot, SlotKind
from deckhand.layout.paginate import paginate
from deckhand.layout.state import LayoutState

GLOBAL_SCOPE = "@global"


class GlobalLayoutEngine:
    """Shows global controls and telemetry tiles.

    When everything fits, all keys are used. Otherwise the two top corner keys become
    scroll keys, leaving the rest for a paginated list.
    """

    def __init__(self, grid: Grid) -> None:
        if grid.cols < 3 or grid.rows < 1:
            raise ValueError("global layout needs at least 3 columns")
        self.grid = grid

    def compute(self, items: Sequence[Action], state: LayoutState) -> Layout:
        page = paginate(
            items,
            list(range(self.grid.size)),
            prev_position=0,
            next_position=self.grid.cols - 1,
            page=state.pages.get(GLOBAL_SCOPE, 0),
        )
        slots = [Slot()] * self.grid.size
        for position, action in page.items:
            slots[position] = Slot(SlotKind.ACTION, action=action)
        if page.prev_position is not None and page.next_position is not None:
            slots[page.prev_position] = Slot(
                SlotKind.SCROLL_PREV, app_id=GLOBAL_SCOPE, enabled=page.has_prev
            )
            slots[page.next_position] = Slot(
                SlotKind.SCROLL_NEXT, app_id=GLOBAL_SCOPE, enabled=page.has_next
            )
        return Layout(self.grid, LayoutMode.GLOBAL, tuple(slots))
