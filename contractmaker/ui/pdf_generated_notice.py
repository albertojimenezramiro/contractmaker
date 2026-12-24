"""The notice of a job with its PDF generated, with the button that puts it back "en preparación" (RF-40)."""

import logging
from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.formats import format_date
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice

PDF_GENERATED_ON = "PDF generado el {day}. Para cambiar algo, vuelve a ponerlo en preparación."
REOPEN = "Poner en preparación"
NOT_REOPENED = (
    "El encargo no se ha puesto en preparación, porque no se ha podido guardar. "
    "Comprueba que se puede escribir en el directorio de datos."
)

logger = logging.getLogger(__name__)


class PdfGeneratedNotice(ui.element):
    """Says the day the PDF of a locked job was generated and offers to put the job back "en preparación", without
    asking to confirm. Below, the notice of the last attempt if the job could not be saved.

    `on_reopened` is called once it is back, to draw the page again. Also when another tab had already done it.

    It has to be a direct child of the page: it stays in sight when the page scrolls, but only within its container.

    States (in the state catalog): "con PDF generado", "no se ha podido guardar".
    """

    def __init__(self, open_jobs: OpenJobs, job: Job, on_reopened: Callable[[], None]) -> None:
        super().__init__()
        assert job.last_pdf is not None, "a job with its PDF generated"
        self._open_jobs = open_jobs
        self._job = job
        self._on_reopened = on_reopened
        # Above the fields, which would otherwise be drawn over it when they scroll under it.
        self.classes("sticky top-0 z-10 flex flex-col gap-2")
        with self:
            text = PDF_GENERATED_ON.format(day=format_date(job.last_pdf.day))
            Notice(text, "warning", button=REOPEN, on_click=self.reopen)
            self._failure_area = ui.element()

    def reopen(self) -> None:
        """What the button does."""
        self._failure_area.clear()
        try:
            self._open_jobs.reopen(self._job)
        except JobNotSavedError:
            # The technical detail, chained to the error, goes only to the log (ADR-0018).
            logger.warning("The job could not be saved as reopened", exc_info=True)
            with self._failure_area:
                Notice(NOT_REOPENED, "negative")
        else:
            # Last: it takes this component off the page.
            self._on_reopened()
