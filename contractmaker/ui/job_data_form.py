"""The data of a job."""

from nicegui import ui

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.formats import format_date
from contractmaker.open_jobs import OpenJobs


class JobDataForm(ui.row):
    """The client, the project and the start date of a job, read only for now.

    States (in the state catalog): "con datos", "vacío".
    """

    def __init__(self, open_jobs: OpenJobs, contract_number: ContractNumber) -> None:
        super().__init__()
        self.classes("items-start")
        job = open_jobs.get(contract_number)
        start_date = "" if job.start_date is None else format_date(job.start_date)
        with self:
            ui.input("Cliente", value=job.client_name).props("readonly").classes("w-80")
            ui.input("Proyecto", value=job.project_name).props("readonly").classes("w-80")
            ui.input("Fecha de comienzo", value=start_date).props("readonly")
