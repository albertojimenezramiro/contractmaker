"""The work orders of a deliverable and their amounts, in the page of a job (RF-21, RF-35)."""

from nicegui import ui

from contractmaker.domain.catalog import WorkOrder
from contractmaker.domain.formats import format_hours, format_rate
from contractmaker.domain.job import Deliverable, EstimateLine
from contractmaker.ui.base import AMOUNT_CLASSES, Amount, EmptyState

NO_WORK_ORDERS = "Este entregable no tiene órdenes de trabajo."
COLUMNS = ("Código", "Descripción", "Horas", "Tarifa", "Importe")
NUMERIC_COLUMNS = COLUMNS[2:]
# Five columns: the description takes what is left and is split in several lines, and the rest are as wide as their
# text. The rows are not boxes of their own (they have no layout), so that their cells are in the columns of the grid.
_GRID = "w-full grid grid-cols-[max-content_minmax(0,1fr)_max-content_max-content_max-content] gap-x-4 gap-y-1 items-baseline"
_ROW_IN_THE_GRID = "contents"


class EstimateLineRow(ui.element):
    """A work order of a deliverable, with its code, description, hours, rate and amount, in the grid of its
    DeliverableEstimate. The hours are text: they are not written here yet.

    Its states are those of the rows of DeliverableEstimate.
    """

    def __init__(self, line: EstimateLine) -> None:
        super().__init__()
        self.classes(_ROW_IN_THE_GRID)
        with self:
            ui.label(line.work_order.code)
            ui.label(line.work_order.description)
            # No hours is a cell left empty, like any empty datum (docs/interfaz.md, §5).
            ui.label(f"{format_hours(line.hours)} h" if line.hours else "").classes(AMOUNT_CLASSES)
            ui.label(format_rate(line.work_order.rate)).classes(AMOUNT_CLASSES)
            Amount(line.amount())


class DeliverableEstimate(ui.element):
    """The work orders of a deliverable in a grid of five columns, with their hours, rates and amounts, and the
    amount of the deliverable at the end. Nothing in it is a field: the amounts are only read (RF-35).

    It is drawn again only when its work orders are not the ones drawn, or not in the same order, which happens when
    the job puts them in the place the catalog has now (RF-41): see refresh().

    States (in the state catalog): "con horas", "sin horas", "sin órdenes".
    """

    def __init__(self, deliverable: Deliverable) -> None:
        super().__init__()
        self.classes(_GRID)
        self._deliverable = deliverable
        self._drawn: tuple[WorkOrder, ...] | None = None
        self.refresh()

    def refresh(self) -> None:
        """Draw the grid again if the work orders of the deliverable, or their order, are not those drawn."""
        lines = self._deliverable.estimate_lines
        work_orders = tuple(line.work_order for line in lines)
        if work_orders == self._drawn:
            return
        self._drawn = work_orders
        self.clear()
        with self:
            if lines:
                for column in COLUMNS:
                    # Over their values: the numbers go to the right (docs/interfaz.md, §5).
                    ui.label(column).classes("text-muted text-right" if column in NUMERIC_COLUMNS else "text-muted")
                for line in lines:
                    EstimateLineRow(line)
            else:
                EmptyState(NO_WORK_ORDERS).classes("col-span-5")
            ui.label("Importe del entregable").classes("col-span-4 text-right")
            Amount(self._deliverable.amount(), bold=True)
