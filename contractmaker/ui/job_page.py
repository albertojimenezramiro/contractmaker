"""The page of a job."""

from nicegui import ui

from contractmaker.domain.catalog import Catalog
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import EmptyState, PageHeader, StatusBadge
from contractmaker.ui.contract_generation import ContractGeneration
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_data_form import JobDataForm
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.pdf_generated_notice import PdfGeneratedNotice
from contractmaker.ui.required_document_list import RequiredDocumentList
from contractmaker.ui.rush_mark import RushMark

NO_SUCH_JOB = "No existe el encargo {number}."


def _find_job(open_jobs: OpenJobs, number: str) -> Job | None:
    """The job of that number, or None if the text is not a contract number or there is no job with it."""
    # Each except covers its own call only, so that a programming error is not taken for a job that does not exist.
    try:
        contract_number = ContractNumber.from_int(int(number))
    except ValueError:
        return None
    # int() also reads "+20260031", "2026_0031" or "020260031": only the number as it is written opens its job.
    if str(contract_number) != number:
        return None
    try:
        return open_jobs.get(contract_number)
    except KeyError:
        return None


class JobPage(ui.column):
    """A job, from the number in its address: its contract number, its status, its data, its deliverables, the
    documentation it asks for, its rush mark, its amounts and its deadlines, with the way back and, while it has no PDF, the button
    that generates its contract. Once generated, the page is drawn again as the job has been left, and also when that
    button finds that another page has changed the job.

    A job with a PDF is shown in read only, with a notice of the day it was generated that lets it be put back "en
    preparación", which draws the page again (RF-40).

    States (in the state catalog): "con datos", "sin datos", "encargo que no existe", "con PDF generado".
    """

    def __init__(self, open_jobs: OpenJobs, catalog: Catalog, number: str) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._catalog = catalog
        job = _find_job(open_jobs, number)
        with self:
            if job is None:
                PageHeader("Encargo", back=True)
                EmptyState(NO_SUCH_JOB.format(number=number))
                return
            self._draw(job)

    def _redraw(self, job: Job, has_unsaved_change: bool = False) -> ContractGeneration | None:
        self.clear()
        with self:
            return self._draw(job, has_unsaved_change)

    def _redraw_left_behind(self, job: Job, has_unsaved_change: bool) -> None:
        generation = self._redraw(job, has_unsaved_change)
        # A locked job no longer offers to generate.
        if generation is not None:
            generation.show_changed_elsewhere()

    def _draw(self, job: Job, has_unsaved_change: bool = False) -> ContractGeneration | None:
        """Draw the job, and return what generates its contract, if it is offered."""
        PageHeader(f"Encargo {job.contract_number}", back=True)
        # A direct child of the page, so that its notice stays in sight when the page scrolls.
        saver = JobSaver(self._open_jobs, job, on_locked=lambda: self._redraw(job))
        if job.is_locked:
            # A direct child of the page too.
            PdfGeneratedNotice(self._open_jobs, job, on_reopened=lambda: self._redraw(job))
        StatusBadge(job.status)
        with ui.column().classes("gap-8"):
            JobDataForm(job, saver)
            with ui.column().classes("gap-4"):
                deliverables = DeliverableList(job, saver, self._catalog.categories)
                if not job.is_locked:
                    DeliverablePicker(self._catalog.deliverable_types, on_add=deliverables.add)
            RequiredDocumentList(job, self._catalog.required_document_types, saver)
            # Right above the amounts, so that what changes with it is seen beside it.
            saver.on_save(RushMark(job, saver).refresh)
            saver.on_save(JobAmounts(job).refresh)
            saver.on_save(JobDeadlines(job, saver).refresh)
            # Drawing again must not lose the notice of a change that is not saved: trying again shows it if it fails.
            # A locked job has nothing left to save: it was saved whole when its contract was generated.
            if has_unsaved_change and not job.is_locked:
                saver.save()
            if job.is_locked:
                return None
            return ContractGeneration(
                self._open_jobs,
                job,
                saver,
                on_generated=lambda: self._redraw(job),
                on_behind=lambda: self._redraw_left_behind(job, saver.has_unsaved_change),
            )
