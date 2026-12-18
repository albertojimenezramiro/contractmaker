"""The job, with the client, the project, its dates, its contract number and its status."""

from datetime import date
from enum import StrEnum

from contractmaker.domain.contract_number import ContractNumber


class JobStatus(StrEnum):
    """Where a job stands with respect to its PDF."""

    DRAFT = "draft"
    PDF_GENERATED = "pdf_generated"


class JobLockedError(Exception):
    """A change to a job with a generated PDF. The message is in Spanish: the designer reads it."""


class JobNotSavedError(Exception):
    """The job could not be written where it is kept: no write permission, a full disk, a failing disk.

    The repository raises it without the technical detail, which stays in the chained exception for the log.
    """


class Job:
    """A job of a client. Its attributes are read-only: every change goes through a method that checks the lock.

    The client and the project lose the spaces at their ends, so text made only of spaces is empty (RF-1).
    """

    def __init__(
        self,
        contract_number: ContractNumber,
        client_name: str = "",
        project_name: str = "",
        status: JobStatus = JobStatus.DRAFT,
        start_date: date | None = None,
        last_pdf_date: date | None = None,
    ) -> None:
        self._contract_number = contract_number
        self._client_name = client_name.strip()
        self._project_name = project_name.strip()
        self._start_date = start_date
        self._status = status
        self._last_pdf_date = last_pdf_date

    @property
    def contract_number(self) -> ContractNumber:
        return self._contract_number

    @property
    def client_name(self) -> str:
        return self._client_name

    @property
    def project_name(self) -> str:
        return self._project_name

    @property
    def start_date(self) -> date | None:
        return self._start_date

    @property
    def status(self) -> JobStatus:
        return self._status

    @property
    def last_pdf_date(self) -> date | None:
        """Day the last PDF of the job was generated, or None. The repositories do not keep it until PDFs exist."""
        return self._last_pdf_date

    def set_client_name(self, client_name: str) -> None:
        self._check_unlocked()
        self._client_name = client_name.strip()

    def set_project_name(self, project_name: str) -> None:
        self._check_unlocked()
        self._project_name = project_name.strip()

    def set_start_date(self, start_date: date | None) -> None:
        self._check_unlocked()
        self._start_date = start_date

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
