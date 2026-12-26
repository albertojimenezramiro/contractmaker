"""Versioned schema: numbered migrations, copy before migrating and newer databases (ADR-0016)."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import JobStatus
from contractmaker.persistence.migrations import MIGRATIONS, SchemaTooNewError, migrate
from contractmaker.persistence.sqlite_repository import DATABASE_NAME, SqliteJobRepository

# The mechanism is tested on a schema fixed at version 1, so that a new migration of the tool does not change it.
VERSION_1 = MIGRATIONS[:1]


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
    """A database at version 1, before the start date, with the job 20260025."""
    path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(path, autocommit=True)) as database:
        migrate(database, path, VERSION_1)
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status) VALUES (?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft"),
        )
    return path


@pytest.fixture
def connection(database_path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(database_path, autocommit=True)) as open_connection:
        yield open_connection


def _version(database: sqlite3.Connection) -> int:
    return database.execute("PRAGMA user_version").fetchone()[0]


def _columns(database: sqlite3.Connection, table: str = "jobs") -> list[str]:
    """Empty if the table does not exist."""
    return [row[1] for row in database.execute(f"PRAGMA table_info({table})")]


def _indexes(database: sqlite3.Connection) -> list[str]:
    return [row[1] for row in database.execute("PRAGMA index_list(jobs)")]


def test_new_database_gets_the_last_version_without_a_copy(tmp_path: Path) -> None:
    """ADR-0016, RF-4, RF-5: an empty data directory gets the schema of version 9, with the start date, the deliverables,
    the required documents, the work orders with their hours, the last PDF, the agreed turnaround and the agreed revision
    days, and nothing to copy."""
    SqliteJobRepository(tmp_path).close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database:
        assert _version(database) == 9
        assert "start_date" in _columns(database)
        assert {"last_pdf_date", "last_pdf_file_name"} <= set(_columns(database))
        assert {"agreed_turnaround_days", "agreed_revision_days"} <= set(_columns(database))
        assert _columns(database, "deliverables") == ["id", "contract_number", "short_name", "description", "note"]
        assert _columns(database, "required_documents") == ["id", "contract_number", "description", "catalog_position"]
        assert _columns(database, "job_work_orders") == ["contract_number", "code", "description", "rate", "position"]
        assert _columns(database, "estimate_lines") == ["deliverable_id", "contract_number", "code", "hours"]
    assert [path.name for path in tmp_path.iterdir()] == [DATABASE_NAME]


def test_database_up_to_date_is_not_copied(connection: sqlite3.Connection, database_path: Path) -> None:
    """ADR-0016: with no pending migrations there is no copy."""
    migrate(connection, database_path, VERSION_1)
    assert [path.name for path in database_path.parent.iterdir()] == [DATABASE_NAME]


@pytest.mark.parametrize("from_version", [0, 1])
def test_the_migrations_pass_with_the_foreign_keys_checked(tmp_path: Path, from_version: int) -> None:
    """ADR-0022, ADR-0016: the connection checks them before it migrates, so no migration can leave a row orphaned."""
    path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(path, autocommit=True)) as database:
        database.execute("PRAGMA foreign_keys = ON")
        if from_version:
            migrate(database, path, MIGRATIONS[:from_version])
            database.execute(
                "INSERT INTO jobs (contract_number, client_name, project_name, status) VALUES (?, ?, ?, ?)",
                (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft"),
            )
        migrate(database, path)

        assert _version(database) == len(MIGRATIONS)
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []


def test_a_database_before_the_start_date_keeps_its_jobs_with_no_date(database_path: Path) -> None:
    """RF-4, ADR-0016: a database at version 1 is copied, goes to the last one and keeps 20260025 with an empty
    date."""
    repository = SqliteJobRepository(database_path.parent)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        None,
    )
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
    [copy_path] = database_path.parent.glob("contractmaker-v1-*.sqlite3")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 1
        assert "start_date" not in _columns(copy)


def test_a_database_before_the_deliverables_keeps_its_jobs_without_any(tmp_path: Path) -> None:
    """RF-4, ADR-0016: a database at version 2 is copied, goes to the last one and keeps the data of 20260025, which has
    no deliverables."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:2])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date) VALUES (?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05"),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status, job.deliverables) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
        (),
    )
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT count(*) FROM deliverables").fetchone() == (0,)
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v2-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 2
        assert _columns(copy, "deliverables") == []
        assert copy.execute("SELECT contract_number, start_date FROM jobs").fetchall() == [(20260025, "2027-02-05")]


