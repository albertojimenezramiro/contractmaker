"""A deadline agreed with the client, in the page of the job: its turnaround (RF-38) or its revision days (RF-20)."""

from collections.abc import Callable
from dataclasses import dataclass

from nicegui import ui

from contractmaker.domain.calculation import InvalidDaysError
from contractmaker.domain.contract import ContractObstacle, ObstacleReason
from contractmaker.domain.formats import parse_days
from contractmaker.domain.job import Job
from contractmaker.ui.base import DaysField
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.page_fields import Correction


@dataclass(frozen=True)
class AgreedDays:
    """What tells one deadline that can be agreed from another, for the field where it is written."""

    # The term of the glossary, with its unit.
    label: str
    # Whether the job takes an agreed one now.
    is_accepted: Callable[[Job], bool]
    read: Callable[[Job], int | None]
    give: Callable[[Job, int | None], None]
    # What to correct if what is written is not a number of days.
    correction: Correction


TURNAROUND = AgreedDays(
    label="Plazo acordado (días laborables)",
    is_accepted=lambda job: job.is_rush,
    read=lambda job: job.agreed_turnaround_days,
    give=Job.set_agreed_turnaround_days,
    # Third in the page, after the start date and the hours. The job lacks nothing without it: it has the calculated one.
    correction=Correction("el plazo de realización", (), (2,)),
)

REVISION_DAYS = AgreedDays(
    label="Plazo de cambios acordado (días laborables)",
    is_accepted=lambda job: not job.is_rush,
    read=lambda job: job.agreed_revision_days,
    give=Job.set_agreed_revision_days,
    # In the place of the turnaround: they are never both in sight. Nor is it told that those the job still has fall short.
    correction=Correction(
        "el plazo de cambios", (ContractObstacle(ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND),), (2,)
    ),
)


def _written(days: int | None) -> str:
    """The days as the field shows them: nothing if none is agreed, never the calculated ones."""
    return "" if days is None else str(days)


class AgreedDaysField(ui.element):
    """A deadline agreed with the client, the one of `term`, saved on leaving its field. Empty means the calculated one
    (RF-38, RF-20).

    It is only in sight while the job takes it: the turnaround, while it is rush, and the revision days, while it is not. refresh() hides or shows it and gives
    it what the job says, which may have been changed in another tab, unless something written in it has not been
    taken. A hidden one has nothing written left: what was in it does not count.

    A value that is not valid shows its error below the field, is not given to the job and keeps the contract from
    being generated.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows an old value never undoes a change made in another one (ADR-0016). Leaving it tries again a
    save that failed (RNF-7).

    That of a locked job only shows it: its field is read only (RF-40).

    States (in the state catalog): "sin plazo acordado", "con plazo acordado", "no válido", "solo lectura", "de cambios", "de cambios acordado", "de cambios no válido", "de cambios solo lectura".
    """

    def __init__(self, term: AgreedDays, saver: JobSaver) -> None:
        super().__init__()
        self._term = term
        self._job = job = saver.job
        self._saver = saver
        with self:
            self._field = DaysField(term.label, on_commit=self._leave, read_only=job.is_locked)
        # The last text the field took from the job or gave to it, which tells whether it has been changed here.
        self._known = self._field.text = _written(term.read(job))
        self.set_visibility(term.is_accepted(job))
        if not job.is_locked:
            saver.fields.add(self._field, lambda: self._field.text != self._known, self._leave, self._correction)
        saver.on_save(self.refresh)

    def refresh(self) -> None:
        is_accepted = self._term.is_accepted(self._job)
        self.set_visibility(is_accepted)
        if not is_accepted or self._field.text == self._known:
            self._show_that_of_the_job()

    def _show_that_of_the_job(self) -> None:
        self._field.text = self._known = _written(self._term.read(self._job))
        self._field.hide_error()

    def _correction(self) -> Correction | None:
        """What to correct if what is written is not a number of days. The text tells it, not the error shown, which
        goes as soon as the text changes."""
        try:
            parse_days(self._field.text)
        except InvalidDaysError:
            return self._term.correction
        return None

    def _leave(self) -> None:
        with self._saver.unless_locked():
            # No longer taken, after a change of the urgency in another tab: nothing is, and the field is brought up to date.
            if not self._term.is_accepted(self._job) or self._field.text == self._known:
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
            self._term.give(self._job, days)
            self._show_that_of_the_job()
            self._saver.save()
