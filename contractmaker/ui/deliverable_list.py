"""The deliverables of a job."""

from collections.abc import Coroutine
from contextlib import suppress

from nicegui import ui

from contractmaker.domain.catalog import Category, DeliverableType
from contractmaker.domain.job import NOTE_MAX_LENGTH, Deliverable, Job, UnknownDeliverableError
from contractmaker.ui.base import NOT_THE_SECOND_CLICK, ConfirmDialog, EmptyState
from contractmaker.ui.estimate import DeliverableEstimate
from contractmaker.ui.job_saver import JobSaver, saved_field

NO_DELIVERABLES = "Este encargo aún no tiene entregables. Añade el primero desde el catálogo."
REMOVAL_QUESTION = "¿Quitar «{name}» y sus horas? Se pierde su estimación."


class DeliverableList(ui.column):
    """The deliverables of a job, in the order in which they were added, or that it has none (RF-9). Each has its note,
    saved on leaving its field (RF-10), the button that removes it (RF-11, which asks first if it
    has hours) and, below, its work orders with their amounts (RF-21) and the picker that adds another one (RF-14),
    chosen from `categories`, those of the catalog.

    A row already drawn is never drawn again: those of the deliverables that are gone are deleted and the new ones are
    added at the end. The click on "Quitar" may arrive before the leaving of the note that was being written in another
    row, which would be lost with its field.

    Those of a locked job only show their data: the note is read only and there is no "Quitar" (RF-40).

    States (in the state catalog): "sin entregables", "con entregables", "solo lectura".
    """

    def __init__(self, job: Job, saver: JobSaver, categories: tuple[Category, ...]) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        self._categories = categories
        self._read_only = job.is_locked
        # Two deliverables with the same data are different keys: they are compared by identity.
        self._row_of: dict[Deliverable, ui.column] = {}
        self._estimate_of: dict[Deliverable, DeliverableEstimate] = {}
        with self:
            ui.label("Entregables").classes("text-h6")
            self._empty = EmptyState(NO_DELIVERABLES)
            self._rows = ui.column()
        self._update_rows()

    def add(self, deliverable_type: DeliverableType) -> None:
        """Add a deliverable of that type to the job and save it. If it cannot be saved, it is shown all the same."""
        with self._saver.unless_locked():
            self._job.add_deliverable(deliverable_type)
            self._update_rows()
            self._saver.save()

    def _ask_to_remove(self, deliverable: Deliverable) -> Coroutine[None, None, None] | None:
        """What the button does. One without hours goes at once: the removal is not left for later. One with hours asks
        first, and NiceGUI runs what this returns while the dialog waits for its answer.

        The hours just written count too, though the job has not taken them yet: the field sends its text when it is
        written but its leaving after the click, so the job would still say that there are none (RF-11)."""
        if not (deliverable.has_hours or self._estimate_of[deliverable].has_written_hours):
            self._remove(deliverable)
            return None
        return self._remove_if_confirmed(deliverable)

    async def _remove_if_confirmed(self, deliverable: Deliverable) -> None:
        # The dialog hangs from the list, not from the row: if another tab removes the deliverable, the row goes, and the
        # answer is still taken. Then, if it is already removed, _remove does not remove another one.
        with self:
            dialog = ConfirmDialog(REMOVAL_QUESTION.format(name=deliverable.short_name), "Quitar")
        if await dialog.ask():
            self._remove(deliverable)

    def _remove(self, deliverable: Deliverable) -> None:
        """Remove that deliverable from the job and save it. If it cannot be saved, it is not shown all the same."""
        with self._saver.unless_locked():
            # Already removed in another tab, it is saved all the same: if that tab could not, this one has to say so
            # too.
            with suppress(UnknownDeliverableError):
                self._job.remove_deliverable(deliverable)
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
            del self._estimate_of[gone]
        with self._rows:
            for deliverable in deliverables:
                if deliverable not in self._row_of:
                    self._row_of[deliverable] = self._draw(deliverable)
        # Adding a deliverable may put the work orders of the others in the place the catalog has now (RF-41).
        for estimate in self._estimate_of.values():
            estimate.refresh()
        self._empty.set_visibility(not deliverables)
        self._rows.set_visibility(bool(deliverables))

    def _draw(self, deliverable: Deliverable) -> ui.column:
        with ui.column().classes("w-full gap-2") as block:
            with ui.row().classes("items-center"):
                # Wide enough for the longest short name of the sample catalog, so that the notes are in a column.
                ui.label(deliverable.short_name).classes("w-128")
                saved_field(
                    "Nota",
                    self._saver,
                    change=lambda note: self._set_note(deliverable, note),
                    current=lambda: deliverable.note,
                    read_only=self._read_only,
                    # The browser does not let more be written or pasted.
                ).classes("w-128").props(f"maxlength={NOTE_MAX_LENGTH}")
                if not self._read_only:
                    ui.button("Quitar").props("flat").on(
                        "click", lambda: self._ask_to_remove(deliverable), js_handler=NOT_THE_SECOND_CLICK
                    )
            self._estimate_of[deliverable] = DeliverableEstimate(
                self._job, deliverable, self._saver, self._categories, on_job_changed=self._update_rows
            )
        return block
