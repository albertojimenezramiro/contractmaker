"""Form to create a job."""

import contextlib
from collections.abc import Callable
from datetime import date

from nicegui import ui

from contractmaker.domain.formats import InvalidDateError, parse_date
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import DateField


class NewJobForm(ui.row):
    """The client, the project and the start date, any of them may be left empty, and the button that creates the job.

    States (in the state catalog): "vacío", "fecha no válida".
    """

    def __init__(self, open_jobs: OpenJobs, on_created: Callable[[], None]) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._on_created = on_created
        # Aligned at the top, so that the error below the date does not move the other fields.
        self.classes("items-start")
        with self:
            self._client_name = ui.input("Cliente")
            self._project_name = ui.input("Proyecto")
            self._start_date = DateField("Fecha de comienzo", on_blur=self._check_start_date)
            ui.button("Crear encargo", on_click=self.create)

    def create(self) -> None:
        """Create the job with what is written, unless the start date is not a date."""
        try:
            start_date = self._read_start_date()
        except InvalidDateError:
            return
        job = self._open_jobs.create(self._client_name.value, self._project_name.value, start_date)
        self._client_name.value = ""
        self._project_name.value = ""
        self._start_date.text = ""
        ui.notify(f"Encargo {job.contract_number} creado", type="positive")
        self._on_created()

    def _check_start_date(self) -> None:
        # On leaving the field the error is shown or taken away; nothing else happens.
        with contextlib.suppress(InvalidDateError):
            self._read_start_date()

    def _read_start_date(self) -> date | None:
        """The start date written, None if empty; if it is not a date, its error shows below the field and it raises."""
        try:
            start_date = parse_date(self._start_date.text)
        except InvalidDateError as error:
            self._start_date.show_error(str(error))
            raise
        self._start_date.hide_error()
        return start_date
