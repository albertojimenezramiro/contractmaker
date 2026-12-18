"""Where jobs are kept, in domain terms. The implementations live in the persistence layer (ADR-0016)."""

from typing import Protocol

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job


class DuplicateJobError(Exception):
    """A job with that contract number is already stored."""


class JobRepository(Protocol):
    """Storage of jobs. It hands out new objects on every read."""

    def add(self, job: Job) -> None:
        """Store a new job. Raises DuplicateJobError if its number is taken, and JobNotSavedError if it cannot write."""
        ...

    def save(self, job: Job) -> None:
        """Store the whole job, in a single transaction. Raises JobNotSavedError if it cannot write."""
        ...

    def get(self, contract_number: ContractNumber) -> Job:
        """The job with that number. Raises KeyError if there is none."""
        ...

    def list_jobs(self) -> list[Job]:
        """Every job, from the highest contract number to the lowest."""
        ...

    def last_contract_number(self) -> ContractNumber | None:
        """Number of the last job in the sequence of RF-2, or None if there are no jobs."""
        ...
