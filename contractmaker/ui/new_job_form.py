"""Form to create a job."""

from collections.abc import Callable

from nicegui import ui

from contractmaker.open_jobs import OpenJobs


class NewJobForm(ui.row):
    """The client's name, which may be left empty, and the button that creates the job.

    States (in the state catalog): "vacío".
    """

    def __init__(self, open_jobs: OpenJobs, on_created: Callable[[], None]) -> None:
        super().__init__()
        self._open_jobs = open_jobs
        self._on_created = on_created
        self.classes("items-center")
        with self:
            self._client_name = ui.input("Cliente")
            ui.button("Crear encargo", on_click=self._create)

    def _create(self) -> None:
        # The project and the start date come with E1-1.3.
        self._open_jobs.create(self._client_name.value, project_name="", start_date=None)
        self._client_name.value = ""
        self._on_created()
