"""Domain model: grids, actions, applications, slots and layouts.

Everything here is immutable and free of side effects, so the layout engines built on
top of it can be tested without any hardware.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class SlotKind(Enum):
    """What a physical key currently represents."""

    EMPTY = auto()
    APP = auto()  # application icon (launcher when the app is not running)
    ACTION = auto()  # one feature of an application, or a global control
    SCROLL_PREV = auto()
    SCROLL_NEXT = auto()


class LayoutMode(Enum):
    """How a deck arranges its content."""

    INLINE = "inline"  # one row of features per application
    PICKER = "picker"  # application icons on top, features of the selected one below
    GLOBAL = "global"  # application-independent controls


@dataclass(frozen=True, slots=True)
class Grid:
    """A rectangular key matrix. Key indexes are row-major, starting at 0 (top-left)."""

    cols: int
    rows: int

    def __post_init__(self) -> None:
        if self.cols < 1 or self.rows < 1:
            raise ValueError("grid dimensions must be positive")

    @property
    def size(self) -> int:
        return self.cols * self.rows

    def index(self, col: int, row: int) -> int:
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            raise IndexError(f"({col}, {row}) is outside a {self.cols}x{self.rows} grid")
        return row * self.cols + col

    def position(self, index: int) -> tuple[int, int]:
        if not 0 <= index < self.size:
            raise IndexError(f"key {index} is outside a {self.cols}x{self.rows} grid")
        return index % self.cols, index // self.cols

    def row_indexes(self, row: int) -> range:
        start = self.index(0, row)
        return range(start, start + self.cols)


@dataclass(frozen=True, slots=True)
class Action:
    """A triggerable feature. `icon` is a glyph name resolved by the renderer."""

    id: str
    label: str
    icon: str = ""


@dataclass(frozen=True, slots=True)
class AppDefinition:
    """Static description of a supported application (what Deckhand knows about it)."""

    app_id: str  # logical id used internally, e.g. "discord"
    name: str
    icon: str
    actions: tuple[Action, ...] = ()
    desktop_ids: tuple[str, ...] = ()  # .desktop file ids used to detect/launch the app


@dataclass(frozen=True, slots=True)
class AppEntry:
    """An application as shown on the deck: its definition plus its runtime state."""

    app_id: str
    name: str
    icon: str
    actions: tuple[Action, ...] = ()
    running: bool = False
    pinned: bool = False


@dataclass(frozen=True, slots=True)
class Slot:
    """The content of one key."""

    kind: SlotKind = SlotKind.EMPTY
    app_id: str | None = None  # owning app, or the scroll scope for scroll keys
    action: Action | None = None
    enabled: bool = True
    running: bool = True  # only meaningful for APP slots
    selected: bool = False


@dataclass(frozen=True, slots=True)
class Layout:
    """The full content of a deck, one slot per key, in key-index order."""

    grid: Grid
    mode: LayoutMode
    slots: tuple[Slot, ...]
    hidden_apps: int = 0  # applications that did not fit (picker mode overflow)

    def __post_init__(self) -> None:
        if len(self.slots) != self.grid.size:
            raise ValueError(f"expected {self.grid.size} slots, got {len(self.slots)}")

    def at(self, col: int, row: int) -> Slot:
        return self.slots[self.grid.index(col, row)]
