"""A transaction recovers from any failure: the original error comes out and the next one works (ADR-0016)."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from contractmaker.persistence.transaction import transaction


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    path = tmp_path / "test.sqlite3"
    with closing(sqlite3.connect(path, autocommit=True)) as database:
        database.execute("CREATE TABLE items (name TEXT NOT NULL)")
        database.execute("INSERT INTO items VALUES ('saved before')")
    return path


@pytest.fixture
def connection(database_path: Path) -> Iterator[sqlite3.Connection]:
    """It does not wait for a busy database, so that the tests do not either."""
    with closing(sqlite3.connect(database_path, autocommit=True, timeout=0)) as open_connection:
        yield open_connection


def _insert(connection: sqlite3.Connection, name: str) -> None:
    connection.execute("INSERT INTO items VALUES (?)", (name,))


def _names(database_path: Path) -> list[str]:
    """What is on disk, read with a connection of its own."""
    with closing(sqlite3.connect(database_path)) as database:
        return [name for (name,) in database.execute("SELECT name FROM items ORDER BY rowid")]


def _fill_the_disk(connection: sqlite3.Connection) -> None:
    with transaction(connection):
        _insert(connection, "undone")
        try:
            _insert(connection, "does not fit" * 10_000)
        finally:
            assert not connection.in_transaction, "SQLite did not undo the transaction, so this tests nothing"


def test_a_failed_commit_is_rolled_back(connection: sqlite3.Connection, database_path: Path) -> None:
    """RNF-7, ADR-0016: a COMMIT that fails because another program is reading leaves nothing half done."""
    with closing(sqlite3.connect(database_path, autocommit=True)) as reader:
        reader.execute("BEGIN")
        reader.execute("SELECT name FROM items").fetchall()
        with pytest.raises(sqlite3.OperationalError) as caught, transaction(connection):
            _insert(connection, "not committed")
    assert caught.value.sqlite_errorname == "SQLITE_BUSY"
    assert _names(database_path) == ["saved before"]

    with transaction(connection):
        _insert(connection, "saved after")
    assert _names(database_path) == ["saved before", "saved after"]


def test_a_transaction_already_undone_by_sqlite_gives_the_original_error(
    connection: sqlite3.Connection, database_path: Path
) -> None:
    """RNF-7, ADR-0016: with a full disk SQLite undoes the transaction itself; the error that comes out is that of the
    full disk, and not that there is no transaction to roll back."""
    [pages] = connection.execute("PRAGMA page_count").fetchone()
    [limit] = connection.execute("PRAGMA max_page_count").fetchone()
    connection.execute(f"PRAGMA max_page_count = {pages:d}")
    with pytest.raises(sqlite3.OperationalError) as caught:
        _fill_the_disk(connection)
    assert caught.value.sqlite_errorname == "SQLITE_FULL"
    assert _names(database_path) == ["saved before"]

    connection.execute(f"PRAGMA max_page_count = {limit:d}")
    with transaction(connection):
        _insert(connection, "saved after")
    assert _names(database_path) == ["saved before", "saved after"]
