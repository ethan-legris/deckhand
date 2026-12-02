from deckhand.core.intents import RunAction, Scroll
from deckhand.core.model import Action, Grid, LayoutMode, SlotKind
from deckhand.layout import GLOBAL_SCOPE, GlobalLayoutEngine, LayoutState, resolve_press

PLUS = Grid(4, 2)


def actions(n):
    return [Action(f"x{i}", f"X{i}") for i in range(n)]


def test_eight_items_use_every_key():
    layout = GlobalLayoutEngine(PLUS).compute(actions(8), LayoutState())
    assert layout.mode is LayoutMode.GLOBAL
    assert all(s.kind is SlotKind.ACTION for s in layout.slots)


def test_fewer_items_leave_trailing_keys_empty():
    layout = GlobalLayoutEngine(PLUS).compute(actions(5), LayoutState())
    assert [s.kind for s in layout.slots[5:]] == [SlotKind.EMPTY] * 3


def test_overflow_uses_top_corners_as_scroll_keys():
    layout = GlobalLayoutEngine(PLUS).compute(actions(10), LayoutState())
    assert layout.at(0, 0).kind is SlotKind.SCROLL_PREV
    assert layout.at(3, 0).kind is SlotKind.SCROLL_NEXT
    assert not layout.at(0, 0).enabled and layout.at(3, 0).enabled
    assert layout.at(1, 0).action.id == "x0"
    assert sum(s.kind is SlotKind.ACTION for s in layout.slots) == 6


def test_second_page_holds_the_remainder():
    engine = GlobalLayoutEngine(PLUS)
    state = LayoutState()
    layout = engine.compute(actions(10), state)
    intent = resolve_press(layout, PLUS.index(3, 0))
    assert intent == Scroll(GLOBAL_SCOPE, 1)
    state.apply(intent)
    layout = engine.compute(actions(10), state)
    ids = [s.action.id for s in layout.slots if s.kind is SlotKind.ACTION]
    assert ids == ["x6", "x7", "x8", "x9"]
    assert layout.at(0, 0).enabled and not layout.at(3, 0).enabled


def test_global_actions_carry_no_app():
    layout = GlobalLayoutEngine(PLUS).compute(actions(3), LayoutState())
    assert resolve_press(layout, 0) == RunAction("x0", None)
