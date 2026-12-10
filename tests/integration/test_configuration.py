"""Configuration in TOML: the sample files, loading, validation and block fallback (ADR-0009)."""

import shutil
from decimal import Decimal
from pathlib import Path

import pytest

from contractmaker.configuration.loader import ConfigurationError, load_configuration

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"


@pytest.fixture
def example_dir(tmp_path: Path) -> Path:
    """A copy of the sample configuration, to edit it."""
    return Path(shutil.copytree(SAMPLE_DIR, tmp_path / "example"))


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_sample_designer_data_and_signature_are_loaded() -> None:
    """ADR-0009, RF-33: with nothing configured, the fictitious designer and signature are used."""
    configuration = load_configuration(None, SAMPLE_DIR)

    designer = configuration.designer
    assert designer.name == "Alex Ejemplo García"
    assert designer.email == "alex.ejemplo@example.com"
    assert designer.iban == "ES00 0000 0000 0000 0000 0000"
    assert designer.signature is not None
    assert designer.signature.startswith(b"\x89PNG")
    assert configuration.warnings == ()


def test_sample_catalog_has_category_140_with_its_exact_rates() -> None:
    """ADR-0009, RF-32, RF-33: the 12 work orders of the template, with their texts and rates."""
    [category] = load_configuration(None, SAMPLE_DIR).catalog.categories

    assert (category.code, category.name) == ("140", "Imagen estática, render")
    assert [(order.code, order.description, order.rate) for order in category.work_orders] == [
        ("140-100", "Render - Dirección creativa", Decimal("22.00")),
        ("140-101", "Render – Opciones de perspectiva", Decimal("22.00")),
        ("140-102", "Render – Creación y configuración de escena", Decimal("22.00")),
        ("140-103", "Render – Configuración de iluminación", Decimal("22.00")),
        ("140-104", "Render – Búsqueda y ubicación de mobiliario/sanitarios imprescindibles", Decimal("22.00")),
        ("140-105", "Render – Búsqueda y ubicación de complementos de decoración interior", Decimal("22.00")),
        ("140-106", "Render – Complementos de ambientación exterior", Decimal("22.00")),
        ("140-107", "Render – Adquisición de mapas o texturas", Decimal("0.00")),
        ("140-108", "Render – Configuración de materiales", Decimal("22.00")),
        ("140-109", "Render – Configuración de efectos", Decimal("22.00")),
        ("140-110", "Render – Renderizado", Decimal("7.00")),
        ("140-111", "Render – Postproducción y generación de entregables", Decimal("22.00")),
    ]


def test_sample_catalog_has_a_deliverable_type_and_two_documents() -> None:
    """ADR-0009, RF-33: one deliverable type with its default work orders and two kinds of documentation."""
    catalog = load_configuration(None, SAMPLE_DIR).catalog

    [deliverable] = catalog.deliverable_types
    assert deliverable.short_name == "Perspectiva peatonal interior"
    assert deliverable.description.startswith("Perspectiva peatonal interior a una resolución de 2160 px de alto")
    assert deliverable.description.endswith("mediante un fichero *.JPG.")
    assert deliverable.default_work_orders == tuple(f"140-{number}" for number in range(100, 112))
    plan, elevation = catalog.required_documents
    assert plan.description.startswith("Plano arquitectónico ortogonal de planta a escala conocida")
    assert elevation.description.startswith("Plano arquitectónico ortogonal de alzado a escala conocida")


@pytest.mark.parametrize(("written", "rate"), [("22.10", "22.10"), ("7", "7.00")])
def test_rates_are_read_as_exact_decimals(example_dir: Path, written: str, rate: str) -> None:
    """ADR-0009, ADR-0012: neither a rate with decimals nor a whole one goes through a float."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", f"tarifa = {written}")

    order = load_configuration(None, example_dir).catalog.categories[0].work_orders[0]

    assert isinstance(order.rate, Decimal)
    assert order.rate == Decimal(rate)


def _errors(example_dir: Path) -> tuple[str, ...]:
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(None, example_dir)
    return caught.value.errors


def test_syntax_error_names_the_file_and_the_line(example_dir: Path) -> None:
    """ADR-0009, RNF-10: a broken file says which one and where, in Spanish."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = ")

    [error] = _errors(example_dir)

    assert "catalogos.toml, línea 12, columna" in error
    assert "error de sintaxis" in error
    assert "punto" not in error


