"""Job repository in SQLite, the only module that reads and writes the database (ADR-0016)."""

import sqlite3
from pathlib import Path

from contractmaker.domain.job import Job, JobStatus
from contractmaker.domain.repository import DuplicateJobError
from contractmaker.persistence.migrations import migrate

DATABASE_NAME = "contractmaker.sqlite3"

_SELECT = "SELECT contract_number, client_name, project_name, status FROM jobs"
_INSERT = "INSERT INTO jobs (contract_number, client_name, project_name, status) VALUES (?, ?, ?, ?)"
_UPSERT = f"""{_INSERT}
    ON CONFLICT (contract_number) DO UPDATE SET
        client_name = excluded.client_name,
        project_name = excluded.project_name,
        status = excluded.status
"""


def _to_row(job: Job) -> tuple[int, str, str, str]:
    return job.contract_number, job.client_name, job.project_name, job.status.value


def _to_job(row: tuple[int, str, str, str]) -> Job:
    contract_number, client_name, project_name, status = row
    return Job(contract_number, client_name, project_name, JobStatus(status))


class SqliteJobRepository:
    """One database file in the data directory and one connection for the whole process.

    Each write is a single statement in autocommit mode, so it is a transaction of its own and it is on disk
    when the call returns, even after a power loss (RNF-7). With the classic journal that needs synchronous=EXTRA:
    FULL does not sync the directory after deleting the journal, so the last commit could be rolled back on reboot.
    """

    def __init__(self, data_dir: Path) -> None:
        database_path = data_dir / DATABASE_NAME
        self._connection = sqlite3.connect(database_path, autocommit=True)
        try:
            self._connection.execute("PRAGMA journal_mode=DELETE")
            self._connection.execute("PRAGMA synchronous=EXTRA")
            migrate(self._connection, database_path)
        except BaseException:
            self._connection.close()
            raise

    def close(self) -> None:
        self._connection.close()

    def add(self, job: Job) -> None:
        try:
            self._connection.execute(_INSERT, _to_row(job))
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorname != "SQLITE_CONSTRAINT_PRIMARYKEY":
                raise
            raise DuplicateJobError(job.contract_number) from error

    def save(self, job: Job) -> None:
        self._connection.execute(_UPSERT, _to_row(job))

    def get(self, contract_number: int) -> Job:
        row = self._connection.execute(f"{_SELECT} WHERE contract_number = ?", (contract_number,)).fetchone()
        if row is None:
            raise KeyError(contract_number)
        return _to_job(row)

    def list_jobs(self) -> list[Job]:
        rows = self._connection.execute(f"{_SELECT} ORDER BY contract_number DESC")
        return [_to_job(row) for row in rows]

    def last_contract_number(self) -> int | None:
        row = self._connection.execute(
            "SELECT contract_number FROM jobs ORDER BY contract_number % 10000 DESC LIMIT 1"
        ).fetchone()
        return None if row is None else row[0]
