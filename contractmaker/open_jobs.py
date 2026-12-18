"""The jobs in use. Every browser tab gets the same instance of each one (ADR-0016).

NiceGUI runs the pages and their handlers on one event loop thread, so two calls never interleave.
"""

from collections.abc import Callable
from datetime import date, datetime

from contractmaker.domain.calculation import contract_date
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.domain.repository import JobRepository


class OpenJobs:
    """Between the UI and the repository: a change in one tab never overwrites a change made in another."""

    def __init__(self, repository: JobRepository, clock: Callable[[], datetime]) -> None:
        """`clock` returns the current instant, with its time zone."""
        self._repository = repository
        self._clock = clock
        self._jobs: dict[int, Job] = {}

    def get(self, contract_number: int) -> Job:
        if contract_number not in self._jobs:
            self._jobs[contract_number] = self._repository.get(contract_number)
        return self._jobs[contract_number]

    def create(self, client_name: str, project_name: str, start_date: date | None) -> Job:
        """Add a job with its three data and the next contract number, in the year it is now in Spain (RF-1, RF-2)."""
        year = contract_date(self._clock()).year
        last = self._repository.last_contract_number()
        number = int(ContractNumber.following(None if last is None else ContractNumber.from_int(last), year))
        job = Job(number, client_name=client_name, project_name=project_name, start_date=start_date)
        self._repository.add(job)
        self._jobs[number] = job
        return job

    def save(self, job: Job) -> None:
        self._repository.save(job)

    def list_jobs(self) -> list[Job]:
        """Every job, from the highest number to the lowest, with the open instances."""
        return [self._jobs.setdefault(job.contract_number, job) for job in self._repository.list_jobs()]
