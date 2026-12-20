"""Saving a job from its page, and the notice when it cannot be saved."""

import logging

from nicegui import ui

from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice

CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."

logger = logging.getLogger(__name__)


class JobSaver(ui.element):
    """Saves a job for all the components of its page, which share this one and its notice.

    If a change cannot be saved, the notice says so until a save goes well, whichever component asks for it: the whole
    job is saved, so nothing is left pending (RNF-7). The change stays in the job.

    It has to be a direct child of the page: it stays in sight when the page scrolls, but only within its container.

    States (in the state catalog): "no guardado".
    """

    def __init__(self, open_jobs: OpenJobs, job: Job) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._job = job
        # Above the fields, which would otherwise be drawn over it when they scroll under it.
        self.classes("sticky top-0 z-10")
        with self:
            # In sight while there is a change to save.
            self._not_saved = Notice(CHANGE_NOT_SAVED, "negative")
        self._show_notice(False)

    def save(self) -> None:
        try:
            self._open_jobs.save(self._job)
        except JobNotSavedError:
            # The technical detail, chained to the error, goes only to the log. A warning and not an error: the tool
            # has handled it and told the designer.
            logger.warning("The change to the job could not be saved", exc_info=True)
            self._show_notice(True)
            return
        self._show_notice(False)

    def retry(self) -> None:
        """Save if the last attempt failed."""
        if self._not_saved.visible:
            self.save()

    def _show_notice(self, visible: bool) -> None:
        self._not_saved.set_visibility(visible)
        # Also itself: an empty element would leave a gap in the page.
        self.set_visibility(visible)
