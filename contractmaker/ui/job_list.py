"""List of jobs."""

from nicegui import events, ui

from contractmaker.domain.calculation import job_total
from contractmaker.domain.formats import format_amount, format_date
from contractmaker.domain.job import Job
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import AMOUNT_CLASSES, STATUS_CELL, STATUS_LABELS, EmptyState, job_path

NOT_GENERATED = "sin generar"
NO_JOBS = "Todavía no hay encargos. Crea el primero con el formulario de arriba."

COLUMNS = [
    {"name": "contract_number", "label": "Número", "field": "contract_number", "align": "left"},
    {"name": "client", "label": "Cliente", "field": "client", "align": "left"},
    {"name": "project", "label": "Proyecto", "field": "project", "align": "left"},
    {"name": "total", "label": "Importe total", "field": "total", "align": "right", "classes": AMOUNT_CLASSES},
    {
        "name": "last_pdf",
        "label": "Último PDF",
        "field": "last_pdf",
        "align": "left",
        # "sin generar" or a date: split in two lines, it would double the height of every row.
        "classes": "whitespace-nowrap",
        "headerClasses": "whitespace-nowrap",
    },
    {"name": "status", "label": "Estado", "field": "status", "align": "left"},
]

# A job with no PDF says so in secondary text (docs/interfaz.md, §5).
LAST_PDF_CELL = f"""
<q-td :props="props" :class="props.value === '{NOT_GENERATED}' ? 'text-muted' : ''">{{{{ props.value }}}}</q-td>
"""

# The number is a real link, reached with the keyboard and openable in another tab. It stops the click: without that,
# opening it in another tab with Ctrl would also open the job in this one, as a press on the row.
NUMBER_CELL = f"""
<q-td :props="props">
    <a class="nicegui-link" :href="'{job_path("")}' + props.value" @click.stop>{{{{ props.value }}}}</a>
</q-td>
"""


def job_row(job: Job) -> dict[str, str | int]:
    """The six data of a job in the list, already written as the designer reads them."""
    return {
        "contract_number": int(job.contract_number),
        "client": job.client_name,
        "project": job.project_name,
        "total": format_amount(job_total(job)),
        "last_pdf": NOT_GENERATED if job.last_pdf_date is None else format_date(job.last_pdf_date),
        "status": STATUS_LABELS[job.status],
    }


class JobList(ui.column):
    """Every job with its six data, from the highest number to the lowest. Pressing a row or its number opens the job.

    States (in the state catalog): "sin encargos", "con encargos", "nombre largo".
    """

    def __init__(self, open_jobs: OpenJobs) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        with self:
            self._empty = EmptyState(NO_JOBS)
            # Long texts are split in lines, never cut nor scrolled sideways.
            self._table = ui.table(columns=COLUMNS, rows=[], row_key="contract_number").props("wrap-cells")
            self._table.classes("sticky-header")
            self._table.add_slot("body-cell-contract_number", NUMBER_CELL)
            self._table.add_slot("body-cell-last_pdf", LAST_PDF_CELL)
            self._table.add_slot("body-cell-status", STATUS_CELL)
            # Of what Quasar sends, the event, the row and its index, only the number of the row is asked for.
            self._table.on("rowClick", self._open_job, args=[[], ["contract_number"]])
        self.refresh()

    def refresh(self) -> None:
        """Read the jobs again and show them, or the notice that there are none."""
        rows = self._rows()
        self._table.rows = rows
        self._table.set_visibility(bool(rows))
        self._empty.set_visibility(not rows)

    def _open_job(self, event: events.GenericEventArguments) -> None:
        _, row = event.args
        ui.navigate.to(job_path(row["contract_number"]))

    def _rows(self) -> list[dict[str, str | int]]:
        return [job_row(job) for job in self._open_jobs.list_jobs()]
