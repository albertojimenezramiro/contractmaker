"""Configuration in TOML: the sample files, loading, validation and block fallback (ADR-0009)."""

import shutil
from decimal import Decimal
from pathlib import Path

import pytest

from contractmaker.configuration.loader import load_configuration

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
