"""Configuration in TOML: the sample files, loading, validation and block fallback (ADR-0009)."""

import shutil
from decimal import Decimal
from pathlib import Path

import pytest

from contractmaker.configuration.loader import Configuration, ConfigurationError, load_configuration
from contractmaker.domain.designer import SignatureProblem
from tests.png_files import GRAYSCALE, png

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
    assert isinstance(designer.signature, bytes)
    assert designer.signature.startswith(b"\x89PNG")
    assert configuration.warnings == ()


def test_sample_catalog_has_the_7_categories_of_the_template_in_order() -> None:
    """ADR-0009, RF-32: the categories 100 to 160 of the budget template, with their names starting with a capital."""
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories

    assert [(category.code, category.name) for category in categories] == [
        ("100", "Misc"),
        ("110", "Presupuestos y contratos"),
        ("120", "Reuniones, citas, llamadas con clientes"),
        ("130", "Modelado arquitectónico e interiorismo"),
        ("140", "Imagen estática, render"),
        ("150", "Modelado de mobiliario"),
        ("160", "Documentación técnica"),
    ]


def test_sample_catalog_has_the_29_work_orders_of_the_template_with_their_exact_rates() -> None:
    """ADR-0009, RF-32, RF-33: one by one, the code, the description and the rate of the template. The template gives
    the 110-101 to "Presupuestos – presupuesto para futuro cliente"; only the copy of the sheet of the example 20240024
    repeats the 110-100 (H-57)."""
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories

    assert [
        (category.code, [(order.code, order.description, order.rate) for order in category.work_orders])
        for category in categories
    ] == [
        ("100", [("100-100", "Misc – Costes fijos de negocio", Decimal("0.00"))]),
        (
            "110",
            [
                ("110-100", "Presupuestos – misc", Decimal("0.00")),
                ("110-101", "Presupuestos – presupuesto para futuro cliente", Decimal("0.00")),
            ],
        ),
        (
            "120",
            [
                ("120-100", "Reuniones – llamada telefónica de/a cliente", Decimal("22.00")),
                ("120-101", "Reuniones – reunión en persona con cliente", Decimal("22.00")),
                ("120-102", "Reuniones – reunión/presentación telemática con cliente", Decimal("22.00")),
            ],
        ),
        (
            "130",
            [
                ("130-100", "Modelado arquitectónico – Dirección creativa", Decimal("22.00")),
                ("130-101", "Modelado arquitectónico - Toma de medidas, planos, bocetos, fotos", Decimal("22.00")),
                ("130-102", "Modelado arquitectónico – Modelado ortogonal", Decimal("22.00")),
                ("130-103", "Modelado arquitectónico – Modelado orgánico", Decimal("22.00")),
            ],
        ),
        (
            "140",
            [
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
            ],
        ),
        (
            "150",
            [
                ("150-100", "Modelado mobiliario – Dirección creativa", Decimal("22.00")),
                ("150-101", "Modelado mobiliario – Toma de medidas, planos, bocetos, fotos", Decimal("22.00")),
                ("150-102", "Modelado mobiliario – Modelado ortogonal", Decimal("22.00")),
                ("150-103", "Modelado mobiliario – Modelado orgánico", Decimal("22.00")),
                ("150-104", "Modelado mobiliario – Adquisición de modelos 3D", Decimal("0.00")),
            ],
        ),
        (
            "160",
            [
                ("160-100", "Doc técnica - Creación de plantas y alzados simples", Decimal("22.00")),
                ("160-101", "Doc técnica – Creación de plantas y alzados acotados", Decimal("22.00")),
            ],
        ),
    ]


def test_sample_work_order_codes_are_not_repeated() -> None:
    """ADR-0009, RF-32: the 29 codes are different and each one starts with the code of its category."""
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories

    codes = [order.code for category in categories for order in category.work_orders]
    assert len(codes) == 29
    assert len(set(codes)) == 29
    assert all(order.code.startswith(f"{category.code}-") for category in categories for order in category.work_orders)


