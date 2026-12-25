"""A single instance of each job for every browser tab (ADR-0016)."""

from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract import (
    Contract,
    ContractNotReadyError,
    ContractNotSavedError,
    ContractObstacle,
    GeneratedPdf,
    ObstacleReason,
)
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer, SignatureProblem
from contractmaker.domain.job import Job, JobLockedError, JobNotSavedError, JobStatus
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from tests.reference_jobs import reference_job

FILE_NAME = "20260031 - Interiorismos García.pdf"
SIGNED = Designer("Berta Ejemplo", "berta@example.org", "ES11", b"the image of the signature")


def _compose(contract: Contract) -> bytes:
    return f"%PDF of {contract.client_name} on {contract.contract_date}".encode()


def _clock(*moment: int) -> Callable[[], datetime]:
    return lambda: datetime(*moment, tzinfo=UTC)


@pytest.fixture
def repository(tmp_path: Path) -> Iterator[SqliteJobRepository]:
    sqlite_repository = SqliteJobRepository(tmp_path)
    yield sqlite_repository
    sqlite_repository.close()


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "output"
    directory.mkdir()
    return directory


@pytest.fixture
def open_jobs(repository: SqliteJobRepository, output_dir: Path) -> OpenJobs:
    return OpenJobs(repository, _clock(2026, 12, 10, 12, 0), _compose, ContractFolder(output_dir), SIGNED)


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


def test_the_year_of_a_new_job_is_the_one_in_spain(repository: SqliteJobRepository, output_dir: Path) -> None:
    """RF-2, RF-29: at 00:30 of 1 January in Madrid the job already belongs to the new year (CA-8)."""
    repository.add(Job(ContractNumber(2026, 32)))
    open_jobs = OpenJobs(repository, _clock(2026, 12, 31, 23, 30), _compose, ContractFolder(output_dir), SIGNED)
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


def test_a_job_that_cannot_be_saved_is_not_open_and_does_not_take_its_number(output_dir: Path) -> None:
    """RNF-7: if adding fails, the error reaches the caller, the job is neither open nor listed and its number is free."""
    repository = _FailingAddRepository()
    open_jobs = OpenJobs(repository, _clock(2026, 12, 10, 12, 0), _compose, ContractFolder(output_dir), SIGNED)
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


def _stored(tmp_path: Path) -> Job:
    """The job 20260031 as another start of the tool would read it."""
    reader = SqliteJobRepository(tmp_path)
    job = reader.get(ContractNumber(2026, 31))
    reader.close()
    return job


def _files(directory: Path) -> dict[str, bytes]:
    return {each.name: each.read_bytes() for each in directory.iterdir()}


def test_generating_leaves_the_pdf_and_locks_the_job(
    open_jobs: OpenJobs, repository: SqliteJobRepository, output_dir: Path, tmp_path: Path
) -> None:
    """RF-23, RF-40, ADR-0023: the PDF is in the output directory and the job is locked, also read from disk."""
    repository.add(reference_job())
    job = open_jobs.get(ContractNumber(2026, 31))

    assert open_jobs.generate_contract(job) == FILE_NAME

    assert _files(output_dir) == {FILE_NAME: "%PDF of Interiorismos García on 2026-12-10".encode()}
    expected = (JobStatus.PDF_GENERATED, GeneratedPdf(date(2026, 12, 10), FILE_NAME))
    assert (job.status, job.last_pdf) == expected
    stored = _stored(tmp_path)
    assert (stored.status, stored.last_pdf) == expected


def test_the_date_of_the_contract_is_the_one_in_spain(repository: SqliteJobRepository, output_dir: Path) -> None:
    """RF-29: at 23:30 UTC of 1 February it is already 2 February in Spain, for the PDF and for the job."""
    repository.add(reference_job())
    open_jobs = OpenJobs(repository, _clock(2027, 2, 1, 23, 30), _compose, ContractFolder(output_dir), SIGNED)
    job = open_jobs.get(ContractNumber(2026, 31))

    open_jobs.generate_contract(job)

    assert job.last_pdf_date == date(2027, 2, 2)
    assert _files(output_dir)[FILE_NAME].endswith(b"on 2027-02-02")


