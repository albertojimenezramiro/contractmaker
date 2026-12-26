"""The turnaround agreed with the client of a rush job, in its page (RF-38)."""

from nicegui import ui

from contractmaker.domain.calculation import InvalidDaysError
from contractmaker.domain.formats import parse_days
from contractmaker.domain.job import Job
from contractmaker.ui.base import DaysField
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.page_fields import Correction

# The term of the glossary, with its unit.
LABEL = "Plazo acordado (días laborables)"
# Third in the page, after the start date and the hours. The job lacks nothing without it: it has the calculated one.
_CORRECTION = Correction("el plazo de realización", (), (2,))


def _written(days: int | None) -> str:
    """The days as the field shows them: nothing if none is agreed, never the calculated ones."""
    return "" if days is None else str(days)


class AgreedTurnaroundField(ui.element):
    """The turnaround agreed with the client, saved on leaving its field. Empty means the calculated one (RF-38).

    It is only in sight while the job is rush. refresh() hides or shows it and gives it what the job says, which may
    have been changed in another tab, unless something written in it has not been taken. A hidden one has nothing
    written left: what was in it does not count.

    A value that is not valid shows its error below the field, is not given to the job and keeps the contract from
    being generated.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows an old value never undoes a change made in another one (ADR-0016). Leaving it tries again a
    save that failed (RNF-7).

    That of a locked job only shows it: its field is read only (RF-40).

    States (in the state catalog): "sin plazo acordado", "con plazo acordado", "no válido", "solo lectura".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        with self:
            self._field = DaysField(LABEL, on_commit=self._leave, read_only=job.is_locked)
        # The last text the field took from the job or gave to it, which tells whether it has been changed here.
        self._known = self._field.text = _written(job.agreed_turnaround_days)
        self.set_visibility(job.is_rush)
        if not job.is_locked:
            saver.fields.add(self._field, lambda: self._field.text != self._known, self._leave, self._correction)
        saver.on_save(self.refresh)

    def refresh(self) -> None:
        self.set_visibility(self._job.is_rush)
        if not self._job.is_rush or self._field.text == self._known:
            self._show_that_of_the_job()

    def _show_that_of_the_job(self) -> None:
        self._field.text = self._known = _written(self._job.agreed_turnaround_days)
        self._field.hide_error()

    def _correction(self) -> Correction | None:
        """What to correct if what is written is not a number of days. The text tells it, not the error shown, which
        goes as soon as the text changes."""
        try:
            parse_days(self._field.text)
        except InvalidDaysError:
            return _CORRECTION
        return None

    def _leave(self) -> None:
        with self._saver.unless_locked():
            # Unmarked in another tab: nothing is taken, and the field is brought up to date.
            if not self._job.is_rush or self._field.text == self._known:
                self._field.hide_error()
                self._saver.retry()
                return
            try:
                days = parse_days(self._field.text)
            except InvalidDaysError as error:
                self._field.show_error(str(error))
                self._saver.retry()
                return
            # Written another way, "03", but the same days: nothing changes.
            if _written(days) == self._known:
                self._field.text = self._known
                self._field.hide_error()
                self._saver.retry()
                return
            self._job.set_agreed_turnaround_days(days)
            self._show_that_of_the_job()
            self._saver.save()