def test_sample_catalog_has_the_8_deliverable_types_of_the_template() -> None:
    """ADR-0009, RF-32, RF-33: their short names and whole descriptions, in the order of the template.

    The template writes "*JPG" in the one with "iluminación artificial nocturna"; the catalog corrects it.
    """
    deliverable_types = load_configuration(None, SAMPLE_DIR).catalog.deliverable_types

    assert [(each.short_name, each.description) for each in deliverable_types] == [
        (
            "Perspectiva peatonal exterior",
            "Perspectiva peatonal exterior a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal interior",
            "Perspectiva peatonal interior a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal interior con iluminación diurna",
            "Perspectiva peatonal interior con iluminación diurna a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal interior con iluminación artificial nocturna",
            "Perspectiva peatonal interior con iluminación artificial nocturna a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal interior con iluminación diurna y artificial",
            "Perspectiva peatonal interior con iluminación diurna y artificial a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal exterior con iluminación diurna",
            "Perspectiva peatonal exterior con iluminación diurna a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva peatonal exterior con iluminación nocturna",
            "Perspectiva peatonal exterior con iluminación nocturna a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
        (
            "Perspectiva de planta con corte superior",
            "Perspectiva de planta con corte superior a una resolución de 2160 px de alto "
            "y una relación de aspecto a decidir con el cliente, que se entregará en soporte digital "
            "mediante un fichero *.JPG.",
        ),
    ]


def test_sample_short_names_are_the_start_of_their_descriptions() -> None:
    """ADR-0009, RF-32: the short name is the description up to "a una resolución"."""
    for deliverable_type in load_configuration(None, SAMPLE_DIR).catalog.deliverable_types:
        start, separator, _ = deliverable_type.description.partition(" a una resolución")
        assert separator
        assert deliverable_type.short_name == start


def test_sample_deliverable_types_have_all_the_work_orders_as_default() -> None:
    """ADR-0009, RF-32, RF-33, RF-41: the default work orders of each type go from 140-100 to 140-111, complete."""
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    category = next(each for each in catalog.categories if each.code == "140")

    assert len(catalog.deliverable_types) == 8
    for deliverable_type in catalog.deliverable_types:
        assert deliverable_type.default_work_orders == category.work_orders
        assert [order.code for order in deliverable_type.default_work_orders] == [
            f"140-{number}" for number in range(100, 112)
        ]


def test_sample_work_orders_know_their_place_in_the_catalog() -> None:
    """ADR-0009, RF-41: the 29 work orders are in the places 1 to 29, counted from 1, so the 140-100 is the 11th and
    the 140-111 the 22nd."""
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories

    work_orders = [order for category in categories for order in category.work_orders]
    assert [order.position for order in work_orders] == list(range(1, 30))
    category_140 = next(each for each in categories if each.code == "140")
    assert [order.position for order in category_140.work_orders] == list(range(11, 23))


def test_the_default_work_orders_of_a_type_are_the_ones_of_the_file(example_dir: Path) -> None:
    """ADR-0009, RF-41: with a catalog of its own, a type brings the description and rate the file gives them."""
    catalog = example_dir / "catalogos.toml"
    _replace(catalog, 'descripcion = "Render – Renderizado"', 'descripcion = "Render – Renderizado final"')
    _replace(catalog, "tarifa = 7.00", "tarifa = 7.50")
    text = catalog.read_text(encoding="utf-8")
    start = text.index("ordenes_habituales = [")
    end = text.index("]", start) + 1
    catalog.write_text(text[:start] + 'ordenes_habituales = ["140-110", "140-100"]' + text[end:], encoding="utf-8")

    first_type = load_configuration(None, example_dir).catalog.deliverable_types[0]

    assert [(order.code, order.description, order.rate) for order in first_type.default_work_orders] == [
        ("140-110", "Render – Renderizado final", Decimal("7.50")),
        ("140-100", "Render - Dirección creativa", Decimal("22.00")),
    ]


def test_positions_follow_the_file_across_categories_and_not_the_codes(example_dir: Path) -> None:
    """ADR-0009, RF-41: the position counts every work order of the file, category after category, in the order in
    which they are written, whatever their codes; the order of the default work orders of a type does not count."""
    catalog = example_dir / "catalogos.toml"
    parts = catalog.read_text(encoding="utf-8").split("[[categoria.orden]]\n")
    # Swaps the 140-101 and the 140-102.
    first, second = (
        next(index for index, part in enumerate(parts) if f'"{code}"' in part) for code in ("140-101", "140-102")
    )
    parts[first], parts[second] = parts[second], parts[first]
    text = "[[categoria.orden]]\n".join(parts)
    other_category = (
        '[[categoria]]\ncodigo = "170"\nnombre = "Otra"\n\n'
        '[[categoria.orden]]\ncodigo = "170-100"\ndescripcion = "Otra orden"\ntarifa = 1.00\n\n[[entregable]]\n'
    )
    catalog.write_text(text.replace("[[entregable]]\n", other_category, 1), encoding="utf-8")

    catalog_read = load_configuration(None, example_dir).catalog

    work_orders = [order for category in catalog_read.categories for order in category.work_orders]
    assert [(order.code, order.position) for order in work_orders][9:13] == [
        ("130-103", 10),
        ("140-100", 11),
        ("140-102", 12),
        ("140-101", 13),
    ]
    assert work_orders[-1].code == "170-100"
    assert work_orders[-1].position == 30
    # A type brings them as its list says, each with the position it has in the catalog.
    brought = catalog_read.deliverable_types[0].default_work_orders
    assert [(order.code, order.position) for order in brought][:3] == [
        ("140-100", 11),
        ("140-101", 13),
        ("140-102", 12),
    ]


def test_sample_catalog_has_the_6_kinds_of_documentation_of_the_template() -> None:
    """ADR-0009, RF-32, RF-33: their whole descriptions, in the order of the template."""
    documents = load_configuration(None, SAMPLE_DIR).catalog.required_document_types

    assert [(each.position, each.description) for each in documents] == [
        (
            1,
            "Plano arquitectónico ortogonal de planta a escala conocida con todos los elementos constructivos del "
            "espacio a representar, preferentemente. En su defecto, esquema de planta con todas las acotaciones y "
            "medidas necesarias para representar el espacio",
        ),
        (
            2,
            "Plano arquitectónico ortogonal de alzado a escala conocida con todos los elementos constructivos del "
            "espacio a representar, preferentemente. En su defecto, esquema de alzado con todas las acotaciones y "
            "medidas necesarias para representar el espacio",
        ),
        (
            3,
            "Detalle de los materiales utilizados para el suelo, paredes y techo, si aplican (material, tipo, patrón, "
            "medida, color y cualquier detalle que deba ser fielmente representado)",
        ),
        (4, "Detalle de forma, medidas, materiales y colores de elementos de fontanería, sanitarios y grifería"),
        (
            5,
            "Esquemas acotados con las medidas, forma, materiales y colores de todo el mobiliario específico que deba "
            "ser representado",
        ),
        (6, "Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas"),
    ]


def test_the_positions_of_the_documentation_follow_the_order_of_the_file(example_dir: Path) -> None:
    """RF-12, ADR-0009: each kind of documentation has the position it has in the file, counted from 1, so that moving
    one to the top of the file makes it the first."""
    catalog_file = example_dir / "catalogos.toml"
    _replace(catalog_file, "[[documentacion]]", '[[documentacion]]\ndescripcion = "Fotografías"\n\n[[documentacion]]')

    documents = load_configuration(None, example_dir).catalog.required_document_types

    assert [each.position for each in documents] == list(range(1, len(documents) + 1))
    assert documents[0].description == "Fotografías"
    assert documents[1].description.startswith("Plano arquitectónico ortogonal de planta")


@pytest.mark.parametrize(("written", "rate"), [("22.10", "22.10"), ("7", "7.00")])
def test_rates_are_read_as_exact_decimals(example_dir: Path, written: str, rate: str) -> None:
    """ADR-0009, ADR-0012: neither a rate with decimals nor a whole one goes through a float."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", f"tarifa = {written}")

    categories = load_configuration(None, example_dir).catalog.categories
    # The first rate of 22.00 in the file is the one of the 120-100.
    order = next(each for category in categories for each in category.work_orders if each.code == "120-100")

    assert isinstance(order.rate, Decimal)
    assert order.rate == Decimal(rate)


def _errors(example_dir: Path) -> tuple[str, ...]:
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(None, example_dir)
    return caught.value.errors


def _write_documentation(example_dir: Path, *descriptions: str) -> Path:
    """The sample catalog with these kinds of documentation instead of its own."""
    catalog_file = example_dir / "catalogos.toml"
    content = catalog_file.read_text(encoding="utf-8")
    entries = "".join(f'[[documentacion]]\ndescripcion = "{each}"\n\n' for each in descriptions)
    catalog_file.write_text(content[: content.index("[[documentacion]]")] + entries, encoding="utf-8")
    return catalog_file


@pytest.mark.parametrize(
    ("descriptions", "repeated"),
    [
        (("Planos", "Alzados", "Planos"), [3]),
        (("Planos", "Planos", "Alzados", "Planos"), [2, 4]),
    ],
    ids=["the third like the first", "three alike"],
)
def test_a_repeated_documentation_description_names_both_kinds(
    example_dir: Path, descriptions: tuple[str, ...], repeated: list[int]
) -> None:
    """RF-12, RF-33, ADR-0009: the description is what tells a kind of documentation from another, so a repeated one is
    an error with the file, the number of the kind that repeats it and that of the first one that has it."""
    catalog_file = _write_documentation(example_dir, *descriptions)

    assert _errors(example_dir) == tuple(
        f"{catalog_file}: el tipo de documentación n.º {number} repite la descripción del n.º 1" for number in repeated
    )


def test_empty_documentation_descriptions_are_not_reported_as_repeated(example_dir: Path) -> None:
    """RF-33, ADR-0009: two empty descriptions are only two empty ones."""
    catalog_file = _write_documentation(example_dir, "", "")

    assert _errors(example_dir) == tuple(
        f"{catalog_file}: tipo de documentación n.º {number}: «descripcion» está vacío" for number in (1, 2)
    )


def test_syntax_error_names_the_file_and_the_line(example_dir: Path) -> None:
    """ADR-0009, RNF-10: a broken file says which one and where, in Spanish."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = ")

    [error] = _errors(example_dir)

    assert "catalogos.toml, línea 35, columna" in error
    assert error.endswith("error de sintaxis")
    assert "punto" not in error


