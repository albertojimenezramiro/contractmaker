"""The deadlines of a job, in its page (RF-18, RF-19, RF-20, RF-21, RF-35, RF-38)."""

from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.formats import format_total_hours, format_working_days
from contractmaker.domain.job import Job
from contractmaker.ui.agreed_days import REVISION_DAYS, TURNAROUND, AgreedDaysField
from contractmaker.ui.base import AMOUNT_CLASSES
from contractmaker.ui.job_saver import JobSaver

TITLE = "Plazos del encargo"


class JobDeadlines(ui.column):
    """The total of hours, turnaround and time for revisions of a job. They are only read (RF-35), but for those that
    can be agreed in the field below them: the turnaround of a rush job (RF-38) and the revision days of one that is not
    (RF-20). refresh() shows those the job has now.

    States (in the state catalog): "sin horas", "con horas", "urgente".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self.classes("gap-2")
        # Each value with what writes the one the job has now.
        self._values: list[tuple[ui.label, Callable[[], str]]] = []
        with self:
            ui.label(TITLE).classes("text-h6")
            with ui.element().classes("grid grid-cols-[max-content_max-content] gap-x-8 gap-y-1"):
                for label, current in (
                    ("Total de horas", lambda: format_total_hours(job.total_hours())),
                    ("Plazo de realización", lambda: format_working_days(job.turnaround_days())),
                    ("Plazo de cambios", lambda: format_working_days(job.revision_days())),
                ):
                    ui.label(label)
                    self._values.append((ui.label(current()).classes(AMOUNT_CLASSES), current))
            # Never both in sight.
            AgreedDaysField(TURNAROUND, saver)
            AgreedDaysField(REVISION_DAYS, saver)

    def refresh(self) -> None:
        """Show the deadlines the job has now, without drawing the block again."""
        for value, current in self._values:
            value.text = current()