def test_a_database_before_the_documentation_keeps_its_jobs_and_deliverables(tmp_path: Path) -> None:
    """RF-4, ADR-0016: a database at version 3 is copied, goes to the last version and keeps the data of 20260025 and its
    deliverable with its note, with no documentation."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:3])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date) VALUES (?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05"),
        )
        database.execute(
            "INSERT INTO deliverables (contract_number, short_name, description, note) VALUES (?, ?, ?, ?)",
            (20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
    )
    [deliverable] = job.deliverables
    assert (deliverable.short_name, deliverable.description, deliverable.note) == (
        "Perspectiva peatonal interior",
        "Perspectiva interior.",
        "Vista de zona de baño",
    )
    assert job.required_documents == ()
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT count(*) FROM required_documents").fetchone() == (0,)
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v3-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 3
        assert _columns(copy, "required_documents") == []
        assert copy.execute("SELECT note FROM deliverables").fetchall() == [("Vista de zona de baño",)]


def test_a_database_before_the_work_orders_keeps_its_jobs_and_has_none(tmp_path: Path) -> None:
    """RF-4, ADR-0016, ADR-0022: a database at version 4 is copied, goes to the last version and keeps the data of 20260025,
    its deliverable with its note and its document, with no work orders, and the foreign keys hold."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:4])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date) VALUES (?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05"),
        )
        database.execute(
            "INSERT INTO deliverables (contract_number, short_name, description, note) VALUES (?, ?, ?, ?)",
            (20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )
        database.execute(
            "INSERT INTO required_documents (contract_number, description, catalog_position) VALUES (?, ?, ?)",
            (20260025, "Plano de planta", 1),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
    )
    [deliverable] = job.deliverables
    assert (deliverable.short_name, deliverable.note, deliverable.estimate_lines) == (
        "Perspectiva peatonal interior",
        "Vista de zona de baño",
        (),
    )
    assert [document.description for document in job.required_documents] == ["Plano de planta"]
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT count(*) FROM job_work_orders").fetchone() == (0,)
        assert database.execute("SELECT count(*) FROM estimate_lines").fetchone() == (0,)
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v4-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 4
        assert _columns(copy, "job_work_orders") == []
        assert copy.execute("SELECT note FROM deliverables").fetchall() == [("Vista de zona de baño",)]


def test_a_database_before_the_last_pdf_keeps_its_jobs_with_no_pdf(tmp_path: Path) -> None:
    """RF-4, RF-5, ADR-0016, ADR-0019: a database at version 5 is copied, goes to the last version and keeps the data of
    20260025, its deliverable with its hours and its document, "en preparación" and with no last PDF."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:5])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date) VALUES (?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05"),
        )
        database.execute(
            "INSERT INTO deliverables (id, contract_number, short_name, description, note) VALUES (?, ?, ?, ?, ?)",
            (1, 20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )
        database.execute(
            "INSERT INTO job_work_orders (contract_number, code, description, rate, position) VALUES (?, ?, ?, ?, ?)",
            (20260025, "140-110", "Render – Renderizado", "7.00", 11),
        )
        database.execute(
            "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (?, ?, ?, ?)",
            (1, 20260025, "140-110", "8"),
        )
        database.execute(
            "INSERT INTO required_documents (contract_number, description, catalog_position) VALUES (?, ?, ?)",
            (20260025, "Plano de planta", 1),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status, job.last_pdf) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
        None,
    )
    [deliverable] = job.deliverables
    assert deliverable.note == "Vista de zona de baño"
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [("140-110", Decimal(8))]
    assert [document.description for document in job.required_documents] == ["Plano de planta"]
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT last_pdf_date, last_pdf_file_name FROM jobs").fetchall() == [(None, None)]
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v5-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 5
        assert "last_pdf_date" not in _columns(copy)
        assert copy.execute("SELECT hours FROM estimate_lines").fetchall() == [("8",)]


def test_a_database_before_the_rush_mark_keeps_its_jobs_and_none_is_rush(tmp_path: Path) -> None:
    """RF-4, RF-13, ADR-0016: a database at version 6 is copied, goes to the last version and keeps the data, the status
    and the last PDF of 20260025, with its hours, and of 20260026, with its PDF generated, and neither is rush."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:6])
        database.executemany(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date, last_pdf_date, "
            "last_pdf_file_name) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05", None, None),
                (20260026, "Interiorismos García", "Cocina", "pdf_generated", None, "2027-02-01", "20260026.pdf"),
            ],
        )
        database.execute(
            "INSERT INTO deliverables (id, contract_number, short_name, description, note) VALUES (?, ?, ?, ?, ?)",
            (1, 20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )
        database.execute(
            "INSERT INTO job_work_orders (contract_number, code, description, rate, position) VALUES (?, ?, ?, ?, ?)",
            (20260025, "140-110", "Render – Renderizado", "7.00", 11),
        )
        database.execute(
            "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (?, ?, ?, ?)",
            (1, 20260025, "140-110", "8"),
        )

    repository = SqliteJobRepository(tmp_path)
    draft = repository.get(ContractNumber(2026, 25))
    generated = repository.get(ContractNumber(2026, 26))
    repository.close()

    assert (draft.client_name, draft.project_name, draft.start_date, draft.status, draft.last_pdf, draft.is_rush) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
        None,
        False,
    )
    [deliverable] = draft.deliverables
    assert deliverable.note == "Vista de zona de baño"
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [("140-110", Decimal(8))]
    assert (generated.project_name, generated.status, generated.last_pdf, generated.is_rush) == (
        "Cocina",
        JobStatus.PDF_GENERATED,
        GeneratedPdf(date(2027, 2, 1), "20260026.pdf"),
        False,
    )
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT is_rush FROM jobs").fetchall() == [(0,), (0,)]
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v6-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 6
        assert "is_rush" not in _columns(copy)
        assert copy.execute("SELECT count(*) FROM jobs").fetchone() == (2,)


