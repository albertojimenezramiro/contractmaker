"""The interface theme: one place for colors and default looks, and no colors anywhere else (ADR-0017)."""

import re
from collections.abc import Iterator
from copy import copy
from pathlib import Path

import pytest
from nicegui import app, ui
from nicegui.testing import User

from contractmaker.ui.base import DateField
from contractmaker.ui.theme import apply_theme

ROOT = Path(__file__).resolve().parents[2]
SCANNED_DIRS = (ROOT / "contractmaker" / "ui", ROOT / "dev")
THEME_FILE = ROOT / "contractmaker" / "ui" / "theme.py"

_COLOR_NAMES = (
    "slate|gray|grey|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo"
    "|violet|purple|fuchsia|pink|rose|brown|black|white|light-blue|light-green|deep-orange|deep-purple|blue-grey"
)
# Tailwind utilities that take a color, as in "ring-red-500".
_COLOR_UTILITIES = (
    "text|bg|border|ring|fill|stroke|outline|divide|decoration|from|via|to|accent|caret|shadow|placeholder"
)
COLOR_PATTERN = re.compile(
    r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
    r"|\b(?:rgba?|hsla?)\("
    rf"|\b(?:{_COLOR_UTILITIES})-(?:{_COLOR_NAMES})(?:-\d{{1,3}})?\b"
    # A color name given to the color parameter, the color prop or the CSS color property: color="red",
    # .props("color=deep-orange"), .style("color: red"). The semantic names are not in the list.
    rf"|\bcolor\s*[=:]\s*[\"']?(?:{_COLOR_NAMES})(?:-\d{{1,3}})?\b"
)


THEMED_ELEMENTS = (ui.input, ui.number, ui.select, ui.textarea, ui.button, ui.table)


@pytest.fixture(autouse=True)
def restore_the_default_theme() -> Iterator[None]:
    """apply_theme() changes process-wide state; put it back so that other tests see NiceGUI's defaults."""
    brand = copy(app.config.quasar_config["brand"])
    props = {element: copy(element._default_props) for element in THEMED_ELEMENTS}
    yield
    app.config.quasar_config["brand"] = brand
    for element, default_props in props.items():
        element._default_props = default_props


def find_colors(text: str) -> list[tuple[int, str]]:
    """Every literal color or Tailwind/Quasar color class in the text, with its line number."""
    return [
        (number, match.group())
        for number, line in enumerate(text.splitlines(), start=1)
        for match in COLOR_PATTERN.finditer(line)
    ]


@pytest.mark.parametrize(
    ("text", "color"),
    [
        ('ui.label("Error").style("color: #b3261e")', "#b3261e"),
        ('style = "rgb(0, 0, 0)"', "rgb("),
        ('style = "hsl(0, 100%, 40%)"', "hsl("),
        ('classes("text-red-500")', "text-red-500"),
        ('classes("bg-grey-3")', "bg-grey-3"),
        ('classes("border-blue")', "border-blue"),
        ('classes("ring-red-500")', "ring-red-500"),
        ('ui.button("Borrar", color="red")', 'color="red'),
        ('ui.icon("warning", color="orange-8")', 'color="orange-8'),
        ('props("color=deep-orange")', "color=deep-orange"),
        ('style("color: red")', "color: red"),
    ],
)
def test_the_color_finder_finds_literal_colors_and_color_classes(text: str, color: str) -> None:
    """ADR-0017, C-UI-4: literal colors, color classes and color names given to color are found."""
    assert find_colors(f"first line\n{text}\n") == [(2, color)]


def test_the_color_finder_lets_the_semantic_names_pass() -> None:
    """ADR-0017, C-UI-4: the semantic names of the theme are the way to write a color."""
    text = (
        'classes("text-negative bg-primary text-muted")\nui.button("Crear", color="primary")\nprops("color=warning")\n'
    )
    assert find_colors(text) == []


def test_no_color_outside_the_theme() -> None:
    """ADR-0017, C-UI-4: only theme.py writes colors; components and the catalog use the semantic names."""
    found = [
        f"{path.relative_to(ROOT)}:{line}: {color}"
        for directory in SCANNED_DIRS
        for path in sorted(directory.rglob("*.py"))
        if path != THEME_FILE
        for line, color in find_colors(path.read_text(encoding="utf-8"))
    ]
    assert not found, "\n".join(found)


def test_semantic_colors_have_the_values_of_the_guide() -> None:
    """ADR-0017: primary, negative, warning, positive and muted are the colors of the interface guide."""
    apply_theme()
    brand = app.config.quasar_config["brand"]
    assert {name: brand[name] for name in ("primary", "negative", "warning", "positive", "muted")} == {
        "primary": "#1f5f8b",
        "negative": "#b3261e",
        "warning": "#8a5a00",
        "positive": "#2e7d32",
        "muted": "#5f6b76",
    }


@pytest.mark.parametrize(
    ("element", "props"),
    [
        (ui.input, {"outlined", "dense"}),
        (ui.number, {"outlined", "dense"}),
        (ui.select, {"outlined", "dense"}),
        (ui.textarea, {"outlined", "dense"}),
        (ui.button, {"no-caps", "unelevated"}),
        (ui.table, {"flat", "bordered", "dense"}),
    ],
)
async def test_elements_get_the_default_look_of_the_theme(user: User, element: type, props: set[str]) -> None:
    """ADR-0017: fields, buttons and tables created without a look get the one of the guide."""
    apply_theme()

    @ui.page("/theme-check")
    def page() -> None:
        if element is ui.table:
            ui.table(columns=[], rows=[])
        elif element is ui.select:
            ui.select([])
        else:
            element()

    await user.open("/theme-check")
    [created] = user.find(element).elements
    assert props <= {name for name, value in created.props.items() if value is True}


async def test_the_theme_brings_the_rule_of_the_sticky_header(user: User) -> None:
    """ADR-0017, RF-5: the rule, with its color, comes from the theme to every page; components only name the class."""
    apply_theme()

    @ui.page("/theme-check")
    def page() -> None:
        ui.label("any page")

    await user.open("/theme-check")
    response = await user.http_client.get("/theme-check")
    assert ".sticky-header" in response.text
    # Without the maximum height the table has no scroll of its own, and the header would leave with the page.
    assert "max-height: 70vh" in response.text
    assert "position: sticky; top: 0" in response.text


async def test_the_theme_gives_the_links_the_primary_color(user: User) -> None:
    """ADR-0017, RNF-2: NiceGUI paints its links with a fixed blue; every page gets the rule that takes the color of
    the theme."""
    apply_theme()

    @ui.page("/theme-check")
    def page() -> None:
        ui.link("any link", "/")

    await user.open("/theme-check")
    response = await user.http_client.get("/theme-check")
    assert ".nicegui-link { color: var(--q-primary); }" in response.text


async def test_a_date_field_looks_like_the_other_fields(user: User) -> None:
    """ADR-0017: DateField contains a ui.input instead of inheriting from it, so the theme reaches its field too."""
    apply_theme()

    @ui.page("/theme-check")
    def page() -> None:
        DateField("Fecha de comienzo")

    await user.open("/theme-check")
    [field] = user.find(ui.input).elements
    assert {"outlined", "dense"} <= {name for name, value in field.props.items() if value is True}
