"""The state catalog opens every state it declares (ADR-0017)."""

import ast
import re
from pathlib import Path

import pytest
from nicegui import app, ui
from nicegui.testing import User

from contractmaker.ui.base import ConfirmDialog

pytestmark = pytest.mark.nicegui_main_file("dev/component_catalog.py")

UI_DIR = Path(__file__).resolve().parents[2] / "contractmaker" / "ui"
STATES_LINE = re.compile(r"^\s*States \(in the state catalog\): (.+)$", re.MULTILINE)


def _state_links(user: User) -> list[tuple[str, str]]:
    return [(link.text, link.props["href"]) for link in user.find(ui.link).elements]


async def test_the_index_links_every_state_and_says_the_data_is_fixed(user: User) -> None:
    """ADR-0017: the index has a link per state, named after the component and the state, and warns of fixed data."""
    await user.open("/")
    await user.should_see("Catálogo de estados")
    await user.should_see("Datos fijos de ejemplo: no son los encargos del diseñador.")
    assert ("JobList · nombre largo", "/joblist/nombre-largo") in _state_links(user)
    assert ("HomePage · modo de demostración", "/homepage/modo-de-demostracion") in _state_links(user)


def _declared_states() -> set[str]:
    """Every "Component · state" that a component of the interface declares in its docstring."""
    declared = set()
    for path in UI_DIR.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ClassDef) and (match := STATES_LINE.search(ast.get_docstring(node) or "")):
                declared |= {f"{node.name} · {state}" for state in re.findall(r'"([^"]+)"', match.group(1))}
    return declared


async def test_the_index_links_the_states_the_components_declare(user: User) -> None:
    """ADR-0017, C-UI-5: the states in the index are those listed in the docstrings of the components, no more and no
    fewer."""
    await user.open("/")
    declared = _declared_states()
    assert declared, "no component declares its states"
    assert {name for name, _ in _state_links(user)} == declared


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


async def test_the_open_state_of_the_confirm_dialog_shows_its_question_and_its_two_buttons(user: User) -> None:
    """ADR-0017, C-UI-5: "abierto" is the dialog open and waiting, not an empty page."""
    await user.open("/confirmdialog/abierto")

    await user.should_see("¿Quitar «Perspectiva peatonal interior» y sus horas? Se pierde su estimación.")
    await user.should_see(kind=ui.button, content="Cancelar")
    await user.should_see(kind=ui.button, content="Quitar")
    # The simulated user also sees the text of a dialog that is closed: it has to be open.
    [dialog] = user.find(ConfirmDialog).elements
    assert dialog._dialog.value


async def test_the_not_saved_state_of_the_contract_generation_shows_its_notice(user: User) -> None:
    """ADR-0017, C-UI-5: "no se ha podido guardar" shows the notice of a PDF that could not be saved."""
    await user.open("/contractgeneration/no-se-ha-podido-guardar")

    await user.should_see("El contrato no se ha generado, porque no se ha podido guardar el PDF.")
    await user.should_see(kind=ui.button, content="Generar contrato")


async def test_the_missing_signature_state_of_the_contract_generation_shows_its_notice(user: User) -> None:
    """RF-30, ADR-0017, C-UI-5: "falta la firma" says that the signature is missing and that a restart is needed."""
    await user.open("/contractgeneration/falta-la-firma")

    await user.should_see("Falta tu firma, «firma.png», en tu directorio de configuración.")
    await user.should_see("reinicia la herramienta")
    await user.should_see(kind=ui.button, content="Generar contrato")


async def test_the_changed_elsewhere_state_of_the_contract_generation_shows_its_notice(user: User) -> None:
    """ADR-0017, C-UI-5: "cambiado en otra ventana" shows the notice of a page left behind."""
    await user.open("/contractgeneration/cambiado-en-otra-ventana")

    await user.should_see("El encargo ha cambiado en otra ventana.")
    await user.should_see(kind=ui.button, content="Generar contrato")


async def test_the_not_saved_state_of_the_pdf_generated_notice_shows_its_notice(user: User) -> None:
    """ADR-0017, C-UI-5: "no se ha podido guardar" shows the notice of a job that could not be put back "en
    preparación"."""
    await user.open("/pdfgeneratednotice/no-se-ha-podido-guardar")

    await user.should_see("El encargo no se ha puesto en preparación, porque no se ha podido guardar.")
    await user.should_see(kind=ui.button, content="Poner en preparación")
