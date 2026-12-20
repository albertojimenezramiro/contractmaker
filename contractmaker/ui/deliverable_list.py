"""The deliverables of a job."""

from nicegui import ui

from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.job import Job
from contractmaker.ui.base import EmptyState
from contractmaker.ui.job_saver import JobSaver

NO_DELIVERABLES = "Este encargo aún no tiene entregables. Añade el primero desde el catálogo."


class DeliverableList(ui.column):
    """The deliverables of a job, in the order in which they were added, or that it has none (RF-9).

    A row already drawn is never drawn again: only the new ones are added, at the end.

    States (in the state catalog): "sin entregables", "con entregables".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        self._shown = 0
        with self:
            ui.label("Entregables").classes("text-h6")
            self._empty = EmptyState(NO_DELIVERABLES)
            self._rows = ui.column()
        self._show_new()

    def add(self, deliverable_type: DeliverableType) -> None:
        """Add a deliverable of that type to the job and save it. If it cannot be saved, it is shown all the same."""
        self._job.add_deliverable(deliverable_type)
        self._show_new()
        self._saver.save()

    def _show_new(self) -> None:
        """Draw the deliverables of the job that have no row yet, also those added in another tab."""
        deliverables = self._job.deliverables
        with self._rows:
            for deliverable in deliverables[self._shown :]:
                ui.label(deliverable.short_name)
        self._shown = len(deliverables)
        self._empty.set_visibility(not deliverables)
        self._rows.set_visibility(bool(deliverables))
