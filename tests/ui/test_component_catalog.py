"""The state catalog opens every state it declares (ADR-0017)."""

import pytest
from nicegui import app, ui
from nicegui.testing import User

pytestmark = pytest.mark.nicegui_main_file("dev/component_catalog.py")


def _state_links(user: User) -> list[tuple[str, str]]:
    return [(link.text, link.props["href"]) for link in user.find(ui.link).elements]


async def test_the_index_links_every_state_and_says_the_data_is_fixed(user: User) -> None:
    """ADR-0017: the index has a link per state, named after the component and the state, and warns of fixed data."""
    await user.open("/")
    await user.should_see("Catálogo de estados")
    await user.should_see("Datos fijos de ejemplo: no son los encargos del diseñador.")
    assert ("JobList · nombre largo", "/joblist/nombre-largo") in _state_links(user)
    assert ("HomePage · modo de demostración", "/homepage/modo-de-demostracion") in _state_links(user)


async def test_every_state_of_the_catalog_opens(user: User) -> None:
    """ADR-0017: each state is drawn; a broken one fails the test and is named by its component and state."""
    await user.open("/")
    links = _state_links(user)
    assert links, "the catalog declares no state"
    for name, path in links:
        try:
            response = await user.http_client.get(path)
        except Exception as error:  # Any error while drawing a state fails the test with its name.
            pytest.fail(f"{name} ({path}) could not be drawn: {error!r}")
        assert response.status_code == 200, f"{name} ({path}) could not be drawn: {response.status_code}"
        await user.open(path)
        await user.should_see(name)


async def test_a_state_is_drawn_with_its_data_and_the_theme(user: User) -> None:
    """ADR-0017: the "nombre largo" state of JobList shows the long client name, with the colors of the theme."""
    await user.open("/joblist/nombre-largo")
    [table] = user.find(ui.table).elements
    assert [row["client"] for row in table.rows] == [
        "Estudio de Arquitectura e Interiorismos García, Martínez y Asociados para la Rehabilitación de Viviendas"
    ]
    assert app.config.quasar_config["brand"]["primary"] == "#1f5f8b"


@pytest.mark.nicegui_main_file("main.py")
async def test_the_tool_does_not_show_the_catalog(user: User) -> None:
    """ADR-0017: the catalog is a program apart; the tool answers that its pages do not exist."""
    await user.open("/")
    response = await user.http_client.get("/joblist/nombre-largo")
    assert response.status_code == 404
