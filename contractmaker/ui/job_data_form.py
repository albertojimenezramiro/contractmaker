"""The data of a job."""

from collections.abc import Callable
from datetime import date

from nicegui import ui

from contractmaker.domain.formats import InvalidDateError, format_date, parse_date
from contractmaker.domain.job import Job
from contractmaker.ui.base import DateField
from contractmaker.ui.job_saver import JobSaver


def _written(day: date | None) -> str:
    """What a date field has for that day: empty for none."""
    return "" if day is None else format_date(day)


class JobDataForm(ui.column):
    """The client, the project and the start date of a job, changed here. Each is saved on leaving its field, and the
    start date also on choosing a day in its calendar.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows an old value never undoes a change made in another one (ADR-0016).

    A start date that does not exist shows its error below the field and is not given to the job (RF-43).

    If a change cannot be saved, JobSaver says so and what was written stays, in the field and in the job. Leaving any
    field tries again (RNF-7).

    States (in the state catalog): "con datos", "vacío", "fecha no válida".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        with self, ui.row().classes("items-start"):
            self._saved_field("Cliente", job.client_name, job.set_client_name, lambda: job.client_name)
            self._saved_field("Proyecto", job.project_name, job.set_project_name, lambda: job.project_name)
            self._start_date = DateField("Fecha de comienzo", on_commit=self._commit_start_date)
            # As with the other fields, what tells whether it has been changed here.
            self._start_date.text = self._known_start_date = _written(job.start_date)

    def _saved_field(self, label: str, value: str, change: Callable[[str], None], current: Callable[[], str]) -> None:
        """A text field that takes what is changed in it to the job and saves it on being left."""
        field = ui.input(label, value=value).classes("w-80")
        # The last text the field took from the job or gave to it, which tells whether it has been changed here. The
        # value of the job would not tell: another page may have changed it since.
        known = value

        def leave() -> None:
            nonlocal known
            if field.value == known:
                self._saver.retry()
                return
            change(field.value)
            # The job may keep it otherwise than written, without the spaces at its ends.
            field.value = known = current()
            self._saver.save()

        field.on("blur", leave)

    def _commit_start_date(self) -> None:
        """Give the job the date written, if it is one and it has been changed here, and save it."""
        try:
            start_date = parse_date(self._start_date.text)
        except InvalidDateError as error:
            # Neither the job nor the known text change: the job keeps the date it had.
            self._start_date.show_error(str(error))
            self._saver.retry()
            return
        self._start_date.hide_error()
        if self._start_date.text == self._known_start_date:
            self._saver.retry()
            return
        self._job.set_start_date(start_date)
        self._start_date.text = self._known_start_date = _written(self._job.start_date)
        self._saver.save()
