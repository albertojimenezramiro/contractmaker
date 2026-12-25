"""The amounts of a job, in its page (RF-17, RF-21, RF-35)."""

from collections.abc import Callable
from decimal import Decimal

from nicegui import ui

from contractmaker.domain.job import Job
from contractmaker.ui.base import Amount

TITLE = "Importes del encargo"


class JobAmounts(ui.column):
    """The subtotal, rush surcharge, VAT, total, deposit and final payment of a job, with the total in bold. They are only
    read: there is no field to write them in (RF-35). The line of the surcharge is in sight only while the job is rush,
    whatever its amount (RF-37). refresh() shows those the job has now.

    States (in the state catalog): "sin horas", "con importes", "urgente", "urgente sin horas".
    """

    def __init__(self, job: Job) -> None:
        super().__init__()
        self.classes("gap-2")
        # Each line with what asks the job for its amount, which is None for a line that the job does not have.
        self._lines: list[tuple[ui.label, Amount, Callable[[], Decimal | None]]] = []
        with self:
            ui.label(TITLE).classes("text-h6")
            with ui.element().classes("grid grid-cols-[max-content_max-content] gap-x-8 gap-y-1"):
                for label, current, bold in (
                    ("Subtotal", job.subtotal, False),
                    # Drawn always and hidden, so that showing it moves nothing else in the page.
                    ("Recargo por urgencia (50 %)", job.rush_surcharge, False),
                    ("IVA (21 %)", job.vat, False),
                    ("Total", job.total, True),
                    ("Anticipo (50 %)", job.deposit, False),
                    ("Último pago", job.final_payment, False),
                ):
                    self._lines.append((ui.label(label), Amount(Decimal(0), bold=bold), current))
        self.refresh()

    def refresh(self) -> None:
        """Show the amounts the job has now, without drawing the block again."""
        for label, amount, current in self._lines:
            value = current()
            label.set_visibility(value is not None)
            amount.set_visibility(value is not None)
            if value is not None:
                amount.set_value(value)
