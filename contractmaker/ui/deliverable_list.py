"""The deliverables of a job."""

from nicegui import ui

from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.job import NOTE_MAX_LENGTH, Deliverable, Job, UnknownDeliverableError
from contractmaker.ui.base import EmptyState
from contractmaker.ui.job_saver import JobSaver, saved_field

NO_DELIVERABLES = "Este encargo aún no tiene entregables. Añade el primero desde el catálogo."


class DeliverableList(ui.column):
    """The deliverables of a job, in the order in which they were added, or that it has none (RF-9). Each has its note,
    saved on leaving its field (RF-10), and the button that removes it (RF-11).

    A row already drawn is never drawn again: those of the deliverables that are gone are deleted and the new ones are
    added at the end. The click on "Quitar" may arrive before the leaving of the note that was being written in another
    row, which would be lost with its field.

    States (in the state catalog): "sin entregables", "con entregables".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        # Two deliverables with the same data are different keys: they are compared by identity.
        self._row_of: dict[Deliverable, ui.row] = {}
        with self:
            ui.label("Entregables").classes("text-h6")
            self._empty = EmptyState(NO_DELIVERABLES)
            self._rows = ui.column()
        self._update_rows()

    def add(self, deliverable_type: DeliverableType) -> None:
        """Add a deliverable of that type to the job and save it. If it cannot be saved, it is shown all the same."""
        self._job.add_deliverable(deliverable_type)
        self._update_rows()
        self._saver.save()

    def _remove(self, deliverable: Deliverable) -> None:
        """Remove that deliverable from the job and save it. If it cannot be saved, it is not shown all the same."""
        try:
            self._job.remove_deliverable(deliverable)
        except UnknownDeliverableError:
            # Already removed in another tab, which saves it or says that it could not: only its row is left here.
            self._update_rows()
            self._saver.retry()
            return
        self._update_rows()
        self._saver.save()

    def _set_note(self, deliverable: Deliverable, note: str) -> None:
        try:
            self._job.set_deliverable_note(deliverable, note)
        except UnknownDeliverableError:
            # Removed in another tab: its row goes, and with it the field.
            self._update_rows()

    def _update_rows(self) -> None:
        """Make the rows those of the deliverables of the job, which may also have been added or removed in another
        tab."""
        deliverables = self._job.deliverables
        for gone in self._row_of.keys() - set(deliverables):
            self._row_of.pop(gone).delete()
        with self._rows:
            for deliverable in deliverables:
                if deliverable not in self._row_of:
                    self._row_of[deliverable] = self._draw(deliverable)
        self._empty.set_visibility(not deliverables)
        self._rows.set_visibility(bool(deliverables))

    def _draw(self, deliverable: Deliverable) -> ui.row:
        with ui.row().classes("items-center") as row:
            # Wide enough for the longest short name of the sample catalog, so that the notes are in a column.
            ui.label(deliverable.short_name).classes("w-128")
            saved_field(
                "Nota",
                self._saver,
                change=lambda note: self._set_note(deliverable, note),
                current=lambda: deliverable.note,
                # The browser does not let more be written or pasted.
            ).classes("w-128").props(f"maxlength={NOTE_MAX_LENGTH}")
            ui.button("Quitar", on_click=lambda: self._remove(deliverable)).props("flat")
        return row
