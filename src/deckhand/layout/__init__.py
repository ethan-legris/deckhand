"""Pure layout engines: from application/feature lists to key contents."""

from deckhand.layout.contextual import ContextualLayoutEngine
from deckhand.layout.global_deck import GLOBAL_SCOPE, GlobalLayoutEngine
from deckhand.layout.paginate import Pagination, paginate
from deckhand.layout.press import resolve_press
from deckhand.layout.roster import build_roster
from deckhand.layout.state import LayoutState

__all__ = [
    "GLOBAL_SCOPE",
    "ContextualLayoutEngine",
    "GlobalLayoutEngine",
    "LayoutState",
    "Pagination",
    "build_roster",
    "paginate",
    "resolve_press",
]