def test_a_database_before_the_agreed_turnaround_keeps_its_rush_job_without_any(tmp_path: Path) -> None:
    """RF-4, RF-38, ADR-0016: a database at version 7 is copied, goes to the last version and keeps the data of
    20260025, with its hours, which is still rush and has no agreed turnaround."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:7])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date, is_rush) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05", 1),
        )
        database.execute(
            "INSERT INTO deliverables (id, contract_number, short_name, description, note) VALUES (?, ?, ?, ?, ?)",
            (1, 20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )
        database.execute(
            "INSERT INTO job_work_orders (contract_number, code, description, rate, position) VALUES (?, ?, ?, ?, ?)",
            (20260025, "140-110", "Render – Renderizado", "7.00", 11),
        )
        database.execute(
            "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (?, ?, ?, ?)",
            (1, 20260025, "140-110", "8"),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status, job.is_rush, job.agreed_turnaround_days) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
        True,
        None,
    )
    [deliverable] = job.deliverables
    assert deliverable.note == "Vista de zona de baño"
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [("140-110", Decimal(8))]
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT agreed_turnaround_days FROM jobs").fetchall() == [(None,)]
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v7-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 7
        assert "agreed_turnaround_days" not in _columns(copy)
        assert copy.execute("SELECT count(*) FROM jobs").fetchone() == (1,)


def test_a_database_before_the_agreed_revision_days_keeps_its_agreed_turnaround(tmp_path: Path) -> None:
    """RF-4, RF-20, ADR-0016: a database at version 8 is copied, goes to the last version and keeps the data of 20260025,
    with its hours and its agreed turnaround, and has no agreed revision days."""
    database_path = tmp_path / DATABASE_NAME
    with closing(sqlite3.connect(database_path, autocommit=True)) as database:
        migrate(database, database_path, MIGRATIONS[:8])
        database.execute(
            "INSERT INTO jobs (contract_number, client_name, project_name, status, start_date, is_rush, "
            "agreed_turnaround_days) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (20260025, "Interiorismos García", "Reforma para baño estrecho", "draft", "2027-02-05", 1, 3),
        )
        database.execute(
            "INSERT INTO deliverables (id, contract_number, short_name, description, note) VALUES (?, ?, ?, ?, ?)",
            (1, 20260025, "Perspectiva peatonal interior", "Perspectiva interior.", "Vista de zona de baño"),
        )
        database.execute(
            "INSERT INTO job_work_orders (contract_number, code, description, rate, position) VALUES (?, ?, ?, ?, ?)",
            (20260025, "140-110", "Render – Renderizado", "7.00", 11),
        )
        database.execute(
            "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (?, ?, ?, ?)",
            (1, 20260025, "140-110", "8"),
        )

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 25))
    repository.close()

    assert (job.client_name, job.project_name, job.start_date, job.status, job.is_rush) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
        True,
    )
    assert (job.agreed_turnaround_days, job.agreed_revision_days) == (3, None)
    [deliverable] = job.deliverables
    assert deliverable.note == "Vista de zona de baño"
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [("140-110", Decimal(8))]
    with closing(sqlite3.connect(database_path)) as database:
        assert _version(database) == 9
        assert database.execute("SELECT agreed_turnaround_days, agreed_revision_days FROM jobs").fetchall() == [
            (3, None)
        ]
        assert database.execute("PRAGMA foreign_key_check").fetchall() == []
    [copy_path] = tmp_path.glob("contractmaker-*.sqlite3")
    assert copy_path.name.startswith("contractmaker-v8-")
    with closing(sqlite3.connect(copy_path)) as copy:
        assert _version(copy) == 8
        assert "agreed_revision_days" not in _columns(copy)
        assert copy.execute("SELECT agreed_turnaround_days FROM jobs").fetchall() == [(3,)]


@pytest.mark.parametrize("days", [0, -1], ids=["none", "negative"])
def test_the_database_keeps_no_agreed_revision_days_under_a_day(tmp_path: Path, days: int) -> None:
    """RF-20, ADR-0016: the schema itself rejects agreed revision days under 1."""
    SqliteJobRepository(tmp_path).close()
    insert = (
        "INSERT INTO jobs (contract_number, client_name, project_name, status, agreed_revision_days) "
        "VALUES (?, ?, ?, ?, ?)"
    )
    with (
        closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database,
        pytest.raises(sqlite3.IntegrityError, match="CHECK"),
    ):
        database.execute(insert, (20260025, "", "", "draft", days))


def test_the_database_keeps_no_agreed_turnaround_under_a_day(tmp_path: Path) -> None:
    """RF-38, ADR-0016: the schema itself rejects an agreed turnaround of 0 days."""
    SqliteJobRepository(tmp_path).close()
    insert = (
        "INSERT INTO jobs (contract_number, client_name, project_name, status, agreed_turnaround_days) "
        "VALUES (?, ?, ?, ?, ?)"
    )
    with (
        closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database,
        pytest.raises(sqlite3.IntegrityError, match="CHECK"),
    ):
        database.execute(insert, (20260025, "", "", "draft", 0))


@pytest.mark.parametrize("is_rush", [2, None], ids=["neither yes nor no", "empty"])
def test_the_database_keeps_the_rush_mark_as_yes_or_no(tmp_path: Path, is_rush: int | None) -> None:
    """RF-13, ADR-0016: the schema itself rejects anything but 0 and 1."""
    SqliteJobRepository(tmp_path).close()
    insert = "INSERT INTO jobs (contract_number, client_name, project_name, status, is_rush) VALUES (?, ?, ?, ?, ?)"
    with (
        closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database,
        pytest.raises(sqlite3.IntegrityError),
    ):
        database.execute(insert, (20260025, "", "", "draft", is_rush))


@pytest.mark.parametrize(
    ("last_pdf_date", "last_pdf_file_name"),
    [("2027-02-01", None), (None, "20260025.pdf")],
    ids=["a date without a name", "a name without a date"],
)
def test_the_database_keeps_the_date_and_the_name_of_the_last_pdf_together(
    tmp_path: Path, last_pdf_date: str | None, last_pdf_file_name: str | None
) -> None:
    """RF-5, ADR-0016: the schema itself rejects one of the two without the other."""
    SqliteJobRepository(tmp_path).close()
    insert = (
        "INSERT INTO jobs (contract_number, client_name, project_name, status, last_pdf_date, last_pdf_file_name) "
        "VALUES (?, ?, ?, ?, ?, ?)"
    )
    with (
        closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database,
        pytest.raises(sqlite3.IntegrityError, match="CHECK"),
    ):
        database.execute(insert, (20260025, "", "", "draft", last_pdf_date, last_pdf_file_name))


def test_the_hours_refer_to_their_deliverable_and_to_the_work_order_of_the_job(tmp_path: Path) -> None:
    """ADR-0022, ADR-0016: the lines refer to their deliverable and to the work order pinned in their job, and the
    second reference has an index, so that checking it does not go through the whole table."""
    SqliteJobRepository(tmp_path).close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database:
        # Table, column, column it refers to, and what happens when the parent is deleted: nothing, it is not allowed.
        references = {
            (row[2], row[3], row[4], row[6]) for row in database.execute("PRAGMA foreign_key_list(estimate_lines)")
        }
        assert references == {
            ("deliverables", "deliverable_id", "id", "NO ACTION"),
            ("job_work_orders", "contract_number", "contract_number", "NO ACTION"),
            ("job_work_orders", "code", "code", "NO ACTION"),
        }
        assert [row[2] for row in database.execute("PRAGMA foreign_key_list(job_work_orders)")] == ["jobs"]
        indexed = [
            [column[2] for column in database.execute(f"PRAGMA index_info({index[1]})")]
            for index in database.execute("PRAGMA index_list(estimate_lines)")
        ]
        assert ["contract_number", "code"] in indexed


def test_the_database_keeps_each_description_once_per_job(tmp_path: Path) -> None:
    """RF-12, ADR-0016: the schema itself rejects asking twice for a document in a job; another job can ask for it."""
    SqliteJobRepository(tmp_path).close()
    insert = "INSERT INTO required_documents (contract_number, description, catalog_position) VALUES (?, ?, ?)"
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database:
        database.execute(insert, (20260025, "Plano de planta", 1))
        database.execute(insert, (20260026, "Plano de planta", 1))
        with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
            database.execute(insert, (20260025, "Plano de planta", 2))


def test_pending_migration_runs_after_copying_the_database(connection: sqlite3.Connection, database_path: Path) -> None:
    """ADR-0016: the copy keeps version 1 and the database goes to version 2 with its jobs."""
    migrate(connection, database_path, (*VERSION_1, _add_column))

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
        migrate(database, database_path, (*VERSION_1, _add_column, _index_extra))

        assert _version(database) == 3
        assert "extra" in _columns(database)
        assert "jobs_extra" in _indexes(database)
    assert [path.name for path in tmp_path.iterdir()] == [DATABASE_NAME]


def test_several_pending_migrations_run_after_a_single_copy(
    connection: sqlite3.Connection, database_path: Path
) -> None:
    """ADR-0016: with two pending migrations both run, in order, after one copy at version 1, and the jobs stay."""
    migrate(connection, database_path, (*VERSION_1, _add_column, _index_extra))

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
        migrate(connection, database_path, (*VERSION_1, _fail_halfway))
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
