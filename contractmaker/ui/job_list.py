"""List of jobs."""

from nicegui import ui

from contractmaker.domain.job import JobStatus
from contractmaker.open_jobs import OpenJobs

STATUS_LABELS = {JobStatus.DRAFT: "en preparación", JobStatus.PDF_GENERATED: "PDF generado"}

COLUMNS = [
    {"name": "contract_number", "label": "Número", "field": "contract_number", "align": "left"},
    {"name": "client", "label": "Cliente", "field": "client", "align": "left"},
    {"name": "status", "label": "Estado", "field": "status", "align": "left"},
]


class JobList(ui.column):
    """Every job with its number, client and status, from the highest number to the lowest.

    States (in the state catalog): "sin encargos", "con encargos", "nombre largo".
    """

    def __init__(self, open_jobs: OpenJobs) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        with self:
            self._table = ui.table(columns=COLUMNS, rows=self._rows(), row_key="contract_number")

    def refresh(self) -> None:
        self._table.rows = self._rows()

    def _rows(self) -> list[dict[str, int | str]]:
        return [
            {"contract_number": job.contract_number, "client": job.client_name, "status": STATUS_LABELS[job.status]}
            for job in self._open_jobs.list_jobs()
        ]
