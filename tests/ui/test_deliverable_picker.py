"""Choosing a deliverable type from the catalog, with its description in sight, and adding it."""

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.catalog import DeliverableType
from contractmaker.ui.deliverable_picker import DeliverablePicker

# Neither in alphabetical order nor in the reverse one.
TYPES = (
    DeliverableType("Perspectiva peatonal exterior", "Exterior a una resolución de 2160 px de alto.", ()),
    DeliverableType("Perspectiva de planta con corte superior", "Planta a una resolución de 2160 px de alto.", ()),
    DeliverableType("Perspectiva peatonal interior", "Interior a una resolución de 2160 px de alto.", ()),
)


async def _open_picker(user: User) -> list[DeliverableType]:
    """A picker of TYPES on its own page. Returns the types it asks to add, which grow with each one."""
    added: list[DeliverableType] = []

    @ui.page("/deliverable-picker-check")
    def page() -> None:
        DeliverablePicker(TYPES, on_add=added.append)

    await user.open("/deliverable-picker-check")
    return added


def _select(user: User) -> ui.select:
    [select] = user.find(ui.select).elements
    return select


def _button(user: User) -> ui.button:
    [button] = user.find(kind=ui.button, content="Añadir entregable").elements
    return button


async def test_the_types_are_offered_in_the_order_of_the_catalog(user: User) -> None:
    """RF-9, RF-32: the options are the short names, as the catalog orders them."""
    await _open_picker(user)

    assert _select(user).props["label"] == "Tipo de entregable"
    assert _select(user).options == [each.short_name for each in TYPES]


async def test_nothing_can_be_added_until_a_type_is_chosen(user: User) -> None:
    """RF-9, RNF-2: no type is chosen at first, so the button is disabled and pressing it does nothing."""
    added = await _open_picker(user)

    assert _select(user).value is None
    assert not _button(user).enabled
    user.find(kind=ui.button, content="Añadir entregable").click()

    assert added == []


async def test_choosing_a_type_shows_its_description_and_adds_nothing(user: User) -> None:
    """RF-9, RF-32, RNF-2: each type chosen shows its whole description, and only its own; nothing is added."""
    added = await _open_picker(user)

    for chosen in TYPES:
        _select(user).value = chosen.short_name

        await user.should_see(chosen.description)
        for other in TYPES:
            if other is not chosen:
                await user.should_not_see(other.description)
        assert _button(user).enabled
    assert added == []


@pytest.mark.parametrize("chosen", TYPES, ids=lambda each: each.short_name)
async def test_the_button_adds_the_chosen_type_which_stays_chosen(user: User, chosen: DeliverableType) -> None:
    """RF-9: each press asks for the type chosen, so that pressing again adds another of the same type."""
    added = await _open_picker(user)
    _select(user).value = chosen.short_name

    user.find(kind=ui.button, content="Añadir entregable").click()

    assert added == [chosen]
    assert _select(user).value == chosen.short_name
    assert _button(user).enabled
    user.find(kind=ui.button, content="Añadir entregable").click()
    assert added == [chosen, chosen]
