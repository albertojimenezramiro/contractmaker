"""The page of a job."""

from nicegui import ui

from contractmaker.domain.catalog import Catalog
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import EmptyState, PageHeader, StatusBadge
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_data_form import JobDataForm
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.required_document_list import RequiredDocumentList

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
    documentation it asks for, its amounts and its deadlines, with the way back.

    States (in the state catalog): "con datos", "sin datos", "encargo que no existe".
    """

    def __init__(self, open_jobs: OpenJobs, catalog: Catalog, number: str) -> None:
        super().__init__()
        job = _find_job(open_jobs, number)
        with self:
            if job is None:
                PageHeader("Encargo", back=True)
                EmptyState(NO_SUCH_JOB.format(number=number))
                return
            PageHeader(f"Encargo {job.contract_number}", back=True)
            saver = JobSaver(open_jobs, job)
            StatusBadge(job.status)
            with ui.column().classes("gap-8"):
                JobDataForm(job, saver)
                with ui.column().classes("gap-4"):
                    deliverables = DeliverableList(job, saver, catalog.categories)
                    DeliverablePicker(catalog.deliverable_types, on_add=deliverables.add)
                RequiredDocumentList(job, catalog.required_document_types, saver)
                saver.on_save(JobAmounts(job).refresh)
                saver.on_save(JobDeadlines(job).refresh)
