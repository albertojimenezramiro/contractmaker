"""Generating the contract of a job from its page (RF-22, RF-23)."""

import logging
from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.contract import (
    ContractNotReadyError,
    ContractNotSavedError,
    ContractObstacle,
    ObstacleReason,
)
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import KEEP_THE_FOCUS, NOT_THE_SECOND_CLICK, Notice
from contractmaker.ui.estimate import deliverable_name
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
# What the notice says of each thing the job or the designer lacks, but for the hours, which name their deliverable.
_OBSTACLE_TEXTS = {
    ObstacleReason.MISSING_CLIENT: "Falta el cliente.",
    ObstacleReason.MISSING_PROJECT: "Falta el proyecto.",
    ObstacleReason.MISSING_START_DATE: "Falta la fecha de comienzo.",
    ObstacleReason.START_DATE_BEFORE_CONTRACT: "La fecha de comienzo es anterior a la fecha del contrato.",
    ObstacleReason.MISSING_DELIVERABLES: "Faltan los entregables.",
    ObstacleReason.MISSING_DOCUMENTS: "Falta la documentación requerida.",
    ObstacleReason.MISSING_SIGNATURE: (
        "Falta tu firma, «firma.png», en tu directorio de configuración. Después de ponerla, reinicia la herramienta."
    ),
    ObstacleReason.INVALID_SIGNATURE: (
        "Tu firma, «firma.png», no es una imagen PNG válida. Después de cambiarla, reinicia la herramienta."
    ),
    ObstacleReason.TOO_LARGE_SIGNATURE: (
        "Tu firma, «firma.png», es demasiado grande. Redúcela y reinicia la herramienta."
    ),
    ObstacleReason.SIXTEEN_BIT_GRAYSCALE_SIGNATURE: (
        "Tu firma, «firma.png», está en grises de 16 bits y no saldría bien en el PDF. "
        "Guárdala en 8 bits y reinicia la herramienta."
    ),
}
_MISSING_HOURS = "Faltan las horas del {deliverable}."
_REVISION_DAYS_BELOW_TURNAROUND = "El plazo de cambios, de {revision}, es menor que el de realización, de {turnaround}."

logger = logging.getLogger(__name__)


class ContractGeneration(ui.column):
    """The button that generates the contract of a job, the only primary one of its page, and above it the notice of why
    the last attempt did not generate it, which stays until the next one.

    The notice of a job that cannot be generated says at once everything that it or the designer lacks and every value of the page that is not
    valid. It follows the job as it is saved and goes when nothing is left to complete or correct.

    What has been written in a field and not left counts too: it is taken before generating, and if it is not valid the
    contract is not generated. `on_generated` is called once it is, to show the job as it has been left. Nor is it
    generated from a page left behind by another one: `on_behind` is called instead, to draw it again, unless
    something written in it is not valid, which would be lost.

    States (in the state catalog): "lista para generar", "falta algo", "falta la firma", "no se ha podido guardar", "cambiado en otra ventana".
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
        # Only while the last attempt has left something to complete.
        self._not_ready: Notice | None = None
        saver.on_save(self._bring_up_to_date)
        self.classes("gap-2")
        with self:
            self._notice_area = ui.element()
            # A double click would reach the button of the page drawn again, without the job having been read.
            button = ui.button(GENERATE)
            button.on("click", lambda: self.generate(), js_handler=NOT_THE_SECOND_CLICK)
            button.on("mousedown", js_handler=KEEP_THE_FOCUS)

    def generate(self) -> None:
        """What the button does."""
        self._notice_area.clear()
        self._not_ready = None
        # A locked job takes nothing more.
        all_taken = self._job.is_locked or self._saver.fields.take_pending()
        if not all_taken:
            self._show_not_ready()
            return
        # Only now: drawing the page again would lose what is written and could not be taken.
        if self._saver.is_behind:
            # Last: it takes this component off the page.
            self._on_behind()
            return
        try:
            file_name = self._open_jobs.generate_contract(self._job)
        except ContractNotReadyError:
            self._show_not_ready()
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

    def _show_failure(self, text: str) -> Notice:
        with self._notice_area:
            return Notice(text, "negative")

    def _show_not_ready(self) -> None:
        self._not_ready = self._show_failure(self._not_ready_text() or NOT_READY)

    def _bring_up_to_date(self) -> None:
        """Make the notice of what keeps the contract from being generated say what does now, and take it off if
        nothing does."""
        if self._not_ready is None:
            return
        text = self._not_ready_text()
        if text is None:
            self._notice_area.clear()
            self._not_ready = None
        else:
            self._not_ready.set_text(text)

    def _not_ready_text(self) -> str | None:
        """Everything to complete or correct, in one text, or None if there is nothing. A value that is not valid is not
        also told as missing."""
        corrections = self._saver.fields.corrections()
        replaced = {obstacle for correction in corrections for obstacle in correction.replaces}
        sentences = [
            self._obstacle_text(obstacle)
            for obstacle in self._open_jobs.contract_obstacles(self._job)
            if obstacle not in replaced
        ]
        sentences += [f"Corrige {correction.what}." for correction in corrections]
        return " ".join([NOT_READY, *sentences]) if sentences else None

    def _obstacle_text(self, obstacle: ContractObstacle) -> str:
        if obstacle.reason is ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND:
            days = self._job.revision_days()
            revision = "1 día" if days == 1 else f"{days} días"
            return _REVISION_DAYS_BELOW_TURNAROUND.format(revision=revision, turnaround=self._job.turnaround_days())
        if obstacle.deliverable is None:
            return _OBSTACLE_TEXTS[obstacle.reason]
        return _MISSING_HOURS.format(deliverable=deliverable_name(self._job, obstacle.deliverable))