def test_decimal_comma_explains_that_decimals_use_a_point(example_dir: Path) -> None:
    """ADR-0009, RNF-10: 22,10 is the usual mistake, and the message says how to write it."""
    _replace(example_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = 22,10")

    [error] = _errors(example_dir)

    assert "catalogos.toml, línea 35" in error
    assert error.endswith("error de sintaxis; los decimales se escriben con punto: 22.10, no 22,10")


def test_file_that_is_not_utf8_is_explained(example_dir: Path) -> None:
    """ADR-0009: a file saved with another encoding is an error, not a crash."""
    (example_dir / "disenador.toml").write_bytes('nombre = "Alex García"\n'.encode("latin-1"))

    [error] = _errors(example_dir)

    assert "disenador.toml" in error
    assert "UTF-8" in error


@pytest.mark.parametrize(
    "content",
    [
        pytest.param("tarifa = 1" + "0" * 5000 + "\n", id="integer with too many digits"),
        pytest.param("tarifa = " + "[" * 100_000 + "]" * 100_000 + "\n", id="arrays nested too deep"),
    ],
)
def test_content_that_cannot_be_interpreted_is_explained(example_dir: Path, content: str) -> None:
    """ADR-0009: valid TOML that Python cannot turn into values is an error with the file, not a crash."""
    (example_dir / "catalogos.toml").write_text(content, encoding="utf-8")

    assert _errors(example_dir) == (f"{example_dir / 'catalogos.toml'}: el contenido no se puede interpretar",)


@pytest.mark.parametrize(
    ("file", "old", "new", "expected"),
    [
        pytest.param(
            "catalogos.toml",
            '"140-111",\n]\n\n[[documentacion]]',
            '"140-111", "140-199",\n]\n\n[[documentacion]]',
            "tipo de entregable «Perspectiva de planta con corte superior»: la orden habitual 140-199 no está",
            id="unknown default work order in the last type",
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
            "[[entregable]]\n",
            '[[categoria]]\ncodigo = "140"\nnombre = "Otra"\n\n'
            '[[categoria.orden]]\ncodigo = "140-200"\ndescripcion = "Otra"\ntarifa = 1.00\n\n[[entregable]]\n',
            "el código de categoría 140 está repetido",
            id="repeated category code",
        ),
        pytest.param(
            "catalogos.toml",
            '"140-111",\n]',
            '"140-111", "140-100",\n]',
            "tipo de entregable «Perspectiva peatonal exterior»: la orden habitual 140-100 está repetida",
            id="repeated default work order",
        ),
        pytest.param(
            "catalogos.toml",
            "[[documentacion]]\n",
            '[[entregable]]\nnombre_corto = "Perspectiva peatonal interior"\ndescripcion = "Otra"\n'
            "ordenes_habituales = []\n\n[[documentacion]]\n",
            "el tipo de entregable «Perspectiva peatonal interior» está repetido",
            id="repeated deliverable type",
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
            "orden 120-100: la tarifa -1 no puede ser negativa",
            id="negative rate",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = 22.105",
            "orden 120-100: la tarifa 22.105 admite como mucho 2 decimales",
            id="too many decimals",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = nan",
            "orden 120-100: la tarifa NaN tiene que ser un número",
            id="not a number",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            'tarifa = "22.00"',
            "orden 120-100: «tarifa» tiene que ser un número, sin comillas",
            id="rate between quotes",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00",
            "tarifa = true",
            "orden 120-100: «tarifa» tiene que ser un número",
            id="boolean rate",
        ),
        pytest.param(
            "catalogos.toml",
            "tarifa = 22.00\n",
            "",
            "orden 120-100: falta «tarifa»",
            id="missing rate",
        ),
        pytest.param(
            "catalogos.toml",
            'codigo = "140"',
            "codigo = 140",
            "categoría n.º 5: «codigo» tiene que ser un texto entre comillas",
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
            'nombre_corto = "Perspectiva peatonal exterior"',
            'nombre_corto = " "',
            "tipo de entregable n.º 1: «nombre_corto» está vacío",
            id="blank short name",
        ),
        pytest.param(
            "catalogos.toml",
            "ordenes_habituales = [",
            "otra_cosa = [",
            "tipo de entregable «Perspectiva peatonal exterior»: falta «ordenes_habituales»",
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


def test_deliverable_type_without_default_work_orders_is_valid(example_dir: Path) -> None:
    """ADR-0009, RF-41: the default work orders are a starting point, and a type may have none."""
    catalog = example_dir / "catalogos.toml"
    text = catalog.read_text(encoding="utf-8")
    start = text.index("ordenes_habituales = [")
    catalog.write_text(text[:start] + "ordenes_habituales = []" + text[text.index("]", start) + 1 :], encoding="utf-8")

    configuration = load_configuration(None, example_dir)

    assert configuration.catalog.deliverable_types[0].default_work_orders == ()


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

    assert error.endswith("catalogos.toml: no se puede leer")


@pytest.fixture
def own_dir(tmp_path: Path) -> Path:
    """The designer's own directory, empty."""
    directory = tmp_path / "own"
    directory.mkdir()
    return directory


def _write_own_designer(own_dir: Path) -> None:
    (own_dir / "disenador.toml").write_text(
        'nombre = "Berta Propia"\nemail = "berta@example.org"\niban = "ES11"\n', encoding="utf-8"
    )


def _write_own_catalog(own_dir: Path) -> None:
    shutil.copy(SAMPLE_DIR / "catalogos.toml", own_dir)
    _replace(own_dir / "catalogos.toml", "tarifa = 22.00", "tarifa = 30.00")


def _first_rate(configuration: Configuration) -> Decimal:
    """The rate of the 120-100, the first work order of the sample catalog with a rate of 22.00."""
    categories = configuration.catalog.categories
    return next(each for category in categories for each in category.work_orders if each.code == "120-100").rate


def _designer_fallback_warning(own_dir: Path) -> str:
    return f"No hay disenador.toml en {own_dir}: se usan los datos y la firma de ejemplo."


def _catalog_fallback_warning(own_dir: Path) -> str:
    return f"No hay catalogos.toml en {own_dir}: se usan los catálogos de ejemplo."


def test_empty_own_directory_uses_the_sample_and_warns_twice(own_dir: Path) -> None:
    """ADR-0009, RF-33: each block that is not there comes from the sample, and each fallback is warned."""
    configuration = load_configuration(own_dir, SAMPLE_DIR)
    sample = load_configuration(None, SAMPLE_DIR)

    assert (configuration.designer, configuration.catalog) == (sample.designer, sample.catalog)
    assert configuration.warnings == (_designer_fallback_warning(own_dir), _catalog_fallback_warning(own_dir))


def test_misspelt_own_file_is_warned(own_dir: Path) -> None:
    """ADR-0009, RF-33: a "diseñador.toml" is not used, and the warning says that the sample data is used."""
    _write_own_designer(own_dir)
    (own_dir / "disenador.toml").rename(own_dir / "diseñador.toml")

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert _designer_fallback_warning(own_dir) in configuration.warnings


def test_own_directory_that_does_not_exist_stops_the_start(own_dir: Path) -> None:
    """ADR-0009: a wrong CONTRACTMAKER_CONFIG_DIR must not end up in the sample data."""
    missing = own_dir / "missing"

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(missing, SAMPLE_DIR)

    assert caught.value.errors == (f"{missing}: el directorio de configuración propio no existe",)


def test_own_directory_that_is_a_file_stops_the_start(own_dir: Path) -> None:
    """ADR-0009: the own configuration has to be a directory."""
    _write_own_designer(own_dir)
    file = own_dir / "disenador.toml"

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(file, SAMPLE_DIR)

    assert caught.value.errors == (f"{file}: el directorio de configuración propio no es un directorio",)


def test_own_directory_that_cannot_be_checked_stops_the_start(own_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """ADR-0009: a directory the tool cannot look into is an error, not an empty directory.

    The tests run as root in Docker, where permissions do not stop anything, so the error is simulated.
    """
    original_stat = Path.stat

    def refused_stat(path: Path, *, follow_symlinks: bool = True) -> object:
        if path == own_dir:
            raise PermissionError(13, "Permission denied")
        return original_stat(path, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", refused_stat)

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(own_dir, SAMPLE_DIR)

    assert caught.value.errors == (f"{own_dir}: no se puede leer",)


@pytest.mark.parametrize("name", ["disenador.toml", "catalogos.toml"])
def test_own_file_that_cannot_be_checked_is_not_replaced_by_the_sample(
    own_dir: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """ADR-0009, RF-33: if the own file may be there, the sample data is not used in its place.

    A directory without search permission makes Path.exists() return False; the tests run as root, so the
    PermissionError is simulated.
    """
    original_lstat = Path.lstat

    def refused_lstat(path: Path) -> object:
        if path == own_dir / name:
            raise PermissionError(13, "Permission denied")
        return original_lstat(path)

    monkeypatch.setattr(Path, "lstat", refused_lstat)

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(own_dir, SAMPLE_DIR)

    assert caught.value.errors == (f"{own_dir / name}: no se puede leer",)


def test_only_own_designer_data(own_dir: Path) -> None:
    """ADR-0009, RF-33: own data and signature, with the sample catalog."""
    _write_own_designer(own_dir)
    signature = png(600, 1200)
    (own_dir / "firma.png").write_bytes(signature)

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert (configuration.designer.name, configuration.designer.signature) == ("Berta Propia", signature)
    assert _first_rate(configuration) == Decimal("22.00")
    assert configuration.warnings == (_catalog_fallback_warning(own_dir),)


def test_only_own_catalog(own_dir: Path) -> None:
    """ADR-0009, RF-33: own catalog, with the sample designer data and signature."""
    _write_own_catalog(own_dir)
    (own_dir / "firma.png").write_bytes(b"a signature without its disenador.toml is not used")

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert _first_rate(configuration) == Decimal("30.00")
    assert configuration.designer == load_configuration(None, SAMPLE_DIR).designer
    assert configuration.warnings == (_designer_fallback_warning(own_dir),)


def test_own_designer_data_without_signature_never_takes_the_sample_one(own_dir: Path) -> None:
    """ADR-0009, RF-30: it starts without a signature and says that no PDF can be generated."""
    _write_own_designer(own_dir)

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert configuration.designer.name == "Berta Propia"
    assert configuration.designer.signature is SignatureProblem.MISSING
    warning, catalog_warning = configuration.warnings
    assert catalog_warning == _catalog_fallback_warning(own_dir)
    assert "firma.png" in warning
    assert warning == (
        f"No hay firma.png junto a {own_dir / 'disenador.toml'}: "
        "no se podrá generar el PDF hasta que la añadas y reinicies la herramienta."
    )


_JPG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + bytes(100)


@pytest.mark.parametrize(
    "content",
    [pytest.param(b"", id="empty"), pytest.param(_JPG, id="jpg"), pytest.param(png()[:40], id="cut")],
)
def test_signature_that_is_not_a_valid_png_is_warned_and_not_used(own_dir: Path, content: bytes) -> None:
    """RF-30, RF-33, RNF-10: it starts with the own data, without a signature, and says what is wrong with the file."""
    _write_own_designer(own_dir)
    (own_dir / "firma.png").write_bytes(content)

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert configuration.designer.name == "Berta Propia"
    assert configuration.designer.signature is SignatureProblem.INVALID
    assert configuration.warnings == (
        f"{own_dir / 'firma.png'} no es una imagen PNG válida: "
        "no se podrá generar el PDF hasta que la cambies y reinicies la herramienta.",
        _catalog_fallback_warning(own_dir),
    )


def test_signature_that_is_too_large_is_warned_and_not_used(own_dir: Path) -> None:
    """RF-30, RF-33, RNF-10: a valid PNG that the PDF would leave out."""
    _write_own_designer(own_dir)
    (own_dir / "firma.png").write_bytes(png(20_000, 10_000, GRAYSCALE, 1))

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert configuration.designer.signature is SignatureProblem.TOO_LARGE
    assert configuration.warnings == (
        f"{own_dir / 'firma.png'} es demasiado grande para el PDF: "
        "no se podrá generar el PDF hasta que la reduzcas y reinicies la herramienta.",
        _catalog_fallback_warning(own_dir),
    )


def test_signature_in_16_bit_grayscale_is_warned_and_not_used(own_dir: Path) -> None:
    """RF-30, RF-33, RNF-10: a valid PNG that the PDF would paint wrong."""
    _write_own_designer(own_dir)
    (own_dir / "firma.png").write_bytes(png(color_type=GRAYSCALE, bit_depth=16))

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert configuration.designer.signature is SignatureProblem.SIXTEEN_BIT_GRAYSCALE
    assert configuration.warnings == (
        f"{own_dir / 'firma.png'} está en grises de 16 bits, que no saldrían bien en el PDF: "
        "no se podrá generar el PDF hasta que la guardes en 8 bits y reinicies la herramienta.",
        _catalog_fallback_warning(own_dir),
    )


@pytest.mark.parametrize(("width", "height"), [(360, 120), (4000, 1000), (600, 1200)])
def test_valid_signature_of_any_size_is_taken_without_a_warning(own_dir: Path, width: int, height: int) -> None:
    """RF-30, RF-33: nothing is said about a signature that can be used."""
    _write_own_designer(own_dir)
    signature = png(width, height)
    (own_dir / "firma.png").write_bytes(signature)

    configuration = load_configuration(own_dir, SAMPLE_DIR)

    assert configuration.designer.signature == signature
    assert configuration.warnings == (_catalog_fallback_warning(own_dir),)


def test_errors_name_the_own_file(own_dir: Path) -> None:
    """ADR-0009: the message points to the file that has to be fixed."""
    (own_dir / "catalogos.toml").write_text("", encoding="utf-8")

    with pytest.raises(ConfigurationError) as caught:
        load_configuration(own_dir, SAMPLE_DIR)

    assert all(error.startswith(f"{own_dir / 'catalogos.toml'}: ") for error in caught.value.errors)


@pytest.mark.parametrize("name", ["disenador.toml", "catalogos.toml"])
def test_own_file_that_is_a_broken_link_is_not_replaced_by_the_sample(own_dir: Path, name: str) -> None:
    """ADR-0009: a link that does not resolve inside the container must not end up in the sample data."""
    (own_dir / name).symlink_to(own_dir / "missing")

    with pytest.raises(ConfigurationError, match="no se puede leer"):
        load_configuration(own_dir, SAMPLE_DIR)


def test_signature_that_cannot_be_read_is_explained(own_dir: Path) -> None:
    """ADR-0009: a firma.png that is not a readable file is an error, not a missing signature."""
    _write_own_designer(own_dir)
    (own_dir / "firma.png").mkdir()

    with pytest.raises(ConfigurationError, match=r"firma\.png: no se puede leer$"):
        load_configuration(own_dir, SAMPLE_DIR)
