"""The documentation a job asks the client for."""

from contextlib import suppress

from nicegui import ui

from contractmaker.domain.catalog import RequiredDocumentType
from contractmaker.domain.job import DuplicateRequiredDocumentError, Job, UnknownRequiredDocumentError
from contractmaker.ui.base import EmptyState
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.theme import READ_ONLY_CLASS

NO_REQUIRED_DOCUMENTS = "Este encargo aún no pide documentación. Marca la que debe aportar el cliente."


class RequiredDocumentList(ui.column):
    """A checkbox for each kind of documentation, checked if the job asks for it, with its whole description, or that
    the job asks for none (RF-12). Checking adds the document and unchecking removes it, saved at once.

    A document that is no longer in the catalog is shown too, checked, and goes when it is unchecked. The rows are in
    the order of the positions, and they are drawn only once, so that the keyboard does not lose its place.

    Those of a locked job only show what it asks for: neither the keyboard nor the pointer reaches them (RF-40).

    States (in the state catalog): "sin documentación", "con documentación", "documento que ya no está en el catálogo", "solo lectura".
    """

    def __init__(self, job: Job, document_types: tuple[RequiredDocumentType, ...], saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        self._types = {each.description: each for each in document_types}
        self._box_of: dict[str, ui.checkbox] = {}
        # Giving a checkbox its value calls its handler, as if the designer pressed it.
        self._updating = False
        # What the job asks for keeps the position it had when added, and goes first among equal ones.
        positions = {each.description: each.catalog_position for each in job.required_documents}
        for each in document_types:
            positions.setdefault(each.description, each.position)
        with self:
            ui.label("Documentación requerida").classes("text-h6")
            self._empty = EmptyState(NO_REQUIRED_DOCUMENTS)
            with ui.column().classes("gap-2"):
                for description in sorted(positions, key=positions.__getitem__):
                    self._box_of[description] = self._draw(description)
        self._update_boxes()

    def _draw(self, description: str) -> ui.checkbox:
        box = ui.checkbox(description, on_change=lambda event: self._toggle(description, event.value))
        if self._job.is_locked:
            box.classes(READ_ONLY_CLASS).props["tabindex"] = -1
        return box

    def _toggle(self, description: str, checked: bool) -> None:
        if self._updating:
            return
        with self._saver.unless_locked():
            # Already done in another tab, it is saved all the same: if that tab could not, this one has to say so too.
            if checked:
                with suppress(DuplicateRequiredDocumentError):
                    self._job.add_required_document(self._types[description])
            else:
                with suppress(UnknownRequiredDocumentError):
                    self._job.remove_required_document(description)
            self._update_boxes()
            self._saver.save()

    def _update_boxes(self) -> None:
        """Make the checkboxes those of the job, which may also have been changed in another tab."""
        asked = {each.description for each in self._job.required_documents}
        self._updating = True
        for description, box in list(self._box_of.items()):
            if description in asked or description in self._types:
                box.value = description in asked
            else:
                self._box_of.pop(description).delete()
        self._updating = False
        self._empty.set_visibility(not asked)
