"""The job, with the client, the project, its contract number and its status."""

from enum import StrEnum


class JobStatus(StrEnum):
    """Where a job stands with respect to its PDF."""

    DRAFT = "draft"
    PDF_GENERATED = "pdf_generated"


class JobLockedError(Exception):
    """A change to a job with a generated PDF. The message is in Spanish: the designer reads it."""


class Job:
    """A job of a client. Its attributes are read-only: every change goes through a method that checks the lock."""

    def __init__(
        self,
        contract_number: int,
        client_name: str = "",
        project_name: str = "",
        status: JobStatus = JobStatus.DRAFT,
    ) -> None:
        self._contract_number = contract_number
        self._client_name = client_name
        self._project_name = project_name
        self._status = status

    @property
    def contract_number(self) -> int:
        return self._contract_number

    @property
    def client_name(self) -> str:
        return self._client_name

    @property
    def project_name(self) -> str:
        return self._project_name

    @property
    def status(self) -> JobStatus:
        return self._status

    def set_client_name(self, client_name: str) -> None:
        self._check_unlocked()
        self._client_name = client_name

    def set_project_name(self, project_name: str) -> None:
        self._check_unlocked()
        self._project_name = project_name

    def mark_pdf_generated(self) -> None:
        """Lock the job: it stays as it went out in the PDF (RF-40)."""
        self._status = JobStatus.PDF_GENERATED

    def reopen(self) -> None:
        """Put the job back "en preparación" so that it can be changed."""
        self._status = JobStatus.DRAFT

    def _check_unlocked(self) -> None:
        if self._status is JobStatus.PDF_GENERATED:
            raise JobLockedError(
                f"El encargo {self._contract_number} tiene el PDF generado: "
                "vuelve a ponerlo en preparación para cambiarlo."
            )
