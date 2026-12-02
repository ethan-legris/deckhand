from deckhand.core.model import AppDefinition
from deckhand.layout.roster import build_roster


def defs(*ids):
    return [AppDefinition(app_id=i, name=i, icon=i) for i in ids]


def test_pinned_first_in_configured_order_then_running():
    roster = build_roster(defs("a", "b", "c", "d"), running={"d", "a"}, pinned=["c", "a"])
    assert [e.app_id for e in roster] == ["c", "a", "d"]


def test_unpinned_and_not_running_is_hidden():
    roster = build_roster(defs("a", "b"), running=set(), pinned=["a"])
    assert [e.app_id for e in roster] == ["a"]


def test_runtime_flags():
    roster = {e.app_id: e for e in build_roster(defs("a", "b"), {"b"}, ["a", "b"])}
    assert roster["a"].pinned and not roster["a"].running
    assert roster["b"].pinned and roster["b"].running


def test_unknown_pinned_ids_are_ignored_and_duplicates_collapsed():
    roster = build_roster(defs("a"), running=set(), pinned=["ghost", "a", "a"])
    assert [e.app_id for e in roster] == ["a"]
