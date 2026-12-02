"""Layout engine for the contextual deck (Stream Deck MK.2).

Rules (see docs/DESIGN.md):
* up to `max_inline_apps` applications: INLINE mode, one row of features per application;
* more applications: PICKER mode, application icons fill the upper rows and the last row
  shows the features of the selected application;
* a row with more features than keys turns its end keys into scroll arrows;
* an application that is not running is shown as a bare icon that launches it.
"""

from __future__ import annotations

from collections.abc import Sequence

from deckhand.core.model import AppEntry, Grid, Layout, LayoutMode, Slot, SlotKind
from deckhand.layout.paginate import paginate
from deckhand.layout.state import LayoutState


class ContextualLayoutEngine:
    def __init__(self, grid: Grid, max_inline_apps: int | None = None) -> None:
        if grid.rows < 2 or grid.cols < 3:
            raise ValueError("contextual layout needs at least 2 rows and 3 columns")
        self.grid = grid
        self.max_inline_apps = grid.rows if max_inline_apps is None else max_inline_apps
        if not 1 <= self.max_inline_apps <= grid.rows:
            raise ValueError("max_inline_apps must be between 1 and the number of rows")

    def compute(self, apps: Sequence[AppEntry], state: LayoutState) -> Layout:
        if len(apps) <= self.max_inline_apps:
            return self._inline(apps, state)
        return self._picker(apps, state)

    # -- modes -----------------------------------------------------------------------

    def _inline(self, apps: Sequence[AppEntry], state: LayoutState) -> Layout:
        slots = [Slot()] * self.grid.size
        for row, app in enumerate(apps):
            self._fill_row(slots, row, app, state)
        return Layout(self.grid, LayoutMode.INLINE, tuple(slots))

    def _picker(self, apps: Sequence[AppEntry], state: LayoutState) -> Layout:
        capacity = self.grid.cols * (self.grid.rows - 1)
        visible = list(apps[:capacity])
        selected = self.effective_selection(visible, state)

        slots = [Slot()] * self.grid.size
        for index, app in enumerate(visible):
            slots[index] = Slot(
                SlotKind.APP,
                app_id=app.app_id,
                running=app.running,
                selected=app.app_id == selected,
            )
        if selected is not None:
            entry = next(a for a in visible if a.app_id == selected)
            self._fill_row(slots, self.grid.rows - 1, entry, state)
        return Layout(
            self.grid, LayoutMode.PICKER, tuple(slots), hidden_apps=len(apps) - len(visible)
        )

    # -- helpers ---------------------------------------------------------------------

    @staticmethod
    def effective_selection(visible: Sequence[AppEntry], state: LayoutState) -> str | None:
        """The requested selection if it is visible and running, else the first running app."""
        running = [a.app_id for a in visible if a.running]
        if state.selected_app in running:
            return state.selected_app
        return running[0] if running else None

    def _fill_row(self, slots: list[Slot], row: int, app: AppEntry, state: LayoutState) -> None:
        positions = list(self.grid.row_indexes(row))
        if not app.running or not app.actions:
            slots[positions[0]] = Slot(SlotKind.APP, app_id=app.app_id, running=app.running)
            return

        page = paginate(
            app.actions, positions, positions[0], positions[-1], state.pages.get(app.app_id, 0)
        )
        for position, action in page.items:
            slots[position] = Slot(SlotKind.ACTION, app_id=app.app_id, action=action)
        if page.prev_position is not None and page.next_position is not None:
            slots[page.prev_position] = Slot(
                SlotKind.SCROLL_PREV, app_id=app.app_id, enabled=page.has_prev
            )
            slots[page.next_position] = Slot(
                SlotKind.SCROLL_NEXT, app_id=app.app_id, enabled=page.has_next
            )
