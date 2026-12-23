"""The data of a job."""

from datetime import date

from nicegui import ui

from contractmaker.domain.contract import ContractObstacle, ObstacleReason
from contractmaker.domain.formats import InvalidDateError, format_date, parse_date
from contractmaker.domain.job import Job
from contractmaker.ui.base import DateField
from contractmaker.ui.job_saver import JobSaver, saved_field
from contractmaker.ui.page_fields import Correction

_START_DATE_CORRECTION = Correction(
    "la fecha de comienzo",
    (
        ContractObstacle(ObstacleReason.MISSING_START_DATE),
        ContractObstacle(ObstacleReason.START_DATE_BEFORE_CONTRACT),
    ),
    (0,),
)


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

    Those of a locked job are read only (RF-40).

    States (in the state catalog): "con datos", "vacío", "fecha no válida", "solo lectura".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        read_only = job.is_locked
        with self, ui.row().classes("items-start"):
            saved_field("Cliente", saver, job.set_client_name, lambda: job.client_name, read_only=read_only).classes(
                "w-80"
            )
            saved_field("Proyecto", saver, job.set_project_name, lambda: job.project_name, read_only=read_only).classes(
                "w-80"
            )
            self._start_date = DateField("Fecha de comienzo", on_commit=self._commit_start_date, read_only=read_only)
            # As with the other fields, what tells whether it has been changed here.
            self._start_date.text = self._known_start_date = _written(job.start_date)
            if not read_only:
                saver.fields.add(
                    self._start_date,
                    lambda: self._start_date.text != self._known_start_date,
                    self._commit_start_date,
                    self._start_date_correction,
                )

    def _start_date_correction(self) -> Correction | None:
        """What to correct if what is written is not a date. The text tells it, not the error shown, which goes as soon
        as the text changes."""
        try:
            parse_date(self._start_date.text)
        except InvalidDateError:
            return _START_DATE_CORRECTION
        return None

    def _commit_start_date(self) -> None:
        """Give the job the date written, if it is one and it has been changed here, and save it."""
        with self._saver.unless_locked():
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
