"""Generating the contract of a job from its page (RF-22, RF-23)."""

import logging
from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.contract import ContractNotReadyError, ContractNotSavedError
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import NOT_THE_SECOND_CLICK, Notice
from contractmaker.ui.job_saver import JobSaver

GENERATE = "Generar contrato"
NOT_READY = "No se puede generar el contrato."
PDF_NOT_SAVED = (
    "El contrato no se ha generado, porque no se ha podido guardar el PDF. "
    "Comprueba que se puede escribir en el directorio de salida."
)
JOB_NOT_SAVED = (
    "El contrato no se ha generado, porque no se ha podido guardar el encargo. "
    "Comprueba que se puede escribir en el directorio de datos."
)
CHANGED_ELSEWHERE = "El encargo ha cambiado en otra ventana. Comprueba los datos y vuelve a generar el contrato."
GENERATED = "PDF generado: {file_name}"

logger = logging.getLogger(__name__)


class ContractGeneration(ui.column):
    """The button that generates the contract of a job, the only primary one of its page, and above it the notice of why
    the last attempt did not generate it, which stays until the next one.

    What has been written in a field and not left counts too: it is taken before generating, and if it is not valid the
    contract is not generated. `on_generated` is called once it is, to show the job as it has been left. Nor is it
    generated from a page left behind by another one: `on_behind` is called instead, to draw it again, unless
    something written in it is not valid, which would be lost.

    States (in the state catalog): "lista para generar", "no se ha podido guardar", "cambiado en otra ventana".
    """

    def __init__(
        self,
        open_jobs: OpenJobs,
        job: Job,
        saver: JobSaver,
        on_generated: Callable[[], None],
        on_behind: Callable[[], None],
    ) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._job = job
        self._saver = saver
        self._on_generated = on_generated
        self._on_behind = on_behind
        self.classes("gap-2")
        with self:
            self._notice_area = ui.element()
            # A double click would reach the button of the page drawn again, without the job having been read.
            ui.button(GENERATE).on("click", lambda: self.generate(), js_handler=NOT_THE_SECOND_CLICK)

    def generate(self) -> None:
        """What the button does."""
        self._notice_area.clear()
        # A locked job takes nothing more.
        all_taken = self._job.is_locked or self._saver.fields.take_pending()
        if not all_taken:
            self._show_failure(NOT_READY)
            return
        # Only now: drawing the page again would lose what is written and could not be taken.
        if self._saver.is_behind:
            # Last: it takes this component off the page.
            self._on_behind()
            return
        try:
            file_name = self._open_jobs.generate_contract(self._job)
        except ContractNotReadyError:
            self._show_failure(NOT_READY)
        except ContractNotSavedError:
            # The technical detail, chained to the error, goes only to the log (ADR-0018).
            logger.warning("The PDF of the contract could not be saved", exc_info=True)
            self._show_failure(PDF_NOT_SAVED)
        except JobNotSavedError:
            logger.warning("The job of the generated contract could not be saved", exc_info=True)
            self._show_failure(JOB_NOT_SAVED)
        else:
            ui.notify(GENERATED.format(file_name=file_name), type="positive")
            # Last: it takes this component off the page.
            self._on_generated()

    def show_changed_elsewhere(self) -> None:
        """Tell that the contract was not generated because another page had changed the job."""
        self._show_failure(CHANGED_ELSEWHERE)

    def _show_failure(self, text: str) -> None:
        with self._notice_area:
            Notice(text, "negative")
