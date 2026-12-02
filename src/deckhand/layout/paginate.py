"""Generic pagination over a set of key positions.

Both decks use the same rule: when the items fit, every position holds an item; when they
do not, two positions are turned into "previous/next" keys and the rest shows one page.
Keeping this in a single function guarantees both decks behave the same way.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Pagination(Generic[T]):
    """Result of paginating: which item goes on which key, and the scroll-key state."""

    items: tuple[tuple[int, T], ...]  # (key position, item)
    prev_position: int | None  # None when no scrolling is needed
    next_position: int | None
    has_prev: bool
    has_next: bool
    page: int
    page_count: int


def paginate(
    items: Sequence[T],
    positions: Sequence[int],
    prev_position: int,
    next_position: int,
    page: int = 0,
) -> Pagination[T]:
    """Distribute `items` over `positions` (given in reading order).

    `prev_position` and `next_position` must be members of `positions`; they only become
    scroll keys when the items do not all fit. `page` is clamped to the valid range.
    """
    if prev_position == next_position:
        raise ValueError("previous and next keys must differ")
    if prev_position not in positions or next_position not in positions:
        raise ValueError("scroll keys must be part of the available positions")

    if len(items) <= len(positions):
        placed = tuple(zip(positions, items, strict=False))
        return Pagination(placed, None, None, False, False, 0, 1)

    content = [p for p in positions if p not in (prev_position, next_position)]
    if not content:
        raise ValueError("no room left for content once scroll keys are reserved")

    page_count = ceil(len(items) / len(content))
    page = min(max(page, 0), page_count - 1)
    start = page * len(content)
    chunk = items[start : start + len(content)]
    return Pagination(
        tuple(zip(content, chunk, strict=False)),
        prev_position,
        next_position,
        page > 0,
        page < page_count - 1,
        page,
        page_count,
    )
