"""Loads the designer's data and the catalog from their TOML files (ADR-0009).

The file names and keys are in Spanish: the designer edits them.
"""

import tomllib
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from contractmaker.domain.catalog import Catalog, Category, DeliverableType, RequiredDocument, WorkOrder
from contractmaker.domain.designer import Designer

DESIGNER_FILE = "disenador.toml"
SIGNATURE_FILE = "firma.png"
CATALOG_FILE = "catalogos.toml"


@dataclass(frozen=True)
class Configuration:
    designer: Designer
    catalog: Catalog
    # In Spanish: problems that do not stop the tool from starting.
    warnings: tuple[str, ...]


def load_configuration(own_dir: Path | None, example_dir: Path) -> Configuration:
    """Load the configuration to work with."""
    designer = _read_designer(example_dir)
    catalog = _read_catalog(example_dir / CATALOG_FILE)
    return Configuration(designer, catalog, warnings=())


def _read_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as file:
        return tomllib.load(file, parse_float=Decimal)


def _read_designer(directory: Path) -> Designer:
    data = _read_toml(directory / DESIGNER_FILE)
    signature = (directory / SIGNATURE_FILE).read_bytes()
    return Designer(data["nombre"], data["email"], data["iban"], signature)


def _read_catalog(path: Path) -> Catalog:
    data = _read_toml(path)
    categories = tuple(
        Category(
            category["codigo"],
            category["nombre"],
            tuple(
                WorkOrder(order["codigo"], order["descripcion"], Decimal(order["tarifa"]))
                for order in category["orden"]
            ),
        )
        for category in data["categoria"]
    )
    deliverable_types = tuple(
        DeliverableType(item["nombre_corto"], item["descripcion"], tuple(item["ordenes_habituales"]))
        for item in data["entregable"]
    )
    required_documents = tuple(RequiredDocument(item["descripcion"]) for item in data["documentacion"])
    return Catalog(categories, deliverable_types, required_documents)
