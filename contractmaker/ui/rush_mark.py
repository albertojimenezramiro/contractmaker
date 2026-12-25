"""The rush mark of a job, in its page (RF-13)."""

from nicegui import ui

from contractmaker.domain.job import Job
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.theme import READ_ONLY_CLASS

# The term of the glossary.
LABEL = "Urgente"


class RushMark(ui.element):
    """A checkbox that says whether the job is rush. Pressing it marks or unmarks the job, saved at once (RF-13).

    That of a locked job only shows it: neither the keyboard nor the pointer reaches it (RF-40).

    States (in the state catalog): "sin marcar", "marcado", "solo lectura".
    """

    def __init__(self, job: Job, saver: JobSaver) -> None:
        super().__init__()
        self._job = job
        self._saver = saver
        with self:
            box = ui.checkbox(LABEL, value=job.is_rush, on_change=lambda event: self._toggle(event.value))
        if job.is_locked:
            box.classes(READ_ONLY_CLASS).props["tabindex"] = -1

    def _toggle(self, is_rush: bool) -> None:
        with self._saver.unless_locked():
            self._job.set_rush(is_rush)
            self._saver.save()
