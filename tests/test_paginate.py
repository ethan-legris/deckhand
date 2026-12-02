import pytest

from deckhand.layout.paginate import paginate


def test_everything_fits_so_no_scroll_keys():
    result = paginate(["a", "b", "c"], [0, 1, 2, 3, 4], 0, 4)
    assert result.items == ((0, "a"), (1, "b"), (2, "c"))
    assert result.prev_position is None and result.next_position is None
    assert result.page_count == 1


def test_exactly_full_does_not_scroll():
    result = paginate(list("abcde"), [0, 1, 2, 3, 4], 0, 4)
    assert len(result.items) == 5 and result.prev_position is None


def test_overflow_reserves_edge_keys():
    result = paginate(list("abcdefgh"), [0, 1, 2, 3, 4], 0, 4, page=0)
    assert result.items == ((1, "a"), (2, "b"), (3, "c"))
    assert (result.prev_position, result.next_position) == (0, 4)
    assert (result.has_prev, result.has_next) == (False, True)
    assert result.page_count == 3


def test_last_page_is_partial_and_has_no_next():
    result = paginate(list("abcdefgh"), [0, 1, 2, 3, 4], 0, 4, page=2)
    assert result.items == ((1, "g"), (2, "h"))
    assert (result.has_prev, result.has_next) == (True, False)


@pytest.mark.parametrize("page", [-5, 99])
def test_page_is_clamped(page):
    result = paginate(list("abcdefgh"), [0, 1, 2, 3, 4], 0, 4, page=page)
    assert 0 <= result.page < result.page_count


def test_scroll_keys_must_be_available_positions():
    with pytest.raises(ValueError):
        paginate(list("abc"), [0, 1, 2], 0, 9)
    with pytest.raises(ValueError):
        paginate(list("abc"), [0, 1, 2], 1, 1)


def test_no_room_for_content():
    with pytest.raises(ValueError):
        paginate(list("abc"), [0, 1], 0, 1)
