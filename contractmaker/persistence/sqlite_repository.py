"""Job repository in SQLite, the only module that reads and writes the database (ADR-0016)."""

import sqlite3
from collections import defaultdict
from collections.abc import Iterable
from datetime import date
from pathlib import Path

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, Job, JobNotSavedError, JobStatus, RequiredDocument
from contractmaker.domain.repository import DuplicateJobError
from contractmaker.persistence.migrations import DatabaseUnavailableError, migrate
from contractmaker.persistence.transaction import transaction

DATABASE_NAME = "contractmaker.sqlite3"

_SELECT = "SELECT contract_number, client_name, project_name, status, start_date FROM jobs"
_INSERT = "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date) VALUES (?, ?, ?, ?, ?)"
_UPSERT = f"""{_INSERT}
    ON CONFLICT (contract_number) DO UPDATE SET
        client_name = excluded.client_name,
        project_name = excluded.project_name,
        status = excluded.status,
        start_date = excluded.start_date
"""

_SELECT_DELIVERABLES = "SELECT contract_number, short_name, description, note FROM deliverables"
_DELETE_DELIVERABLES = "DELETE FROM deliverables WHERE contract_number = ?"
_INSERT_DELIVERABLE = "INSERT INTO deliverables (contract_number, short_name, description, note) VALUES (?, ?, ?, ?)"

_SELECT_DOCUMENTS = "SELECT contract_number, description, catalog_position FROM required_documents"
_DELETE_DOCUMENTS = "DELETE FROM required_documents WHERE contract_number = ?"
_INSERT_DOCUMENT = "INSERT INTO required_documents (contract_number, description, catalog_position) VALUES (?, ?, ?)"


def _to_row(job: Job) -> tuple[int, str, str, str, str | None]:
    # The start date as ISO text ("2027-02-05"): its alphabetical order is the chronological one.
    start_date = None if job.start_date is None else job.start_date.isoformat()
    return int(job.contract_number), job.client_name, job.project_name, job.status.value, start_date


def _unavailable(database_path: Path, error: sqlite3.Error | OSError) -> DatabaseUnavailableError:
    """The SQLite or system error as a message the designer understands, without the English detail."""
    if isinstance(error, sqlite3.DatabaseError) and not isinstance(error, sqlite3.OperationalError):
        return DatabaseUnavailableError(
            f"La base de datos {database_path} está dañada o no es de ContractMaker. Recupera una copia de seguridad."
        )
    return DatabaseUnavailableError(
        f"No se puede abrir ni crear la base de datos {database_path}. "
        "Comprueba que el directorio de datos existe y que tu usuario puede escribir en él."
    )


def _is_write_failure(error: sqlite3.DatabaseError) -> bool:
    """No permission to write, a full or failing disk, a locked or damaged database: the job could not be kept.

    A broken constraint, a misuse of the connection or SQL that does not match the schema is a bug and not a write
    failure, so it is not one of them. SQLite reports wrong SQL as an OperationalError too, with the generic code
    SQLITE_ERROR, while the write failures have codes of their own (SQLITE_READONLY, SQLITE_FULL, SQLITE_IOERR...).
    Python turns on the extended codes, so the generic one is told by its primary code, the low byte: its extended
    codes (SQLITE_ERROR_MISSING_COLLSEQ...) are bugs as well.
    """
    if isinstance(error, sqlite3.OperationalError):
        return error.sqlite_errorcode & 0xFF != sqlite3.SQLITE_ERROR
    return type(error) is sqlite3.DatabaseError


def _to_job(
    row: tuple[int, str, str, str, str | None],
    deliverables: Iterable[Deliverable],
    required_documents: Iterable[RequiredDocument],
) -> Job:
    contract_number, client_name, project_name, status, start_date = row
    return Job(
        ContractNumber.from_int(contract_number),
        client_name,
        project_name,
        JobStatus(status),
        None if start_date is None else date.fromisoformat(start_date),
        deliverables=deliverables,
        required_documents=required_documents,
    )


