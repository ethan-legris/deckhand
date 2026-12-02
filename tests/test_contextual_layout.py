import pytest

from deckhand.core.intents import Launch, Noop, RunAction, Scroll, Select
from deckhand.core.model import Grid, LayoutMode, SlotKind
from deckhand.layout import ContextualLayoutEngine, LayoutState, resolve_press
from helpers import make_app

MK2 = Grid(5, 3)


@pytest.fixture
def engine():
    return ContextualLayoutEngine(MK2)


def kinds(layout, row):
    return [layout.at(c, row).kind for c in range(MK2.cols)]


# -- inline mode ---------------------------------------------------------------------


def test_one_running_app_uses_one_row_left_aligned(engine):
    layout = engine.compute([make_app("discord", 4)], LayoutState())
    assert layout.mode is LayoutMode.INLINE
    assert kinds(layout, 0) == [SlotKind.ACTION] * 4 + [SlotKind.EMPTY]
    assert kinds(layout, 1) == [SlotKind.EMPTY] * 5


def test_three_apps_stay_inline_one_row_each(engine):
    apps = [make_app(n) for n in ("a", "b", "c")]
    layout = engine.compute(apps, LayoutState())
    assert layout.mode is LayoutMode.INLINE
    assert [layout.at(0, r).app_id for r in range(3)] == ["a", "b", "c"]


def test_pinned_but_closed_app_is_a_lone_launcher_icon(engine):
    layout = engine.compute([make_app("steam", running=False, pinned=True)], LayoutState())
    slot = layout.at(0, 0)
    assert slot.kind is SlotKind.APP and not slot.running
    assert kinds(layout, 0)[1:] == [SlotKind.EMPTY] * 4
    assert resolve_press(layout, 0) == Launch("steam")


def test_more_than_five_features_turn_edges_into_arrows(engine):
    layout = engine.compute([make_app("big", 8)], LayoutState())
    row = kinds(layout, 0)
    assert row[0] is SlotKind.SCROLL_PREV and row[4] is SlotKind.SCROLL_NEXT
    assert row[1:4] == [SlotKind.ACTION] * 3
    assert not layout.at(0, 0).enabled and layout.at(4, 0).enabled


def test_exactly_five_features_need_no_arrows(engine):
    layout = engine.compute([make_app("five", 5)], LayoutState())
    assert kinds(layout, 0) == [SlotKind.ACTION] * 5


def test_scrolling_through_pages(engine):
    state = LayoutState()
    apps = [make_app("big", 8)]
    layout = engine.compute(apps, state)
    intent = resolve_press(layout, MK2.index(4, 0))
    assert intent == Scroll("big", 1)
    state.apply(intent)
    layout = engine.compute(apps, state)
    assert layout.at(1, 0).action.id == "big.3"
    assert layout.at(0, 0).enabled and layout.at(4, 0).enabled
    # pressing a disabled arrow does nothing
    state.apply(Scroll("big", 1))
    layout = engine.compute(apps, state)
    assert not layout.at(4, 0).enabled
    assert resolve_press(layout, MK2.index(4, 0)) == Noop()


def test_page_state_is_kept_per_application(engine):
    state = LayoutState(pages={"a": 1})
    layout = engine.compute([make_app("a", 8), make_app("b", 8)], state)
    assert layout.at(1, 0).action.id == "a.3"
    assert layout.at(1, 1).action.id == "b.0"


# -- picker mode ---------------------------------------------------------------------


def four_apps():
    return [
        make_app("a"),
        make_app("b"),
        make_app("c", running=False, pinned=True),
        make_app("d"),
    ]


def test_four_apps_switch_to_picker_mode(engine):
    layout = engine.compute(four_apps(), LayoutState())
    assert layout.mode is LayoutMode.PICKER
    assert [layout.slots[i].app_id for i in range(4)] == ["a", "b", "c", "d"]
    assert all(layout.slots[i].kind is SlotKind.APP for i in range(4))


def test_picker_defaults_to_first_running_app(engine):
    layout = engine.compute(four_apps(), LayoutState())
    assert layout.slots[0].selected
    assert layout.at(0, 2).action.id == "a.0"


def test_picker_shows_features_of_the_selected_app_only(engine):
    state = LayoutState(selected_app="d")
    layout = engine.compute(four_apps(), state)
    assert layout.slots[3].selected and not layout.slots[0].selected
    assert {layout.at(c, 2).app_id for c in range(3)} == {"d"}
    assert kinds(layout, 1) == [SlotKind.EMPTY] * 5


def test_closed_app_cannot_be_selected_and_falls_back(engine):
    layout = engine.compute(four_apps(), LayoutState(selected_app="c"))
    assert layout.slots[0].selected and not layout.slots[2].selected


def test_pressing_icons(engine):
    layout = engine.compute(four_apps(), LayoutState())
    assert resolve_press(layout, 1) == Select("b")
    assert resolve_press(layout, 2) == Launch("c")
    assert resolve_press(layout, MK2.index(0, 2)) == RunAction("a.0", "a")
    assert resolve_press(layout, 4) == Noop()


def test_picker_feature_row_scrolls_too(engine):
    apps = [make_app("a", 8), make_app("b"), make_app("c"), make_app("d")]
    layout = engine.compute(apps, LayoutState())
    assert layout.at(0, 2).kind is SlotKind.SCROLL_PREV
    assert layout.at(4, 2).kind is SlotKind.SCROLL_NEXT


def test_picker_with_no_running_app_has_empty_feature_row(engine):
    apps = [make_app(n, running=False, pinned=True) for n in "abcd"]
    layout = engine.compute(apps, LayoutState())
    assert all(s.kind is SlotKind.EMPTY for s in layout.slots[10:])
    assert not any(s.selected for s in layout.slots)


def test_overflowing_apps_are_counted_not_crashed(engine):
    apps = [make_app(f"app{i}") for i in range(13)]
    layout = engine.compute(apps, LayoutState())
    assert layout.hidden_apps == 3
    assert sum(s.kind is SlotKind.APP for s in layout.slots) == 10


def test_selection_on_hidden_app_falls_back_to_visible(engine):
    apps = [make_app(f"app{i}") for i in range(13)]
    layout = engine.compute(apps, LayoutState(selected_app="app12"))
    assert layout.slots[0].selected


def test_empty_roster(engine):
    layout = engine.compute([], LayoutState())
    assert all(s.kind is SlotKind.EMPTY for s in layout.slots)


# -- construction --------------------------------------------------------------------


def test_invalid_grids_are_rejected():
    with pytest.raises(ValueError):
        ContextualLayoutEngine(Grid(2, 3))
    with pytest.raises(ValueError):
        ContextualLayoutEngine(Grid(5, 1))
    with pytest.raises(ValueError):
        ContextualLayoutEngine(MK2, max_inline_apps=4)