def test_generating_again_removes_the_pdf_with_the_previous_name(
    open_jobs: OpenJobs, repository: SqliteJobRepository, output_dir: Path
) -> None:
    """RF-23: a job back "en preparación" with another client leaves only the PDF with the new name."""
    repository.add(reference_job())
    job = open_jobs.get(ContractNumber(2026, 31))
    open_jobs.generate_contract(job)
    job.reopen()
    job.set_client_name("Estudio Norte")

    open_jobs.generate_contract(job)

    assert list(_files(output_dir)) == ["20260031 - Estudio Norte.pdf"]


def test_the_obstacles_are_those_of_today_in_spain(repository: SqliteJobRepository, output_dir: Path) -> None:
    """RF-22: the start date is compared with the day it is now in Spain, not with the one in UTC."""
    repository.add(reference_job())
    open_jobs = OpenJobs(repository, _clock(2027, 2, 5, 23, 30), _compose, ContractFolder(output_dir), SIGNED)
    job = open_jobs.get(ContractNumber(2026, 31))
    assert open_jobs.contract_obstacles(job) == (ContractObstacle(ObstacleReason.START_DATE_BEFORE_CONTRACT),)


def test_an_incomplete_job_writes_nothing(
    open_jobs: OpenJobs, repository: SqliteJobRepository, output_dir: Path, tmp_path: Path
) -> None:
    """RF-22: without a project there is no PDF and the job stays "en preparación"."""
    incomplete = reference_job()
    incomplete.set_project_name("")
    repository.add(incomplete)
    job = open_jobs.get(ContractNumber(2026, 31))

    with pytest.raises(ContractNotReadyError):
        open_jobs.generate_contract(job)

    assert _files(output_dir) == {}
    assert (job.status, job.last_pdf) == (JobStatus.DRAFT, None)
    assert _stored(tmp_path).status is JobStatus.DRAFT


class _FailingSaveRepository(InMemoryJobRepository):
    """A repository whose disk refuses to save while `failure` is an error."""

    def __init__(self) -> None:
        super().__init__()
        self.failure: BaseException | None = None

    def save(self, job: Job) -> None:
        if self.failure is not None:
            raise self.failure
        super().save(job)


class _Failing:
    """Composes and stores as usual, except for the step named in `step`."""

    def __init__(self, directory: Path) -> None:
        self.step = ""
        self._folder = ContractFolder(directory)

    def compose(self, contract: Contract) -> bytes:
        if self.step == "compose":
            raise ValueError("template failure")
        return _compose(contract)

    def save(self, number: ContractNumber, file_name: str, pdf: bytes, previous_file_name: str | None) -> None:
        if self.step == "write":
            raise ContractNotSavedError
        self._folder.save(number, file_name, pdf, previous_file_name)


@pytest.mark.parametrize(
    ("step", "failure"),
    [
        ("compose", ValueError),
        ("write", ContractNotSavedError),
        ("save", JobNotSavedError),
        # Any error, not only the expected one: the other tabs share the job.
        ("save", RuntimeError),
        # Nor only an Exception: an interrupted save does not leave the job locked either.
        ("save", KeyboardInterrupt),
    ],
)
def test_a_failure_in_any_step_leaves_the_job_in_draft_and_it_can_be_generated_again(
    output_dir: Path, step: str, failure: type[BaseException]
) -> None:
    """RF-23, RF-40, ADR-0023: the job is not locked, for another tab or where it is stored, and keeps the PDF it had."""
    previous = GeneratedPdf(date(2026, 12, 1), "20260031 - Estudio Norte.pdf")
    job = reference_job()
    job.mark_pdf_generated(previous)
    job.reopen()
    repository = _FailingSaveRepository()
    repository.add(job)
    failing = _Failing(output_dir)
    open_jobs = OpenJobs(repository, _clock(2026, 12, 10, 12, 0), failing.compose, failing, SIGNED)
    first_tab = open_jobs.get(ContractNumber(2026, 31))
    failing.step = step
    if step == "save":
        repository.failure = failure()

    with pytest.raises(failure):
        open_jobs.generate_contract(first_tab)

    second_tab = open_jobs.get(ContractNumber(2026, 31))
    stored = repository.get(ContractNumber(2026, 31))
    assert (second_tab.status, second_tab.last_pdf) == (JobStatus.DRAFT, previous)
    assert (stored.status, stored.last_pdf) == (JobStatus.DRAFT, previous)

    failing.step = ""
    repository.failure = None
    open_jobs.generate_contract(second_tab)
    assert repository.get(ContractNumber(2026, 31)).status is JobStatus.PDF_GENERATED


