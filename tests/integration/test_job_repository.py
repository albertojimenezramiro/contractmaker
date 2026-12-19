"""Common behaviour of every JobRepository implementation (ADR-0016, ADR-0010)."""

import sqlite3
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobNotSavedError, JobStatus
from contractmaker.domain.repository import DuplicateJobError, JobRepository
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.migrations import DatabaseUnavailableError
from contractmaker.persistence.sqlite_repository import DATABASE_NAME, SqliteJobRepository


@pytest.fixture(params=["memory", "sqlite"])
def repository(request: pytest.FixtureRequest, tmp_path: Path) -> Iterator[JobRepository]:
    if request.param == "memory":
        yield InMemoryJobRepository()
        return
    sqlite_repository = SqliteJobRepository(tmp_path)
    yield sqlite_repository
    sqlite_repository.close()


def _data(job: Job) -> tuple[ContractNumber, str, str, JobStatus]:
    return job.contract_number, job.client_name, job.project_name, job.status


def test_added_job_can_be_obtained(repository: JobRepository) -> None:
    """RF-4, ADR-0016: what is added is obtained back with all its data."""
    repository.add(Job(ContractNumber(2026, 25), client_name="Interiorismos García", project_name="Baño"))
    assert _data(repository.get(ContractNumber(2026, 25))) == (
        ContractNumber(2026, 25),
        "Interiorismos García",
        "Baño",
        JobStatus.DRAFT,
    )


def test_missing_job_is_a_key_error(repository: JobRepository) -> None:
    """ADR-0016: asking for a number that does not exist is an error."""
    with pytest.raises(KeyError):
        repository.get(ContractNumber(2026, 25))


def test_adding_an_existing_number_is_an_error(repository: JobRepository) -> None:
    """RF-2, ADR-0016: two jobs never share a number, so adding does not overwrite."""
    repository.add(Job(ContractNumber(2026, 25), client_name="Interiorismos García"))
    with pytest.raises(DuplicateJobError):
        repository.add(Job(ContractNumber(2026, 25), client_name="Otro"))
    assert repository.get(ContractNumber(2026, 25)).client_name == "Interiorismos García"


def test_saved_change_is_kept(repository: JobRepository) -> None:
    """RF-4, ADR-0016: saving stores the whole job, status included."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)
    job.set_client_name("Interiorismos García")
    job.set_project_name("Baño")
    job.mark_pdf_generated()
    repository.save(job)
    assert _data(repository.get(ContractNumber(2026, 25))) == (
        ContractNumber(2026, 25),
        "Interiorismos García",
        "Baño",
        JobStatus.PDF_GENERATED,
    )


def test_jobs_are_listed_from_the_highest_number(repository: JobRepository) -> None:
    """RF-4, ADR-0016: the list goes from the highest contract number to the lowest."""
    for number in (ContractNumber(2026, 26), ContractNumber(2026, 25), ContractNumber(2027, 27)):
        repository.add(Job(number))
    assert [job.contract_number for job in repository.list_jobs()] == [
        ContractNumber(2027, 27),
        ContractNumber(2026, 26),
        ContractNumber(2026, 25),
    ]


def test_last_contract_number_of_an_empty_repository_is_none(repository: JobRepository) -> None:
    """RF-2, ADR-0016: with no jobs there is no last number."""
    assert repository.list_jobs() == []
    assert repository.last_contract_number() is None


@pytest.mark.parametrize(
    ("numbers", "last"),
    [
        ((ContractNumber(2026, 26), ContractNumber(2027, 27)), ContractNumber(2027, 27)),
        ((ContractNumber(2027, 27), ContractNumber(2026, 26)), ContractNumber(2027, 27)),
        ((ContractNumber(2027, 26), ContractNumber(2026, 27)), ContractNumber(2026, 27)),
    ],
    ids=["in order", "added in reverse", "clock gone backwards"],
)
def test_last_contract_number_is_the_one_with_the_highest_sequence(
    repository: JobRepository, numbers: tuple[ContractNumber, ContractNumber], last: ContractNumber
) -> None:
    """RF-2: the sequence never restarts, so the last job is the one with the highest sequence, whatever its year."""
    for number in numbers:
        repository.add(Job(number))
    assert repository.last_contract_number() == last


def test_unsaved_change_is_not_kept(repository: JobRepository) -> None:
    """ADR-0016: the repository holds what was saved, not the object that was handed to it."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)
    job.set_client_name("Interiorismos García")
    assert repository.get(ContractNumber(2026, 25)).client_name == ""


