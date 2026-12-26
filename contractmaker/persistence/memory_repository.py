"""Job repository in memory, for the tests that do not test persistence."""

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, Job
from contractmaker.domain.repository import DuplicateJobError


def _copy(job: Job) -> Job:
    return Job(
        job.contract_number,
        job.client_name,
        job.project_name,
        job.status,
        job.start_date,
        job.last_pdf,
        # Copied too: shared, a note or some hours changed without saving would be kept. The lines do not change.
        deliverables=[
            Deliverable(deliverable.short_name, deliverable.description, deliverable.note, deliverable.estimate_lines)
            for deliverable in job.deliverables
        ],
        # The documents cannot change, so only the list of them is a new one.
        required_documents=job.required_documents,
        is_rush=job.is_rush,
        agreed_turnaround_days=job.agreed_turnaround_days,
        agreed_revision_days=job.agreed_revision_days,
    )


class InMemoryJobRepository:
    """Keeps copies of the jobs, so that it behaves like a database: only what is saved stays."""

    def __init__(self) -> None:
        self._jobs: dict[ContractNumber, Job] = {}

    def add(self, job: Job) -> None:
        if job.contract_number in self._jobs:
            raise DuplicateJobError(job.contract_number)
        self._jobs[job.contract_number] = _copy(job)

    def save(self, job: Job) -> None:
        self._jobs[job.contract_number] = _copy(job)

    def get(self, contract_number: ContractNumber) -> Job:
        return _copy(self._jobs[contract_number])

    def list_jobs(self) -> list[Job]:
        return [_copy(self._jobs[number]) for number in sorted(self._jobs, reverse=True)]

    def last_contract_number(self) -> ContractNumber | None:
        return max(self._jobs, key=lambda number: number.sequence, default=None)
