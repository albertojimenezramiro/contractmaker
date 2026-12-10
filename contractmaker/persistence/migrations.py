"""Versioned schema of the database: PRAGMA user_version and numbered migrations (ADR-0014)."""

import sqlite3
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager

Migration = Callable[[sqlite3.Connection], None]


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


# The migration at position n takes the schema from version n to version n + 1. Never edit one that has been released.
MIGRATIONS: tuple[Migration, ...] = (_create_jobs,)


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


def migrate(connection: sqlite3.Connection, migrations: Sequence[Migration] = MIGRATIONS) -> None:
    """Apply the pending migrations in order, each one with its new version in a single transaction."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    for target, migration in enumerate(migrations[version:], start=version + 1):
        with transaction(connection):
            migration(connection)
            connection.execute(f"PRAGMA user_version = {target:d}")
