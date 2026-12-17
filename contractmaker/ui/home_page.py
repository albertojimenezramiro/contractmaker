"""Home page component."""

from nicegui import ui

from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice
from contractmaker.ui.job_list import JobList
from contractmaker.ui.new_job_form import NewJobForm

DEMO_MODE_NOTICE = "Modo de demostración: los datos no se conservan al parar la herramienta."


class HomePage(ui.column):
    """Landing page of the tool: create a job and see them all.

    States (in the state catalog): "normal", "modo de demostración".
    """

    def __init__(self, open_jobs: OpenJobs, demo_mode: bool) -> None:
        super().__init__()
        with self:
            ui.label("ContractMaker").classes("text-h4")
            ui.label("Preparación de ofertas y contratos de 3DMagister")
            if demo_mode:
                Notice(DEMO_MODE_NOTICE, "warning")
            # The lambda looks job_list up when a job is created, once the list below exists.
            NewJobForm(open_jobs, on_created=lambda: job_list.refresh())
            job_list = JobList(open_jobs)