@pytest.mark.parametrize("start_date", [date(2027, 2, 5), None], ids=["with a date", "without a date"])
def test_the_start_date_is_kept_when_added(repository: JobRepository, start_date: date | None) -> None:
    """RF-4: a job added with a start date, or with none, has it when it is obtained and when it is listed."""
    repository.add(
        Job(ContractNumber(2026, 25), "Interiorismos García", "Reforma para baño estrecho", start_date=start_date)
    )
    assert repository.get(ContractNumber(2026, 25)).start_date == start_date
    assert [job.start_date for job in repository.list_jobs()] == [start_date]


def test_a_change_of_the_start_date_is_kept(repository: JobRepository) -> None:
    """RF-4: changing the date from 05/02/2027 to 13/02/2027 and saving keeps it; emptying it and saving leaves none."""
    job = Job(ContractNumber(2026, 25), "Interiorismos García", start_date=date(2027, 2, 5))
    repository.add(job)

    job.set_start_date(date(2027, 2, 13))
    repository.save(job)
    assert repository.get(ContractNumber(2026, 25)).start_date == date(2027, 2, 13)

    job.set_start_date(None)
    repository.save(job)
    assert repository.get(ContractNumber(2026, 25)).start_date is None


def test_the_date_of_the_last_pdf_is_not_kept(repository: JobRepository) -> None:
    """RF-5: no PDF is generated yet, so a job is read without the date of a last one, obtained or listed."""
    repository.add(Job(ContractNumber(2026, 25), "Interiorismos García", last_pdf_date=date(2026, 12, 16)))
    assert repository.get(ContractNumber(2026, 25)).last_pdf_date is None
    assert [job.last_pdf_date for job in repository.list_jobs()] == [None]


