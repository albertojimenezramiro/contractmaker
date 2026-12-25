"""Loads the designer's data and the catalog from their TOML files (ADR-0009).

The file names, the keys and the error messages are in Spanish: the designer reads and edits them.
"""

import logging
import re
import stat
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from contractmaker.configuration.png import is_16_bit_grayscale, is_complete_png, is_too_large_png
from contractmaker.domain.calculation import InvalidQuantityError, validate_quantity
from contractmaker.domain.catalog import Catalog, Category, DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.designer import Designer, SignatureProblem

DESIGNER_FILE = "disenador.toml"
SIGNATURE_FILE = "firma.png"
CATALOG_FILE = "catalogos.toml"

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Configuration:
    designer: Designer
    catalog: Catalog
    # In Spanish: problems that do not stop the tool from starting.
    warnings: tuple[str, ...]


class ConfigurationError(Exception):
    """The tool cannot start with these files. Each error says the file, the line if known and what is wrong."""

    def __init__(self, errors: Iterable[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("\n".join(self.errors))


def load_configuration(own_dir: Path | None, example_dir: Path) -> Configuration:
    """Load and validate the configuration. Raises ConfigurationError with the errors of every file.

    The designer's data and the catalog are two blocks: each one is taken whole from the designer's own
    directory if its TOML file is there, and from the example directory otherwise, with a warning.
    """
    if own_dir is not None:
        _check_own_dir(own_dir)
    designer_dir = _block_dir(own_dir, example_dir, DESIGNER_FILE)
    catalog_dir = _block_dir(own_dir, example_dir, CATALOG_FILE)
    errors: list[str] = []
    try:
        designer = _read_designer(designer_dir)
    except ConfigurationError as error:
        errors.extend(error.errors)
    try:
        catalog = _read_catalog(catalog_dir / CATALOG_FILE)
    except ConfigurationError as error:
        errors.extend(error.errors)
    if errors:
        raise ConfigurationError(errors)

    warnings = []
    if isinstance(designer.signature, SignatureProblem):
        warnings.append(_signature_warning(designer.signature, designer_dir))
    if own_dir is not None and designer_dir != own_dir:
        warnings.append(f"No hay {DESIGNER_FILE} en {own_dir}: se usan los datos y la firma de ejemplo.")
    if own_dir is not None and catalog_dir != own_dir:
        warnings.append(f"No hay {CATALOG_FILE} en {own_dir}: se usan los catálogos de ejemplo.")
    logger.info("Designer data of %s from %s", designer.name, designer_dir / DESIGNER_FILE)
    logger.info("Catalog from %s", catalog_dir / CATALOG_FILE)
    return Configuration(designer, catalog, tuple(warnings))


def _signature_warning(problem: SignatureProblem, designer_dir: Path) -> str:
    path = designer_dir / SIGNATURE_FILE
    match problem:
        case SignatureProblem.MISSING:
            what = f"No hay {SIGNATURE_FILE} junto a {designer_dir / DESIGNER_FILE}"
            until = "la añadas"
        case SignatureProblem.INVALID:
            what = f"{path} no es una imagen PNG válida"
            until = "la cambies"
        case SignatureProblem.TOO_LARGE:
            what = f"{path} es demasiado grande para el PDF"
            until = "la reduzcas"
        case SignatureProblem.SIXTEEN_BIT_GRAYSCALE:
            what = f"{path} está en grises de 16 bits, que no saldrían bien en el PDF"
            until = "la guardes en 8 bits"
    return f"{what}: no se podrá generar el PDF hasta que {until} y reinicies la herramienta."


def _check_own_dir(own_dir: Path) -> None:
    where = f"{own_dir}: el directorio de configuración propio"
    try:
        is_dir = stat.S_ISDIR(own_dir.stat().st_mode)
    except FileNotFoundError as error:
        raise ConfigurationError([f"{where} no existe"]) from error
    except OSError as error:
        raise ConfigurationError([f"{own_dir}: no se puede leer"]) from error
    if not is_dir:
        raise ConfigurationError([f"{where} no es un directorio"])


def _block_dir(own_dir: Path | None, example_dir: Path, file_name: str) -> Path:
    """The own directory unless the block's file is surely not in it.

    Path.exists() would answer False when the file cannot be checked, for example in a directory without search
    permission, and the example data would be used in silence. lstat() does not follow links, so a broken link
    counts as present: reading it fails, instead of silently using the example data.
    """
    if own_dir is None:
        return example_dir
    own_file = own_dir / file_name
    try:
        own_file.lstat()
    except FileNotFoundError:
        return example_dir
    except OSError as error:
        raise ConfigurationError([f"{own_file}: no se puede leer"]) from error
    return own_dir


class _TomlFile:
    """One configuration file being validated: it gathers all its errors to report them together.

    The reading methods return an empty value when they report an error. `where` names the element the
    value belongs to, ending in ": ", because tomllib does not give the line of each value.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self._errors: list[str] = []
        self.content = self._parse()

    def _parse(self) -> dict[str, Any]:
        try:
            # utf-8-sig: some editors put a byte order mark at the start.
            text = self.path.read_text(encoding="utf-8-sig")
            return tomllib.loads(text, parse_float=Decimal)
        except OSError as error:
            raise ConfigurationError([f"{self.path}: no se puede leer"]) from error
        except UnicodeDecodeError as error:
            raise ConfigurationError([f"{self.path}: el fichero no está guardado en UTF-8"]) from error
        except tomllib.TOMLDecodeError as error:
            raise ConfigurationError([self._syntax_error(text, error)]) from error
        # After TOMLDecodeError, which is a ValueError: an integer with too many digits, or arrays nested too deep.
        except (ValueError, RecursionError) as error:
            raise ConfigurationError([f"{self.path}: el contenido no se puede interpretar"]) from error

    def _syntax_error(self, text: str, error: tomllib.TOMLDecodeError) -> str:
        message = f"{self.path}, línea {error.lineno}, columna {error.colno}: error de sintaxis"
        lines = text.split("\n")
        line = lines[error.lineno - 1] if error.lineno <= len(lines) else ""
        if comma := re.search(r"(\d+),(\d+)", line):
            whole, decimals = comma.groups()
            message += f"; los decimales se escriben con punto: {whole}.{decimals}, no {whole},{decimals}"
        return message

    def report(self, message: str) -> None:
        self._errors.append(f"{self.path}: {message}")

    def check(self) -> None:
        """Raise the errors reported so far, if any."""
        if self._errors:
            raise ConfigurationError(self._errors)

    def tables(self, table: dict[str, Any], key: str, header: str, where: str = "") -> list[dict[str, Any]]:
        value = table.get(key)
        if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
            return value
        self.report(f"{where}falta [[{header}]]")
        return []

    def text(self, table: dict[str, Any], key: str, where: str = "") -> str:
        value = table.get(key)
        if value is None:
            self.report(f"{where}falta «{key}»")
        elif not isinstance(value, str):
            self.report(f"{where}«{key}» tiene que ser un texto entre comillas")
        elif not value.strip():
            self.report(f"{where}«{key}» está vacío")
        else:
            return value
        return ""

    def texts(self, table: dict[str, Any], key: str, where: str) -> tuple[str, ...]:
        value = table.get(key)
        if value is None:
            self.report(f"{where}falta «{key}»")
        elif not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            self.report(f"{where}«{key}» tiene que ser una lista de códigos entre comillas")
        else:
            return tuple(value)
        return ()

    def rate(self, table: dict[str, Any], where: str) -> Decimal:
        value = table.get("tarifa")
        if value is None:
            self.report(f"{where}falta «tarifa»")
        elif isinstance(value, bool) or not isinstance(value, int | Decimal):
            self.report(f"{where}«tarifa» tiene que ser un número, sin comillas")
        else:
            rate = Decimal(value)
            try:
                validate_quantity(rate)
            except InvalidQuantityError as error:
                self.report(f"{where}la tarifa {rate} {error}")
            return rate
        return Decimal(0)


def _read_designer(directory: Path) -> Designer:
    file = _TomlFile(directory / DESIGNER_FILE)
    name, email, iban = (file.text(file.content, key) for key in ("nombre", "email", "iban"))
    file.check()
    return Designer(name, email, iban, _read_signature(directory / SIGNATURE_FILE))


def _read_signature(path: Path) -> bytes | SignatureProblem:
    try:
        content = path.read_bytes()
    except FileNotFoundError:
        return SignatureProblem.MISSING
    except OSError as error:
        raise ConfigurationError([f"{path}: no se puede leer"]) from error
    if not is_complete_png(content):
        return SignatureProblem.INVALID
    # Before the grayscale one: saving the image in 8 bits would not make it smaller.
    if is_too_large_png(content):
        return SignatureProblem.TOO_LARGE
    if is_16_bit_grayscale(content):
        return SignatureProblem.SIXTEEN_BIT_GRAYSCALE
    return content


def _read_catalog(path: Path) -> Catalog:
    file = _TomlFile(path)
    codes: set[str] = set()
    categories = _read_categories(file, codes)
    # An empty code has its own error already, and no default work order can name it.
    orders = {order.code: order for category in categories for order in category.work_orders if order.code}
    deliverable_types = _read_deliverable_types(file, orders)
    required_document_types = _read_required_document_types(file)
    file.check()
    return Catalog(categories, deliverable_types, required_document_types)


def _read_required_document_types(file: _TomlFile) -> tuple[RequiredDocumentType, ...]:
    """A description goes once: nothing else tells a kind of documentation from another (RF-12). They are named by
    their number, because a description is too long for a message."""
    document_types = []
    first_numbers: dict[str, int] = {}
    for position, table in enumerate(file.tables(file.content, "documentacion", "documentacion"), start=1):
        description = file.text(table, "descripcion", f"tipo de documentación n.º {position}: ")
        # An empty one has its own error already.
        if description and (first := first_numbers.setdefault(description, position)) != position:
            file.report(f"el tipo de documentación n.º {position} repite la descripción del n.º {first}")
        document_types.append(RequiredDocumentType(description, position))
    return tuple(document_types)


def _read_categories(file: _TomlFile, codes: set[str]) -> tuple[Category, ...]:
    """Read the categories and add the code of each of their work orders to `codes`."""
    categories = []
    category_codes: set[str] = set()
    # Counts the work orders of the whole file, not of each category.
    catalog_position = 0
    for position, table in enumerate(file.tables(file.content, "categoria", "categoria"), start=1):
        code = file.text(table, "codigo", f"categoría n.º {position}: ")
        if code in category_codes:
            file.report(f"el código de categoría {code} está repetido")
        if code:
            category_codes.add(code)
        label = code or f"n.º {position}"
        name = file.text(table, "nombre", f"categoría {label}: ")
        work_orders = []
        orders = file.tables(table, "orden", "categoria.orden", f"categoría {label}: ")
        for order_position, order in enumerate(orders, start=1):
            unnamed = f"orden n.º {order_position} de la categoría {label}: "
            order_code = file.text(order, "codigo", unnamed)
            where = f"orden {order_code}: " if order_code else unnamed
            description = file.text(order, "descripcion", where)
            catalog_position += 1
            work_orders.append(WorkOrder(order_code, description, file.rate(order, where), catalog_position))
            if not order_code:
                continue
            if order_code in codes:
                file.report(f"el código de orden {order_code} está repetido")
            codes.add(order_code)
            if code and not order_code.startswith(f"{code}-"):
                file.report(f"{where}su código tiene que empezar por «{code}-», el de su categoría")
        categories.append(Category(code, name, tuple(work_orders)))
    return tuple(categories)


def _read_deliverable_types(file: _TomlFile, orders: dict[str, WorkOrder]) -> tuple[DeliverableType, ...]:
    """Read the deliverable types, whose default work orders have to be among `orders` (by code), without repeating any.

    Each type gets the work orders themselves, in the order of the file, and not their codes."""
    deliverable_types = []
    short_names: set[str] = set()
    for position, table in enumerate(file.tables(file.content, "entregable", "entregable"), start=1):
        short_name = file.text(table, "nombre_corto", f"tipo de entregable n.º {position}: ")
        if short_name in short_names:
            file.report(f"el tipo de entregable «{short_name}» está repetido")
        if short_name:
            short_names.add(short_name)
        where = f"tipo de entregable «{short_name}»: " if short_name else f"tipo de entregable n.º {position}: "
        description = file.text(table, "descripcion", where)
        default_codes = file.texts(table, "ordenes_habituales", where)
        default_work_orders = []
        for order_position, code in enumerate(default_codes):
            if code not in orders:
                file.report(f"{where}la orden habitual {code} no está en ninguna categoría")
                continue
            if code in default_codes[:order_position]:
                file.report(f"{where}la orden habitual {code} está repetida")
            default_work_orders.append(orders[code])
        deliverable_types.append(DeliverableType(short_name, description, tuple(default_work_orders)))
    return tuple(deliverable_types)
