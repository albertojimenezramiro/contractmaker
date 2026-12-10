"""Common behaviour of every JobRepository implementation (ADR-0014, ADR-0010)."""

import pytest

from contractmaker.domain.job import Job, JobStatus
from contractmaker.domain.repository import DuplicateJobError, JobRepository
from contractmaker.persistence.memory_repository import InMemoryJobRepository


@pytest.fixture(params=["memory"])
def repository(request: pytest.FixtureRequest) -> JobRepository:
    return InMemoryJobRepository()


def _data(job: Job) -> tuple[int, str, str, JobStatus]:
    return job.contract_number, job.client_name, job.project_name, job.status


def test_added_job_can_be_obtained(repository: JobRepository) -> None:
    """RF-4, ADR-0014: what is added is obtained back with all its data."""
    repository.add(Job(20260025, client_name="Interiorismos García", project_name="Baño"))
    assert _data(repository.get(20260025)) == (20260025, "Interiorismos García", "Baño", JobStatus.DRAFT)


def test_missing_job_is_a_key_error(repository: JobRepository) -> None:
    """ADR-0014: asking for a number that does not exist is an error."""
    with pytest.raises(KeyError):
        repository.get(20260025)


def test_adding_an_existing_number_is_an_error(repository: JobRepository) -> None:
    """RF-2, ADR-0014: two jobs never share a number, so adding does not overwrite."""
    repository.add(Job(20260025, client_name="Interiorismos García"))
    with pytest.raises(DuplicateJobError):
        repository.add(Job(20260025, client_name="Otro"))
    assert repository.get(20260025).client_name == "Interiorismos García"


def test_saved_change_is_kept(repository: JobRepository) -> None:
    """RF-4, ADR-0014: saving stores the whole job, status included."""
    job = Job(20260025)
    repository.add(job)
    job.set_client_name("Interiorismos García")
    job.set_project_name("Baño")
    job.mark_pdf_generated()
    repository.save(job)
    assert _data(repository.get(20260025)) == (20260025, "Interiorismos García", "Baño", JobStatus.PDF_GENERATED)


def test_jobs_are_listed_from_the_highest_number(repository: JobRepository) -> None:
    """RF-4, ADR-0014: the list goes from the highest contract number to the lowest."""
    for number in (20260026, 20260025, 20270027):
        repository.add(Job(number))
    assert [job.contract_number for job in repository.list_jobs()] == [20270027, 20260026, 20260025]


def test_last_contract_number_of_an_empty_repository_is_none(repository: JobRepository) -> None:
    """RF-2, ADR-0014: with no jobs there is no last number."""
    assert repository.list_jobs() == []
    assert repository.last_contract_number() is None


@pytest.mark.parametrize(
    ("numbers", "last"),
    [((20260026, 20270027), 20270027), ((20270027, 20260026), 20270027), ((20270026, 20260027), 20260027)],
    ids=["in order", "added in reverse", "clock gone backwards"],
)
def test_last_contract_number_is_the_one_with_the_highest_sequence(
    repository: JobRepository, numbers: tuple[int, int], last: int
) -> None:
    """RF-2: the sequence never restarts, so the last job is the one with the highest sequence, whatever its year."""
    for number in numbers:
        repository.add(Job(number))
    assert repository.last_contract_number() == last


def test_unsaved_change_is_not_kept(repository: JobRepository) -> None:
    """ADR-0014: the repository holds what was saved, not the object that was handed to it."""
    job = Job(20260025)
    repository.add(job)
    job.set_client_name("Interiorismos García")
    assert repository.get(20260025).client_name == ""