def test_the_start_date_is_stored_as_iso_text(tmp_path: Path) -> None:
    """RF-4, ADR-0016: 05/02/2027 is stored as "2027-02-05", year, month and day, whose alphabetical order is the
    chronological one; any other program that reads the database understands the same date."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(ContractNumber(2026, 25), "Interiorismos García", start_date=date(2027, 2, 5)))
    repository.add(Job(ContractNumber(2026, 26), "Óscar Armendía Pérez", start_date=date(2027, 1, 13)))
    rows = repository._connection.execute("SELECT contract_number, start_date FROM jobs ORDER BY start_date").fetchall()
    repository.close()
    assert rows == [(20260026, "2027-01-13"), (20260025, "2027-02-05")]


def test_jobs_are_still_there_with_a_new_connection(tmp_path: Path) -> None:
    """RF-4: closing and opening the database again keeps every job and its data."""
    first = SqliteJobRepository(tmp_path)
    job = Job(ContractNumber(2026, 25), client_name="Interiorismos García", project_name="Baño")
    first.add(job)
    job.mark_pdf_generated()
    first.save(job)
    first.close()

    second = SqliteJobRepository(tmp_path)
    assert _data(second.get(ContractNumber(2026, 25))) == (
        ContractNumber(2026, 25),
        "Interiorismos García",
        "Baño",
        JobStatus.PDF_GENERATED,
    )
    second.close()


def test_database_uses_the_classic_journal_and_extra_synchronous(tmp_path: Path) -> None:
    """ADR-0016, RNF-7: no WAL, even if the file had it, and every commit stays on disk after a power loss.

    With the classic journal only EXTRA (3) syncs the directory after deleting the journal; with FULL (2) the
    last commit can be rolled back on reboot.
    """
    with sqlite3.connect(tmp_path / DATABASE_NAME) as connection:
        connection.execute("PRAGMA journal_mode=WAL")
    connection.close()

    repository = SqliteJobRepository(tmp_path)
    assert repository._connection.execute("PRAGMA journal_mode").fetchone() == ("delete",)
    assert repository._connection.execute("PRAGMA synchronous").fetchone() == (3,)
    repository.close()


def test_database_rejects_an_unknown_status(tmp_path: Path) -> None:
    """ADR-0016: the schema only admits the two statuses of a job."""
    repository = SqliteJobRepository(tmp_path)
    with pytest.raises(sqlite3.IntegrityError):
        repository._connection.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status) VALUES (20260025, '', '', 'sent')"
        )
    repository.close()


def test_other_broken_constraints_are_not_reported_as_a_duplicate(tmp_path: Path) -> None:
    """ADR-0016: only a repeated contract number is a duplicate job."""
    repository = SqliteJobRepository(tmp_path)
    job = Job(ContractNumber(2026, 25))
    # Behind the constructor, which would strip it: NULL breaks the NOT NULL constraint of the client.
    job._client_name = None  # type: ignore[assignment]
    with pytest.raises(sqlite3.IntegrityError):
        repository.add(job)
    repository.close()


def test_a_broken_constraint_when_saving_is_not_a_job_not_saved(tmp_path: Path) -> None:
    """ADR-0016: a broken constraint is a bug and not a write failure, so saving lets it out as it is."""
    repository = SqliteJobRepository(tmp_path)
    job = Job(ContractNumber(2026, 25), "Interiorismos García")
    repository.add(job)
    # Behind the setter, which would strip it: NULL breaks the NOT NULL constraint of the client.
    job._client_name = None  # type: ignore[assignment]
    with pytest.raises(sqlite3.IntegrityError):
        repository.save(job)
    repository.close()


@pytest.fixture
def read_only_repository(tmp_path: Path) -> Iterator[SqliteJobRepository]:
    """A database with 20260025 of "Interiorismos García" that no longer admits writes, as in a read-only directory.

    The tests run as root in Docker, where permissions do not stop anything, so SQLite is told to refuse writes.
    """
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(ContractNumber(2026, 25), "Interiorismos García"))
    repository._connection.execute("PRAGMA query_only=ON")
    yield repository
    repository.close()


def test_a_job_that_cannot_be_written_is_not_created(read_only_repository: SqliteJobRepository) -> None:
    """RNF-7: creating fails with the job not saved error, and only the job that was there is in the database."""
    with pytest.raises(JobNotSavedError):
        read_only_repository.add(Job(ContractNumber(2026, 26), "Óscar Armendía Pérez"))
    assert [job.contract_number for job in read_only_repository.list_jobs()] == [ContractNumber(2026, 25)]


def test_a_change_that_cannot_be_written_is_not_kept(read_only_repository: SqliteJobRepository) -> None:
    """RNF-7: saving a new client fails with the job not saved error, and the saved client does not change."""
    job = read_only_repository.get(ContractNumber(2026, 25))
    job.set_client_name("Estudio Pérez")
    with pytest.raises(JobNotSavedError):
        read_only_repository.save(job)
    assert read_only_repository.get(ContractNumber(2026, 25)).client_name == "Interiorismos García"


def test_the_job_not_saved_error_has_no_sqlite_detail(read_only_repository: SqliteJobRepository) -> None:
    """RNF-7: the SQLite text stays in the chained exception, for the log, and not in the error itself."""
    with pytest.raises(JobNotSavedError) as caught:
        read_only_repository.add(Job(ContractNumber(2026, 26)))
    assert isinstance(caught.value.__cause__, sqlite3.OperationalError)
    assert str(caught.value.__cause__) not in str(caught.value)
    assert "readonly" not in str(caught.value)


def _missing_collation_error() -> sqlite3.OperationalError:
    """A real SQLite error with an extended code of the SQLITE_ERROR family (SQLITE_ERROR_MISSING_COLLSEQ)."""
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("SELECT 1 WHERE 'a' = 'b' COLLATE missing")
    except sqlite3.OperationalError as error:
        return error
    finally:
        connection.close()
    raise AssertionError("SQLite accepted a collation that does not exist")


class _FailingConnection:
    """Answers every statement with the given SQLite error."""

    def __init__(self, error: sqlite3.Error) -> None:
        self._error = error

    def execute(self, sql: str, parameters: tuple[object, ...] = ()) -> None:
        raise self._error


def _fail_with(repository: SqliteJobRepository, operation: str, error: sqlite3.Error) -> None:
    connection = repository._connection
    repository._connection = _FailingConnection(error)  # type: ignore[assignment]
    try:
        getattr(repository, operation)(Job(ContractNumber(2026, 25)))
    finally:
        repository._connection = connection


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_damaged_database_is_a_job_not_saved(tmp_path: Path, operation: str) -> None:
    """RNF-7: a database damaged while the tool runs cannot keep the job, so it is a job not saved too."""
    repository = SqliteJobRepository(tmp_path)
    with pytest.raises(JobNotSavedError):
        _fail_with(repository, operation, sqlite3.DatabaseError("database disk image is malformed"))
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_misused_connection_is_not_a_job_not_saved(tmp_path: Path, operation: str) -> None:
    """ADR-0016: a programming error is a bug, not a write failure, so it comes out as it is."""
    repository = SqliteJobRepository(tmp_path)
    with pytest.raises(sqlite3.ProgrammingError):
        _fail_with(repository, operation, sqlite3.ProgrammingError("Cannot operate on a closed database."))
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_wrong_statement_is_not_a_job_not_saved(tmp_path: Path, operation: str) -> None:
    """ADR-0016: SQL that does not match the schema is a bug, not a write failure, although SQLite also reports it
    as an OperationalError; it comes out as it is."""
    repository = SqliteJobRepository(tmp_path)
    repository._connection.execute("ALTER TABLE jobs DROP COLUMN start_date")
    with pytest.raises(sqlite3.OperationalError, match="start_date"):
        getattr(repository, operation)(Job(ContractNumber(2026, 25)))
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_an_extended_generic_error_is_not_a_job_not_saved(tmp_path: Path, operation: str) -> None:
    """ADR-0018: a programming error with an extended code of the generic SQLITE_ERROR is a bug, not a write
    failure, so it comes out as it is."""
    repository = SqliteJobRepository(tmp_path)
    error = _missing_collation_error()
    assert error.sqlite_errorname == "SQLITE_ERROR_MISSING_COLLSEQ"
    with pytest.raises(sqlite3.OperationalError, match="collation"):
        _fail_with(repository, operation, error)
    repository.close()


def test_damaged_database_is_explained(tmp_path: Path) -> None:
    """RNF-7, ADR-0016: a file that is not a database gives a message in Spanish that names it."""
    database_path = tmp_path / DATABASE_NAME
    database_path.write_text("junk", encoding="utf-8")

    with pytest.raises(DatabaseUnavailableError) as caught:
        SqliteJobRepository(tmp_path)

    assert str(caught.value) == (
        f"La base de datos {database_path} está dañada o no es de ContractMaker. Recupera una copia de seguridad."
    )


def test_database_that_cannot_be_created_is_explained(tmp_path: Path) -> None:
    """RNF-7, ADR-0016: a data directory that cannot hold the database gives a message in Spanish.

    The tests run as root in Docker, where permissions do not stop anything, so the data directory is a file.
    """
    not_a_directory = tmp_path / "data"
    not_a_directory.write_text("", encoding="utf-8")

    with pytest.raises(DatabaseUnavailableError) as caught:
        SqliteJobRepository(not_a_directory)

    assert str(caught.value) == (
        f"No se puede abrir ni crear la base de datos {not_a_directory / DATABASE_NAME}. "
        "Comprueba que el directorio de datos existe y que tu usuario puede escribir en él."
    )