class SqliteJobRepository:
    """One database file in the data directory and one connection for the whole process.

    Each write stores the whole job, with its deliverables and documentation, in one transaction, and it is on disk
    when the call returns, even after a power loss (RNF-7). With the classic journal that needs synchronous=EXTRA:
    FULL does not sync the directory after deleting the journal, so the last commit could be rolled back on reboot.
    """

    def __init__(self, data_dir: Path) -> None:
        """Open the database, or raise DatabaseUnavailableError if it cannot be opened, created or migrated."""
        database_path = data_dir / DATABASE_NAME
        try:
            self._connection = sqlite3.connect(database_path, autocommit=True)
        except (sqlite3.Error, OSError) as error:
            raise _unavailable(database_path, error) from error
        try:
            self._connection.execute("PRAGMA journal_mode=DELETE")
            self._connection.execute("PRAGMA synchronous=EXTRA")
            # Before migrating, and outside any transaction, where it does nothing and does not say so (ADR-0022).
            self._connection.execute("PRAGMA foreign_keys=ON")
            migrate(self._connection, database_path)
        except BaseException as error:
            self._connection.close()
            if isinstance(error, sqlite3.Error | OSError):
                raise _unavailable(database_path, error) from error
            raise

    def close(self) -> None:
        self._connection.close()

    def add(self, job: Job) -> None:
        try:
            with transaction(self._connection):
                self._connection.execute(_INSERT, _to_row(job))
                self._insert_deliverables(job)
                self._insert_required_documents(job)
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorname != "SQLITE_CONSTRAINT_PRIMARYKEY":
                raise
            raise DuplicateJobError(job.contract_number) from error
        except sqlite3.DatabaseError as error:
            if not _is_write_failure(error):
                raise
            raise JobNotSavedError from error

    def save(self, job: Job) -> None:
        try:
            with transaction(self._connection):
                self._connection.execute(_UPSERT, _to_row(job))
                self._connection.execute(_DELETE_DELIVERABLES, (int(job.contract_number),))
                self._insert_deliverables(job)
                self._connection.execute(_DELETE_DOCUMENTS, (int(job.contract_number),))
                self._insert_required_documents(job)
        except sqlite3.DatabaseError as error:
            if not _is_write_failure(error):
                raise
            raise JobNotSavedError from error

    def get(self, contract_number: ContractNumber) -> Job:
        row = self._connection.execute(f"{_SELECT} WHERE contract_number = ?", (int(contract_number),)).fetchone()
        if row is None:
            raise KeyError(contract_number)
        deliverables = self._connection.execute(
            f"{_SELECT_DELIVERABLES} WHERE contract_number = ? ORDER BY id", (int(contract_number),)
        )
        documents = self._connection.execute(
            f"{_SELECT_DOCUMENTS} WHERE contract_number = ? ORDER BY id", (int(contract_number),)
        )
        return _to_job(
            row,
            [Deliverable(*texts) for _, *texts in deliverables],
            [RequiredDocument(*data) for _, *data in documents],
        )

    def list_jobs(self) -> list[Job]:
        # Three queries whatever the number of jobs, and not one more for each job (RNF-6).
        deliverables: defaultdict[int, list[Deliverable]] = defaultdict(list)
        for contract_number, *texts in self._connection.execute(f"{_SELECT_DELIVERABLES} ORDER BY id"):
            deliverables[contract_number].append(Deliverable(*texts))
        documents: defaultdict[int, list[RequiredDocument]] = defaultdict(list)
        for contract_number, *data in self._connection.execute(f"{_SELECT_DOCUMENTS} ORDER BY id"):
            documents[contract_number].append(RequiredDocument(*data))
        rows = self._connection.execute(f"{_SELECT} ORDER BY contract_number DESC")
        return [_to_job(row, deliverables[row[0]], documents[row[0]]) for row in rows]

    def last_contract_number(self) -> ContractNumber | None:
        # The column holds the integer of ContractNumber, whose last 4 digits are the sequence.
        row = self._connection.execute(
            "SELECT contract_number FROM jobs ORDER BY contract_number % 10000 DESC LIMIT 1"
        ).fetchone()
        return None if row is None else ContractNumber.from_int(row[0])

    def _insert_deliverables(self, job: Job) -> None:
        """One by one, in order: each id is higher than the last one, so reading by id gives the order back (RF-9)."""
        self._connection.executemany(
            _INSERT_DELIVERABLE,
            [
                (int(job.contract_number), deliverable.short_name, deliverable.description, deliverable.note)
                for deliverable in job.deliverables
            ],
        )

    def _insert_required_documents(self, job: Job) -> None:
        """One by one, in the order of the job, so that reading by id keeps the order between equal positions."""
        self._connection.executemany(
            _INSERT_DOCUMENT,
            [
                (int(job.contract_number), document.description, document.catalog_position)
                for document in job.required_documents
            ],
        )
