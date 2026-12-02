import pytest

from deckhand.core.model import Slot, SlotKind
from deckhand.demo import SCENARIOS, render_scenario
from deckhand.devices.base import MK2_SPEC, PLUS_SPEC
from deckhand.devices.virtual import VirtualDeck
from deckhand.render.keys import KeyRenderer


@pytest.mark.parametrize("kind", list(SlotKind))
def test_every_slot_kind_renders_at_the_requested_size(kind):
    image = KeyRenderer(72).render_slot(Slot(kind=kind))
    assert image.size == (72, 72)


def test_unknown_glyph_falls_back_to_label_without_crashing():
    from deckhand.core.model import Action

    slot = Slot(SlotKind.ACTION, app_id="x", action=Action("z", "Some long label here"))
    assert KeyRenderer(120).render_slot(slot).size == (120, 120)


def test_virtual_deck_validates_input():
    deck = VirtualDeck(MK2_SPEC)
    with pytest.raises(IndexError):
        deck.set_key_image(15, KeyRenderer(72).render_slot(Slot()))
    with pytest.raises(ValueError):
        deck.set_key_image(0, KeyRenderer(120).render_slot(Slot()))


def test_virtual_deck_press_reports_press_then_release():
    deck = VirtualDeck(PLUS_SPEC)
    events = []
    deck.on_key(lambda index, pressed: events.append((index, pressed)))
    deck.press(3)
    assert events == [(3, True), (3, False)]


@pytest.mark.parametrize("name", list(SCENARIOS))
def test_demo_scenarios_render(name):
    image = render_scenario(name, scale=1)
    assert image.width > 100 and image.height > 100