def test_a_second_tab_cannot_change_the_job_or_its_pdf(
    open_jobs: OpenJobs, repository: SqliteJobRepository, output_dir: Path, tmp_path: Path
) -> None:
    """RF-40, RNF-7, ADR-0016: two tabs on one job; after the first one generates, the second gets an error."""
    repository.add(reference_job())
    first_tab = open_jobs.get(ContractNumber(2026, 31))
    second_tab = open_jobs.get(ContractNumber(2026, 31))
    open_jobs.generate_contract(first_tab)
    generated = _files(output_dir)

    with pytest.raises(JobLockedError):
        second_tab.set_client_name("Estudio Norte")
    with pytest.raises(JobLockedError):
        open_jobs.generate_contract(second_tab)

    assert _files(output_dir) == generated
    stored = _stored(tmp_path)
    assert (stored.client_name, stored.last_pdf) == ("Interiorismos García", first_tab.last_pdf)


def test_the_changes_of_a_job_are_counted_even_if_they_cannot_be_saved(
    open_jobs: OpenJobs, repository: SqliteJobRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-22, ADR-0016: a change that cannot be saved is in the shared job too, so another page is behind."""
    repository.add(reference_job())
    job = open_jobs.get(ContractNumber(2026, 31))
    assert open_jobs.changes_of(job) == 0

    def refuse(job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(repository, "save", refuse)
    with pytest.raises(JobNotSavedError):
        open_jobs.save(job)

    assert open_jobs.changes_of(job) == 1


def _generated(open_jobs: OpenJobs, repository: SqliteJobRepository) -> Job:
    repository.add(reference_job())
    job = open_jobs.get(ContractNumber(2026, 31))
    open_jobs.generate_contract(job)
    return job


def test_reopening_puts_the_job_back_in_draft_and_keeps_its_pdf(
    open_jobs: OpenJobs, repository: SqliteJobRepository, output_dir: Path, tmp_path: Path
) -> None:
    """RF-40, RF-7: the job is "en preparación" with its last PDF, also where it is stored, and the file is not touched."""
    job = _generated(open_jobs, repository)
    pdf, files = job.last_pdf, _files(output_dir)
    changes = open_jobs.changes_of(job)

    open_jobs.reopen(job)

    stored = _stored(tmp_path)
    assert (job.status, job.last_pdf) == (JobStatus.DRAFT, pdf)
    assert (stored.status, stored.last_pdf) == (JobStatus.DRAFT, pdf)
    assert _files(output_dir) == files
    # So that a page drawn before knows that it is behind.
    assert open_jobs.changes_of(job) == changes + 1


# Any error, not only the expected one: the other tabs share the job.
@pytest.mark.parametrize("failure", [JobNotSavedError, RuntimeError, KeyboardInterrupt])
def test_a_job_that_cannot_be_saved_as_reopened_stays_locked(output_dir: Path, failure: type[BaseException]) -> None:
    """RF-40, RNF-7: the job keeps its PDF generated, for another tab and where it is stored, and can be tried again."""
    repository = _FailingSaveRepository()
    repository.add(reference_job())
    open_jobs = OpenJobs(repository, _clock(2026, 12, 10, 12, 0), _compose, ContractFolder(output_dir), SIGNED)
    first_tab = open_jobs.get(ContractNumber(2026, 31))
    open_jobs.generate_contract(first_tab)
    pdf, changes = first_tab.last_pdf, open_jobs.changes_of(first_tab)
    repository.failure = failure()

    with pytest.raises(failure):
        open_jobs.reopen(first_tab)

    second_tab = open_jobs.get(ContractNumber(2026, 31))
    stored = repository.get(ContractNumber(2026, 31))
    assert (second_tab.status, second_tab.last_pdf) == (JobStatus.PDF_GENERATED, pdf)
    assert (stored.status, stored.last_pdf) == (JobStatus.PDF_GENERATED, pdf)
    assert open_jobs.changes_of(second_tab) == changes

    repository.failure = None
    open_jobs.reopen(second_tab)
    assert repository.get(ContractNumber(2026, 31)).status is JobStatus.DRAFT


def test_a_second_tab_reopening_undoes_nothing(
    open_jobs: OpenJobs, repository: SqliteJobRepository, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """RF-40, RNF-7, ADR-0016: CA-14, on a job another tab has already reopened and changed, it neither fails nor
    saves."""
    first_tab = _generated(open_jobs, repository)
    second_tab = open_jobs.get(ContractNumber(2026, 31))
    open_jobs.reopen(first_tab)
    first_tab.set_project_name("Reforma de baño y aseo")
    open_jobs.save(first_tab)
    changes = open_jobs.changes_of(first_tab)

    def refuse(job: Job) -> None:
        raise AssertionError("nothing to save")

    monkeypatch.setattr(repository, "save", refuse)
    open_jobs.reopen(second_tab)

    assert (second_tab.status, second_tab.project_name) == (JobStatus.DRAFT, "Reforma de baño y aseo")
    assert open_jobs.changes_of(second_tab) == changes
    assert _stored(tmp_path).project_name == "Reforma de baño y aseo"


_SIGNATURE_PROBLEMS = [
    (SignatureProblem.MISSING, ObstacleReason.MISSING_SIGNATURE),
    (SignatureProblem.INVALID, ObstacleReason.INVALID_SIGNATURE),
    (SignatureProblem.TOO_LARGE, ObstacleReason.TOO_LARGE_SIGNATURE),
    (SignatureProblem.SIXTEEN_BIT_GRAYSCALE, ObstacleReason.SIXTEEN_BIT_GRAYSCALE_SIGNATURE),
]


def _unsigned(
    repository: SqliteJobRepository, output_dir: Path, problem: SignatureProblem = SignatureProblem.MISSING
) -> OpenJobs:
    designer = Designer("Berta Ejemplo", "berta@example.org", "ES11", problem)
    return OpenJobs(repository, _clock(2026, 12, 10, 12, 0), _compose, ContractFolder(output_dir), designer)


@pytest.mark.parametrize(("problem", "reason"), _SIGNATURE_PROBLEMS)
def test_without_a_signature_that_can_be_used_no_contract_is_generated(
    repository: SqliteJobRepository,
    output_dir: Path,
    tmp_path: Path,
    problem: SignatureProblem,
    reason: ObstacleReason,
) -> None:
    """RF-30, RF-22: no PDF is written, and the job stays "en preparación", also where it is stored."""
    repository.add(reference_job())
    open_jobs = _unsigned(repository, output_dir, problem)
    job = open_jobs.get(ContractNumber(2026, 31))

    with pytest.raises(ContractNotReadyError) as caught:
        open_jobs.generate_contract(job)

    assert caught.value.obstacles == (ContractObstacle(reason),)
    assert _files(output_dir) == {}
    assert (job.status, job.last_pdf) == (JobStatus.DRAFT, None)
    reader = SqliteJobRepository(tmp_path)
    assert reader.get(ContractNumber(2026, 31)).status is JobStatus.DRAFT
    reader.close()


def test_what_the_job_lacks_comes_before_what_the_designer_lacks(
    repository: SqliteJobRepository, output_dir: Path
) -> None:
    """RF-22, RF-30: everything at once, with the signature last, to ask and to generate."""
    open_jobs = _unsigned(repository, output_dir)
    job = open_jobs.create("Interiorismos García", "", date(2026, 12, 20))
    expected = tuple(
        ContractObstacle(each)
        for each in (
            ObstacleReason.MISSING_PROJECT,
            ObstacleReason.MISSING_DELIVERABLES,
            ObstacleReason.MISSING_DOCUMENTS,
            ObstacleReason.MISSING_SIGNATURE,
        )
    )

    assert open_jobs.contract_obstacles(job) == expected
    with pytest.raises(ContractNotReadyError) as caught:
        open_jobs.generate_contract(job)
    assert caught.value.obstacles == expected


def test_a_locked_job_is_refused_as_locked_also_without_a_signature(
    repository: SqliteJobRepository, output_dir: Path
) -> None:
    """RF-40, RF-30: what keeps it from being generated is that it already has its PDF."""
    job = reference_job()
    job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 1), FILE_NAME))
    repository.add(job)
    open_jobs = _unsigned(repository, output_dir)

    with pytest.raises(JobLockedError):
        open_jobs.generate_contract(open_jobs.get(ContractNumber(2026, 31)))
