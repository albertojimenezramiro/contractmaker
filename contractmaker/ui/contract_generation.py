"""Generating the contract of a job from its page (RF-22, RF-23)."""

import logging
from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.contract import ContractNotReadyError, ContractNotSavedError
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice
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
GENERATED = "PDF generado: {file_name}"

logger = logging.getLogger(__name__)


class ContractGeneration(ui.column):
    """The button that generates the contract of a job, the only primary one of its page, and above it the notice of why
    the last attempt did not generate it, which stays until the next one.

    What has been written in a field and not left counts too: it is taken before generating, and if it is not valid the
    contract is not generated. `on_generated` is called once it is, to show the job as it has been left.

    States (in the state catalog): "lista para generar", "no se ha podido guardar".
    """

    def __init__(self, open_jobs: OpenJobs, job: Job, saver: JobSaver, on_generated: Callable[[], None]) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._job = job
        self._saver = saver
        self._on_generated = on_generated
        self.classes("gap-2")
        with self:
            self._notice_area = ui.element()
            ui.button(GENERATE, on_click=self.generate)

    def generate(self) -> None:
        """What the button does."""
        self._notice_area.clear()
        if not self._saver.fields.take_pending():
            self._show_failure(NOT_READY)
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

    def _show_failure(self, text: str) -> None:
        with self._notice_area:
            Notice(text, "negative")
