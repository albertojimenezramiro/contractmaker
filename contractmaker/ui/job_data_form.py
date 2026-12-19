"""The data of a job."""

import logging
from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.formats import format_date
from contractmaker.domain.job import JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice

CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."

logger = logging.getLogger(__name__)


class JobDataForm(ui.column):
    """The client, the project and the start date of a job. The client and the project are changed here and each is
    saved on leaving its field; the start date is read only for now.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows an old value never undoes a change made in another one (ADR-0016).

    If a change cannot be saved, a notice says so and what was written stays, in the field and in the job. Leaving any
    field tries again, and the notice stays until a save goes well (RNF-7).

    States (in the state catalog): "con datos", "vacío", "no guardado".
    """

    def __init__(self, open_jobs: OpenJobs, contract_number: ContractNumber) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._job = job = open_jobs.get(contract_number)
        start_date = "" if job.start_date is None else format_date(job.start_date)
        with self:
            # In sight while there is a change to save.
            self._not_saved = Notice(CHANGE_NOT_SAVED, "negative")
            self._not_saved.set_visibility(False)
            with ui.row().classes("items-start"):
                self._saved_field("Cliente", job.client_name, job.set_client_name, lambda: job.client_name)
                self._saved_field("Proyecto", job.project_name, job.set_project_name, lambda: job.project_name)
                ui.input("Fecha de comienzo", value=start_date).props("readonly").on("blur", self._retry)

    def _saved_field(self, label: str, value: str, change: Callable[[str], None], current: Callable[[], str]) -> None:
        """A text field that takes what is changed in it to the job and saves it on being left."""
        field = ui.input(label, value=value).classes("w-80")
        # The last text the field took from the job or gave to it, which tells whether it has been changed here. The
        # value of the job would not tell: another page may have changed it since.
        known = value

        def leave() -> None:
            nonlocal known
            if field.value == known:
                self._retry()
                return
            change(field.value)
            # The job may keep it otherwise than written, without the spaces at its ends.
            field.value = known = current()
            self._save()

        field.on("blur", leave)

    def _retry(self) -> None:
        """Save if the last attempt failed."""
        if self._not_saved.visible:
            self._save()

    def _save(self) -> None:
        # The whole job is saved, so a save that goes well leaves nothing pending.
        try:
            self._open_jobs.save(self._job)
        except JobNotSavedError:
            # The technical detail, chained to the error, goes only to the log. A warning and not an error: the tool
            # has handled it and told the designer.
            logger.warning("The change to the job could not be saved", exc_info=True)
            self._not_saved.set_visibility(True)
            return
        self._not_saved.set_visibility(False)
