"""A single instance of each job for every browser tab (ADR-0016)."""

from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.sqlite_repository import SqliteJobRepository


def _clock(*moment: int) -> Callable[[], datetime]:
    return lambda: datetime(*moment, tzinfo=UTC)


@pytest.fixture
def repository(tmp_path: Path) -> Iterator[SqliteJobRepository]:
    sqlite_repository = SqliteJobRepository(tmp_path)
    yield sqlite_repository
    sqlite_repository.close()


@pytest.fixture
def open_jobs(repository: SqliteJobRepository) -> OpenJobs:
    return OpenJobs(repository, _clock(2026, 12, 10, 12, 0))


def test_a_job_is_the_same_object_every_time(open_jobs: OpenJobs, repository: SqliteJobRepository) -> None:
    """RNF-7, ADR-0016: every tab gets the same instance, whether it asks for one job or for the list."""
    repository.add(Job(ContractNumber(2026, 25)))
    [listed] = open_jobs.list_jobs()
    assert open_jobs.get(ContractNumber(2026, 25)) is listed
    assert open_jobs.get(ContractNumber(2026, 25)) is listed
    assert open_jobs.list_jobs() == [listed]


def test_a_created_job_is_the_open_one(open_jobs: OpenJobs) -> None:
    """ADR-0016: the object returned on creation is the common instance."""
    created = open_jobs.create("Interiorismos García", "", None)
    assert open_jobs.get(created.contract_number) is created
    assert open_jobs.list_jobs() == [created]


def test_a_created_job_has_no_date_of_a_last_pdf(open_jobs: OpenJobs) -> None:
    """RF-5: no PDF of a job just created has been generated, as returned and as listed."""
    created = open_jobs.create("Interiorismos García", "Reforma para baño estrecho", None)
    assert created.last_pdf_date is None
    assert [job.last_pdf_date for job in open_jobs.list_jobs()] == [None]


def test_changes_from_two_tabs_do_not_overwrite_each_other(
    open_jobs: OpenJobs, repository: SqliteJobRepository, tmp_path: Path
) -> None:
    """RNF-7, ADR-0016: one tab changes the client and another the project; the database keeps both."""
    repository.add(Job(ContractNumber(2026, 25)))
    first_tab = open_jobs.get(ContractNumber(2026, 25))
    second_tab = open_jobs.get(ContractNumber(2026, 25))

    first_tab.set_client_name("Interiorismos García")
    open_jobs.save(first_tab)
    second_tab.set_project_name("Baño")
    open_jobs.save(second_tab)

    reader = SqliteJobRepository(tmp_path)
    stored = reader.get(ContractNumber(2026, 25))
    reader.close()
    assert (stored.client_name, stored.project_name) == ("Interiorismos García", "Baño")


def test_two_creations_get_consecutive_numbers(open_jobs: OpenJobs, repository: SqliteJobRepository) -> None:
    """RF-2, RNF-7: two tabs creating one after the other do not repeat the number."""
    first = open_jobs.create("Interiorismos García", "", None)
    second = open_jobs.create("", "", None)
    assert (first.contract_number, second.contract_number) == (ContractNumber(2026, 25), ContractNumber(2026, 26))
    assert [job.contract_number for job in repository.list_jobs()] == [
        ContractNumber(2026, 26),
        ContractNumber(2026, 25),
    ]
    assert repository.get(ContractNumber(2026, 25)).client_name == "Interiorismos García"


def test_the_year_of_a_new_job_is_the_one_in_spain(repository: SqliteJobRepository) -> None:
    """RF-2, RF-29: at 00:30 of 1 January in Madrid the job already belongs to the new year (CA-8)."""
    repository.add(Job(ContractNumber(2026, 32)))
    open_jobs = OpenJobs(repository, _clock(2026, 12, 31, 23, 30))
    assert open_jobs.create("", "", None).contract_number == ContractNumber(2027, 33)


def test_a_job_is_created_with_the_three_data(open_jobs: OpenJobs) -> None:
    """RF-1: the client, the project and the start date are given at once when creating the job (CA-1)."""
    created = open_jobs.create("Interiorismos García", "Reforma para baño estrecho", date(2027, 2, 5))
    assert (created.contract_number, created.client_name, created.project_name, created.start_date) == (
        ContractNumber(2026, 25),
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
    )
    assert open_jobs.get(ContractNumber(2026, 25)) is created


class _FailingAddRepository(InMemoryJobRepository):
    """A repository whose disk refuses writes while `failing` is true."""

    def __init__(self) -> None:
        super().__init__()
        self.failing = True

    def add(self, job: Job) -> None:
        if self.failing:
            raise JobNotSavedError
        super().add(job)


def test_a_job_that_cannot_be_saved_is_not_open_and_does_not_take_its_number() -> None:
    """RNF-7: if adding fails, the error reaches the caller, the job is neither open nor listed and its number is free."""
    repository = _FailingAddRepository()
    open_jobs = OpenJobs(repository, _clock(2026, 12, 10, 12, 0))
    with pytest.raises(JobNotSavedError):
        open_jobs.create("Interiorismos García", "", None)
    assert open_jobs.list_jobs() == []
    with pytest.raises(KeyError):
        open_jobs.get(ContractNumber(2026, 25))

    repository.failing = False
    assert open_jobs.create("Interiorismos García", "", None).contract_number == ContractNumber(2026, 25)


def test_the_number_of_a_job_not_written_to_the_database_is_not_lost(
    open_jobs: OpenJobs, repository: SqliteJobRepository
) -> None:
    """RNF-7: after a creation the database refused, the next job created in 2026 gets 20260026."""
    open_jobs.create("Interiorismos García", "Reforma para baño estrecho", date(2027, 2, 5))
    repository._connection.execute("PRAGMA query_only=ON")
    with pytest.raises(JobNotSavedError):
        open_jobs.create("Óscar Armendía Pérez", "", None)

    repository._connection.execute("PRAGMA query_only=OFF")
    assert open_jobs.create("Óscar Armendía Pérez", "", None).contract_number == ContractNumber(2026, 26)
