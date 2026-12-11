"""Versioned schema: numbered migrations, copy before migrating and newer databases (ADR-0016)."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from contractmaker.domain.job import Job
from contractmaker.persistence.migrations import MIGRATIONS, SchemaTooNewError, migrate
from contractmaker.persistence.sqlite_repository import DATABASE_NAME, SqliteJobRepository


def _add_column(connection: sqlite3.Connection) -> None:
    connection.execute("ALTER TABLE jobs ADD COLUMN extra TEXT")


def _index_extra(connection: sqlite3.Connection) -> None:
    """Only works after _add_column, so it shows that the migrations run in order."""
    connection.execute("CREATE INDEX jobs_extra ON jobs (extra)")


def _fail_halfway(connection: sqlite3.Connection) -> None:
    _add_column(connection)
    raise RuntimeError("broken migration")


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    """A database at version 1 with one job."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(20260025, client_name="Interiorismos García"))
    repository.close()
    return tmp_path / DATABASE_NAME


@pytest.fixture
def connection(database_path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(database_path, autocommit=True)) as open_connection:
        yield open_connection


def _version(database: sqlite3.Connection) -> int:
    return database.execute("PRAGMA user_version").fetchone()[0]


def _columns(database: sqlite3.Connection) -> list[str]:
    return [row[1] for row in database.execute("PRAGMA table_info(jobs)")]


def _indexes(database: sqlite3.Connection) -> list[str]:
    return [row[1] for row in database.execute("PRAGMA index_list(jobs)")]


def test_new_database_gets_version_1_without_a_copy(database_path: Path) -> None:
    """ADR-0016: an empty data directory gets the schema of version 1 and there is nothing to copy."""
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 1
    assert [path.name for path in database_path.parent.iterdir()] == [DATABASE_NAME]


def test_database_up_to_date_is_not_copied(connection: sqlite3.Connection, database_path: Path) -> None:
    """ADR-0016: with no pending migrations there is no copy."""
    migrate(connection, database_path)
    assert [path.name for path in database_path.parent.iterdir()] == [DATABASE_NAME]


def test_pending_migration_runs_after_copying_the_database(connection: sqlite3.Connection, database_path: Path) -> None:
    """ADR-0016: the copy keeps version 1 and the database goes to version 2 with its jobs."""
    migrate(connection, database_path, (*MIGRATIONS, _add_column))

    assert _version(connection) == 2
    assert "extra" in _columns(connection)
    assert connection.execute("SELECT contract_number FROM jobs").fetchall() == [(20260025,)]

    [copy_path] = database_path.parent.glob("contractmaker-v1-*.sqlite3")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 1
        assert "extra" not in _columns(copy)
        assert copy.execute("SELECT client_name FROM jobs").fetchall() == [("Interiorismos García",)]


def test_new_database_applies_every_migration_in_order(tmp_path: Path) -> None:
    """ADR-0016: from an empty database every migration runs, in order, and there is nothing to copy."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, (*MIGRATIONS, _add_column, _index_extra))

        assert _version(database) == 3
        assert "extra" in _columns(database)
        assert "jobs_extra" in _indexes(database)
    assert [path.name for path in tmp_path.iterdir()] == [DATABASE_NAME]


def test_several_pending_migrations_run_after_a_single_copy(
    connection: sqlite3.Connection, database_path: Path
) -> None:
    """ADR-0016: with two pending migrations both run, in order, after one copy at version 1, and the jobs stay."""
    migrate(connection, database_path, (*MIGRATIONS, _add_column, _index_extra))

    assert _version(connection) == 3
    assert "jobs_extra" in _indexes(connection)
    assert connection.execute("SELECT contract_number FROM jobs").fetchall() == [(20260025,)]

    [copy_path] = database_path.parent.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v1-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 1
        assert copy.execute("SELECT contract_number FROM jobs").fetchall() == [(20260025,)]


def test_failed_migration_leaves_the_database_as_it_was(connection: sqlite3.Connection, database_path: Path) -> None:
    """ADR-0016: each migration and its version go in one transaction."""
    with pytest.raises(RuntimeError, match="broken migration"):
        migrate(connection, database_path, (*MIGRATIONS, _fail_halfway))
    assert _version(connection) == 1
    assert "extra" not in _columns(connection)
    assert not connection.in_transaction


def test_database_from_a_later_version_is_rejected(database_path: Path) -> None:
    """ADR-0016, RNF-10: the tool does not open it and explains why in Spanish."""
    with closing(sqlite3.connect(database_path)) as database:
        database.execute("PRAGMA user_version = 99")

    with pytest.raises(SchemaTooNewError, match="versión posterior"):
        SqliteJobRepository(database_path.parent)

    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 99
