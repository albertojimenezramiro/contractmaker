"""Versioned schema of the database: PRAGMA user_version and numbered migrations (ADR-0016)."""

import sqlite3
from collections.abc import Callable, Sequence
from contextlib import closing
from datetime import datetime
from pathlib import Path

from contractmaker.persistence.transaction import transaction

Migration = Callable[[sqlite3.Connection], None]


class DatabaseUnavailableError(Exception):
    """The tool cannot use the database. The message is in Spanish and says what to do: the designer reads it."""


class SchemaTooNewError(DatabaseUnavailableError):
    """The database was written by a later version of the tool."""


def _create_jobs(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE jobs (
            contract_number INTEGER PRIMARY KEY,
            client_name TEXT NOT NULL,
            project_name TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('draft', 'pdf_generated'))
        )
        """
    )


def _add_start_date(connection: sqlite3.Connection) -> None:
    """The start date of a job, as ISO text ("2027-02-05"); NULL while it is empty, as in every job before it."""
    connection.execute("ALTER TABLE jobs ADD COLUMN start_date TEXT")


def _create_deliverables(connection: sqlite3.Connection) -> None:
    """The deliverables of a job, in the order of their ids. Without a note it is empty, like the client of a job."""
    connection.execute(
        """
        CREATE TABLE deliverables (
            id INTEGER PRIMARY KEY,
            contract_number INTEGER NOT NULL REFERENCES jobs (contract_number),
            short_name TEXT NOT NULL,
            description TEXT NOT NULL,
            note TEXT NOT NULL
        )
        """
    )
    connection.execute("CREATE INDEX deliverables_contract_number ON deliverables (contract_number)")


def _create_required_documents(connection: sqlite3.Connection) -> None:
    """The documentation a job asks for, in the order of catalog_position and, with the same one, of their ids.

    Each description goes once in a job. The index of that constraint also serves to look them up by job.
    """
    connection.execute(
        """
        CREATE TABLE required_documents (
            id INTEGER PRIMARY KEY,
            contract_number INTEGER NOT NULL REFERENCES jobs (contract_number),
            description TEXT NOT NULL,
            catalog_position INTEGER NOT NULL,
            UNIQUE (contract_number, description)
        )
        """
    )


def _create_work_orders_and_estimate_lines(connection: sqlite3.Connection) -> None:
    """The work orders pinned in a job and the hours of each one in each deliverable (RF-39, RF-14).

    A pinned work order keeps what the catalog had when it came in: its description, its rate as text (ADR-0012) and
    its position, the place among all the work orders of the catalog. Every work order of a deliverable has its line,
    with its hours as text, also when they are 0. The deliverables that already existed have none (ADR-0022).
    """
    connection.execute(
        """
        CREATE TABLE job_work_orders (
            contract_number INTEGER NOT NULL REFERENCES jobs (contract_number),
            code TEXT NOT NULL,
            description TEXT NOT NULL,
            rate TEXT NOT NULL,
            position INTEGER NOT NULL,
            PRIMARY KEY (contract_number, code)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE estimate_lines (
            deliverable_id INTEGER NOT NULL REFERENCES deliverables (id),
            contract_number INTEGER NOT NULL,
            code TEXT NOT NULL,
            hours TEXT NOT NULL,
            PRIMARY KEY (deliverable_id, code),
            FOREIGN KEY (contract_number, code) REFERENCES job_work_orders (contract_number, code)
        )
        """
    )
    # The reference to the work order is not covered by the primary key, and checking it would go through the table.
    connection.execute("CREATE INDEX estimate_lines_work_order ON estimate_lines (contract_number, code)")


def _add_last_pdf(connection: sqlite3.Connection) -> None:
    """The day of the last PDF of a job, as ISO text (ADR-0019), and the name of its file; both NULL without a PDF, as
    in every job before it. One never goes without the other."""
    connection.execute("ALTER TABLE jobs ADD COLUMN last_pdf_date TEXT")
    # The check is on the second column, the only place where ALTER TABLE can add one that looks at both.
    connection.execute(
        "ALTER TABLE jobs ADD COLUMN last_pdf_file_name TEXT "
        "CHECK ((last_pdf_date IS NULL) = (last_pdf_file_name IS NULL))"
    )


def _add_rush_mark(connection: sqlite3.Connection) -> None:
    """Whether a job is rush, as 0 or 1 (RF-13); 0 in every job before it."""
    connection.execute("ALTER TABLE jobs ADD COLUMN is_rush INTEGER NOT NULL DEFAULT 0 CHECK (is_rush IN (0, 1))")


def _add_agreed_turnaround(connection: sqlite3.Connection) -> None:
    """The turnaround agreed for a rush job, in working days (RF-38); NULL while there is none, as in every job before
    it."""
    connection.execute("ALTER TABLE jobs ADD COLUMN agreed_turnaround_days INTEGER CHECK (agreed_turnaround_days >= 1)")


def _add_agreed_revision_days(connection: sqlite3.Connection) -> None:
    """The revision deadline agreed for a job that is not rush, in working days (RF-20); NULL while there is none, as in
    every job before it."""
    connection.execute("ALTER TABLE jobs ADD COLUMN agreed_revision_days INTEGER CHECK (agreed_revision_days >= 1)")


# The migration at position n takes the schema from version n to version n + 1. Never edit one that has been released.
MIGRATIONS: tuple[Migration, ...] = (
    _create_jobs,
    _add_start_date,
    _create_deliverables,
    _create_required_documents,
    _create_work_orders_and_estimate_lines,
    _add_last_pdf,
    _add_rush_mark,
    _add_agreed_turnaround,
    _add_agreed_revision_days,
)


def _back_up(connection: sqlite3.Connection, database_path: Path, version: int) -> None:
    """Copy the database next to itself, with its version and the moment in the name."""
    moment = datetime.now().strftime("%Y%m%d-%H%M%S")
    copy_path = database_path.with_name(f"{database_path.stem}-v{version}-{moment}{database_path.suffix}")
    with closing(sqlite3.connect(copy_path)) as copy:
        connection.backup(copy)


def migrate(connection: sqlite3.Connection, database_path: Path, migrations: Sequence[Migration] = MIGRATIONS) -> None:
    """Apply the pending migrations in order, each one with its new version in a single transaction.

    A database that already has a schema is copied before the first one.
    """
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > len(migrations):
        raise SchemaTooNewError(
            f"La base de datos {database_path} es de una versión posterior de ContractMaker (esquema {version}; "
            f"esta versión conoce hasta el {len(migrations)}). Usa la versión de la herramienta que la creó."
        )
    if 0 < version < len(migrations):
        _back_up(connection, database_path, version)
    for target, migration in enumerate(migrations[version:], start=version + 1):
        with transaction(connection):
            migration(connection)
            connection.execute(f"PRAGMA user_version = {target:d}")
