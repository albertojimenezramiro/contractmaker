"""The amounts of a job, in its page (RF-17, RF-21, RF-35)."""

from collections.abc import Callable
from decimal import Decimal

from nicegui import ui

from contractmaker.domain.job import Job
from contractmaker.ui.base import Amount

TITLE = "Importes del encargo"


class JobAmounts(ui.column):
    """The subtotal, VAT, total, deposit and final payment of a job, with the total in bold. They are only read: there is
    no field to write them in (RF-35). refresh() shows those the job has now.

    States (in the state catalog): "sin horas", "con importes".
    """

    def __init__(self, job: Job) -> None:
        super().__init__()
        self.classes("gap-2")
        # Each amount with what asks the job for it.
        self._amounts: list[tuple[Amount, Callable[[], Decimal]]] = []
        with self:
            ui.label(TITLE).classes("text-h6")
            with ui.element().classes("grid grid-cols-[max-content_max-content] gap-x-8 gap-y-1"):
                for label, current, bold in (
                    ("Subtotal", job.subtotal, False),
                    ("IVA (21 %)", job.vat, False),
                    ("Total", job.total, True),
                    ("Anticipo (50 %)", job.deposit, False),
                    ("Último pago", job.final_payment, False),
                ):
                    ui.label(label)
                    self._amounts.append((Amount(current(), bold=bold), current))

    def refresh(self) -> None:
        """Show the amounts the job has now, without drawing the block again."""
        for amount, current in self._amounts:
            amount.set_value(current())
