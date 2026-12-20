"""A transaction of SQLite, for the repository and the migrations (ADR-0016)."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """All or nothing, schema changes included, on a connection opened with autocommit=True.

    Whatever fails, its error comes out, nothing is left half done and the next transaction can begin. A COMMIT that
    fails leaves the transaction open, so it is rolled back too. With a full or failing disk SQLite may have rolled it
    back already, and then a ROLLBACK would fail and hide the original error.
    """
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
        connection.execute("COMMIT")
    except BaseException:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
