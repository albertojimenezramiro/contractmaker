"""The fixed lists the designer chooses from. A job copies what it uses (RF-39)."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class WorkOrder:
    code: str
    description: str
    rate: Decimal
    # Its place among all the work orders of the catalog, counted from 1 in the order of the file, category after
    # category. It gives the order of the work orders of a deliverable (RF-41).
    position: int


@dataclass(frozen=True)
class Category:
    code: str
    name: str
    work_orders: tuple[WorkOrder, ...]


@dataclass(frozen=True)
class DeliverableType:
    short_name: str
    description: str
    # The work orders a deliverable of this type starts with, as the catalog has them, in the order of the file.
    default_work_orders: tuple[WorkOrder, ...]


@dataclass(frozen=True)
class RequiredDocumentType:
    description: str
    # Its place among the kinds of documentation of the catalog, counted from 1.
    position: int


@dataclass(frozen=True)
class Catalog:
    categories: tuple[Category, ...]
    deliverable_types: tuple[DeliverableType, ...]
    required_document_types: tuple[RequiredDocumentType, ...]
