"""Versioned schema of the database: PRAGMA user_version and numbered migrations (ADR-0016)."""

import sqlite3
from collections.abc import Callable, Iterator, Sequence
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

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


# The migration at position n takes the schema from version n to version n + 1. Never edit one that has been released.
MIGRATIONS: tuple[Migration, ...] = (_create_jobs, _add_start_date)


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """All or nothing, schema changes included, on a connection opened with autocommit=True."""
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    connection.execute("COMMIT")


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