def test_decimal_comma_explains_that_decimals_use_a_point(example_dir: Path) -> None:
    """ADR-0009, RNF-10: 22,10 is the usual mistake, and the message says how to write it."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = 22,10")

    [error] = _errors(example_dir)

    assert "catalogos.toml, línea 12" in error
    assert "los decimales se escriben con punto: 22.10, no 22,10" in error


def test_file_that_is_not_utf8_is_explained(example_dir: Path) -> None:
    """ADR-0009: a file saved with another encoding is an error, not a crash."""
    (example_dir / "disenador.toml").write_bytes('nombre = "Alex García"\n'.encode("latin-1"))

    [error] = _errors(example_dir)

    assert "disenador.toml" in error
    assert "UTF-8" in error


@pytest.mark.parametrize(
    ("file", "old", "new", "expected"),
    [
        pytest.param(
            "catalogos.toml",
            '"140-111",\n]',
            '"140-111", "140-199",\n]',
            "tipo de entregable «Perspectiva peatonal interior»: la orden habitual 140-199 no está",
            id="unknown default work order",
        ),
        pytest.param(
            "catalogos.toml",
            'codigo = "140-101"',
            'codigo = "140-100"',
            "el código de orden 140-100 está repetido",
            id="repeated code",
        ),
        pytest.param(
            "catalogos.toml",
            'codigo = "140-101"',
            'codigo = "1400-101"',
            "orden 1400-101: su código tiene que empezar por «140-»",
            id="code of another category",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = -1",
            "orden 140-100: la tarifa -1 no puede ser negativa",
            id="negative rate",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = 22.105",
            "orden 140-100: la tarifa 22.105 admite como mucho 2 decimales",
            id="too many decimals",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = nan",
            "orden 140-100: la tarifa NaN tiene que ser un número",
            id="not a number",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            'tarifa = "22.00"',
            "orden 140-100: «tarifa» tiene que ser un número, sin comillas",
            id="rate between quotes",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = true",
            "orden 140-100: «tarifa» tiene que ser un número",
            id="boolean rate",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00\n",
            "",
            "orden 140-100: falta «tarifa»",
            id="missing rate",
        ),
        pytest.param(
            "catalogos.toml",
            'codigo = "140"',
            "codigo = 140",
            "categoría n.º 1: «codigo» tiene que ser un texto entre comillas",
            id="number as category code",
        ),
        pytest.param(
            "catalogos.toml",
            'codigo = "140-100"\n',
            "",
            "orden n.º 1 de la categoría 140: falta «codigo»",
            id="missing order code",
        ),
        pytest.param(
            "catalogos.toml",
            'nombre_corto = "Perspectiva peatonal interior"',
            'nombre_corto = " "',
            "tipo de entregable n.º 1: «nombre_corto» está vacío",
            id="blank short name",
        ),
        pytest.param(
            "catalogos.toml",
            "ordenes_habituales = [",
            "otra_cosa = [",
            "tipo de entregable «Perspectiva peatonal interior»: falta «ordenes_habituales»",
            id="missing default work orders",
        ),
        pytest.param(
            "catalogos.toml",
            '"140-100", ',
            "140, ",
            "«ordenes_habituales» tiene que ser una lista de códigos entre comillas",
            id="number among the default work orders",
        ),
        pytest.param(
            "disenador.toml",
            'nombre = "Alex Ejemplo García"',
            'nombre = ""',
            "«nombre» está vacío",
            id="empty name",
        ),
        pytest.param(
            "disenador.toml",
            'email = "alex.ejemplo@example.com"',
            'email = ""',
            "«email» está vacío",
            id="empty email",
        ),
        pytest.param(
            "disenador.toml",
            'iban = "ES00 0000 0000 0000 0000 0000"',
            "",
            "falta «iban»",
            id="missing iban",
        ),
    ],
)
def test_wrong_content_says_which_file_which_element_and_what(
    example_dir: Path, file: str, old: str, new: str, expected: str
) -> None:
    """ADR-0009, RNF-10: every content rule has its message, in Spanish."""
    _replace(example_dir / file, old, new)

    errors = _errors(example_dir)

    assert any(file in error and expected in error for error in errors), errors


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("", ["falta [[categoria]]", "falta [[entregable]]", "falta [[documentacion]]"]),
        (
            'categoria = "140"\nentregable = []\ndocumentacion = [1]',
            ["falta [[categoria]]", "falta [[entregable]]", "falta [[documentacion]]"],
        ),
        ('[[categoria]]\ncodigo = "140"\nnombre = "Imagen"', ["categoría 140: falta [[categoria.orden]]"]),
    ],
    ids=["empty file", "wrong types", "category without work orders"],
)
def test_missing_sections_are_reported(example_dir: Path, content: str, expected: list[str]) -> None:
    """ADR-0009: each of the three lists, and the work orders of each category, are required."""
    (example_dir / "catalogos.toml").write_text(content, encoding="utf-8")

    errors = "\n".join(_errors(example_dir))

    for message in expected:
        assert message in errors


def test_several_errors_are_reported_together(example_dir: Path) -> None:
    """ADR-0009: all the errors of a file, and of the other one, can be fixed in one go."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = -1")
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = 22.105")
    _replace(example_dir / "disenador.toml", 'nombre = "Alex Ejemplo García"', 'nombre = ""')

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(None, example_dir)

    assert len(caught.value.errors) == 3
    assert str(caught.value) == "\n".join(caught.value.errors)


def test_file_that_cannot_be_read_is_explained(example_dir: Path) -> None:
    """ADR-0009: a missing file is a message, not a crash."""
    (example_dir / "catalogos.toml").unlink()

    [error] = _errors(example_dir)

    assert "catalogos.toml: no se puede leer" in error
