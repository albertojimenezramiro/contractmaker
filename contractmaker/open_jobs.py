"""The jobs in use. Every browser tab gets the same instance of each one (ADR-0016).

NiceGUI runs the pages and their handlers on one event loop thread, so two calls never interleave.
"""

from collections import Counter
from collections.abc import Callable
from datetime import date, datetime
from typing import Protocol

from contractmaker.domain.calculation import contract_date
from contractmaker.domain.contract import Contract, ContractNotReadyError, ContractObstacle, GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.domain.job import Job
from contractmaker.domain.repository import JobRepository


class ContractStore(Protocol):
    """Where the PDF of each contract is left."""

    def save(self, number: ContractNumber, file_name: str, pdf: bytes, previous_file_name: str | None) -> None:
        """Leave the PDF of that job with that name, and remove its previous one if it had another name. Raises
        ContractNotSavedError."""
        ...


class OpenJobs:
    """Between the UI and the repository: a change in one tab never overwrites a change made in another."""

    def __init__(
        self,
        repository: JobRepository,
        clock: Callable[[], datetime],
        compose_pdf: Callable[[Contract], bytes],
        contract_store: ContractStore,
        designer: Designer,
    ) -> None:
        """`clock` returns the current instant, with its time zone."""
        self._repository = repository
        self._clock = clock
        self._compose_pdf = compose_pdf
        self._contract_store = contract_store
        self._designer = designer
        self._jobs: dict[ContractNumber, Job] = {}
        self._changes: Counter[ContractNumber] = Counter()

    def get(self, contract_number: ContractNumber) -> Job:
        if contract_number not in self._jobs:
            self._jobs[contract_number] = self._repository.get(contract_number)
        return self._jobs[contract_number]

    def create(self, client_name: str, project_name: str, start_date: date | None) -> Job:
        """Add a job with its three data and the next contract number, in the year it is now in Spain (RF-1, RF-2)."""
        year = contract_date(self._clock()).year
        number = ContractNumber.following(self._repository.last_contract_number(), year)
        job = Job(number, client_name=client_name, project_name=project_name, start_date=start_date)
        self._repository.add(job)
        self._jobs[number] = job
        return job

    def save(self, job: Job) -> None:
        # Counted before saving: the change is in the shared job even if it cannot be saved.
        self._changes[job.contract_number] += 1
        self._repository.save(job)

    def changes_of(self, job: Job) -> int:
        """How many times that job has been changed, so that a page can tell whether another one has done it."""
        return self._changes[job.contract_number]

    def contract_obstacles(self, job: Job) -> tuple[ContractObstacle, ...]:
        """Everything that keeps the contract of that job from being generated today: what the job lacks and, after it,
        what the designer lacks (RF-22, RF-30)."""
        return self._obstacles_on(job, contract_date(self._clock()))

    def _obstacles_on(self, job: Job, day: date) -> tuple[ContractObstacle, ...]:
        return job.contract_obstacles(day) + self._designer.contract_obstacles()

    def generate_contract(self, job: Job) -> str:
        """Leave the PDF of the contract of that job in the output directory, lock the job and return the name of the
        file (RF-23, RF-40).

        In the order of ADR-0023, with the job saved last: it is what confirms that the contract was generated. If any
        step fails, the job stays "en preparación" with the PDF it had. Raises JobLockedError, ContractNotReadyError,
        ContractNotSavedError and JobNotSavedError. It never yields, so no other tab changes the job meanwhile.
        """
        day = contract_date(self._clock())
        # A locked job is refused as such by the job itself, whatever the designer lacks.
        if not job.is_locked and self._designer.contract_obstacles():
            raise ContractNotReadyError(self._obstacles_on(job, day))
        contract = job.contract(day)
        pdf = self._compose_pdf(contract)
        previous = job.last_pdf
        self._contract_store.save(
            contract.number, contract.file_name, pdf, None if previous is None else previous.file_name
        )
        job.mark_pdf_generated(GeneratedPdf(contract.contract_date, contract.file_name))
        try:
            self._repository.save(job)
        except BaseException:
            # Whatever the error: every tab shares this instance, and it must not stay locked only in memory.
            job.undo_pdf_generated(previous)
            raise
        self._changes[job.contract_number] += 1
        return contract.file_name

    def reopen(self, job: Job) -> None:
        """Put a job with its PDF generated back "en preparación" and save it (RF-40). The PDF stays where it is.

        A job that is not locked is left as it is: another tab has already reopened it. If it cannot be saved, it stays
        locked. Raises JobNotSavedError. It never yields, so no other tab sees it half done.
        """
        if not job.is_locked:
            return
        previous = job.last_pdf
        assert previous is not None, "a locked job has its PDF"
        job.reopen()
        try:
            self._repository.save(job)
        except BaseException:
            # As in generate_contract: the shared instance must not be open only in memory.
            job.mark_pdf_generated(previous)
            raise
        self._changes[job.contract_number] += 1

    def list_jobs(self) -> list[Job]:
        """Every job, from the highest number to the lowest, with the open instances."""
        return [self._jobs.setdefault(job.contract_number, job) for job in self._repository.list_jobs()]
