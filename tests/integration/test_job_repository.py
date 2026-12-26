"""Common behaviour of every JobRepository implementation (ADR-0016, ADR-0010)."""

import sqlite3
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, closing, contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import (
    Deliverable,
    Job,
    JobLockedError,
    JobNotSavedError,
    JobStatus,
    RequiredDocument,
)
from contractmaker.domain.repository import DuplicateJobError, JobRepository
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.migrations import DatabaseUnavailableError
from contractmaker.persistence.sqlite_repository import DATABASE_NAME, SqliteJobRepository
from tests.reference_jobs import SOME_PDF

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"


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
    job.mark_pdf_generated(SOME_PDF)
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


def _last_pdfs(repository: JobRepository) -> tuple[GeneratedPdf | None, GeneratedPdf | None]:
    """The last PDF of 20260025, obtained and listed."""
    [listed] = repository.list_jobs()
    return repository.get(ContractNumber(2026, 25)).last_pdf, listed.last_pdf


def test_the_last_pdf_is_kept_when_added(repository: JobRepository) -> None:
    """RF-4, RF-5: a job added with a generated PDF has its date and file name when obtained and listed."""
    job = Job(ContractNumber(2026, 25))
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)
    assert _last_pdfs(repository) == (SOME_PDF, SOME_PDF)


def test_the_last_pdf_is_kept_when_saved(repository: JobRepository) -> None:
    """RF-5, RNF-7: saving stores the PDF with the status, also that of a job put back "en preparación"; undoing the
    generation and saving leaves none."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)
    assert _last_pdfs(repository) == (None, None)

    job.mark_pdf_generated(SOME_PDF)
    repository.save(job)
    assert _last_pdfs(repository) == (SOME_PDF, SOME_PDF)

    job.reopen()
    repository.save(job)
    assert _last_pdfs(repository) == (SOME_PDF, SOME_PDF)

    job.undo_pdf_generated(None)
    repository.save(job)
    assert _last_pdfs(repository) == (None, None)


def test_the_last_pdf_is_there_with_a_new_repository(tmp_path: Path) -> None:
    """RF-4, RF-5, RNF-7, ADR-0019: another repository on the same database reads the PDF; the date is stored as ISO
    text."""
    first = SqliteJobRepository(tmp_path)
    job = Job(ContractNumber(2026, 25))
    first.add(job)
    job.mark_pdf_generated(SOME_PDF)
    first.save(job)
    first.close()

    second = SqliteJobRepository(tmp_path)
    assert _last_pdfs(second) == (SOME_PDF, SOME_PDF)
    second.close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as database:
        rows = database.execute("SELECT last_pdf_date, last_pdf_file_name FROM jobs").fetchall()
    assert rows == [("2027-02-01", "20260031 - Interiorismos García.pdf")]


def _rush_marks(repository: JobRepository) -> tuple[bool, bool]:
    """Whether 20260025 is rush, obtained and listed."""
    [listed] = repository.list_jobs()
    return repository.get(ContractNumber(2026, 25)).is_rush, listed.is_rush


@pytest.mark.parametrize("is_rush", [True, False], ids=["rush", "not rush"])
def test_the_rush_mark_is_kept_when_added(repository: JobRepository, is_rush: bool) -> None:
    """RF-13, RF-4: a job added as rush, or not, is it when it is obtained and when it is listed."""
    repository.add(Job(ContractNumber(2026, 25), is_rush=is_rush))
    assert _rush_marks(repository) == (is_rush, is_rush)


def test_marking_and_unmarking_a_stored_job_is_kept(repository: JobRepository) -> None:
    """RF-13, RF-4, RNF-7: marking a stored job as rush and saving keeps it; unmarking it and saving, too."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)

    job.set_rush(True)
    repository.save(job)
    assert _rush_marks(repository) == (True, True)

    job.set_rush(False)
    repository.save(job)
    assert _rush_marks(repository) == (False, False)


def test_the_rush_mark_is_there_with_a_new_repository(tmp_path: Path) -> None:
    """RF-13, RF-4, RNF-7: after each save, another repository on the same database reads the mark."""
    job = Job(ContractNumber(2026, 25))
    with closing(SqliteJobRepository(tmp_path)) as first:
        first.add(job)

    for is_rush in (True, False):
        job.set_rush(is_rush)
        with closing(SqliteJobRepository(tmp_path)) as writer:
            writer.save(job)
        with closing(SqliteJobRepository(tmp_path)) as reader:
            assert _rush_marks(reader) == (is_rush, is_rush)


def test_a_locked_job_is_read_with_its_rush_mark(repository: JobRepository) -> None:
    """RF-40, RF-13: a rush job with the PDF generated is read as rush, obtained and listed, and is still locked."""
    job = Job(ContractNumber(2026, 25), is_rush=True)
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)

    assert _rush_marks(repository) == (True, True)
    with pytest.raises(JobLockedError):
        repository.get(ContractNumber(2026, 25)).set_rush(False)


def _agreed_turnarounds(repository: JobRepository) -> tuple[int | None, int | None]:
    """The agreed turnaround of 20260025, obtained and listed."""
    [listed] = repository.list_jobs()
    return repository.get(ContractNumber(2026, 25)).agreed_turnaround_days, listed.agreed_turnaround_days


@pytest.mark.parametrize("days", [1, 3, 9999, None], ids=["one day", "agreed", "the most", "none"])
def test_the_agreed_turnaround_is_kept_when_added(repository: JobRepository, days: int | None) -> None:
    """RF-38, RF-4: a rush job added with an agreed turnaround, or without it, is read so, obtained and listed."""
    repository.add(Job(ContractNumber(2026, 25), is_rush=True, agreed_turnaround_days=days))
    assert _agreed_turnarounds(repository) == (days, days)


def test_setting_and_removing_the_agreed_turnaround_of_a_stored_job_is_kept(repository: JobRepository) -> None:
    """RF-38, RF-4, RNF-7: agreeing the turnaround of a stored job and saving keeps it; removing it and saving, too."""
    job = Job(ContractNumber(2026, 25), is_rush=True)
    repository.add(job)

    job.set_agreed_turnaround_days(3)
    repository.save(job)
    assert _agreed_turnarounds(repository) == (3, 3)

    job.set_agreed_turnaround_days(None)
    repository.save(job)
    assert _agreed_turnarounds(repository) == (None, None)


def test_the_agreed_turnaround_of_a_job_unmarked_as_rush_is_kept(repository: JobRepository) -> None:
    """RF-38, RF-4: unmarking a rush job with an agreed turnaround and saving keeps the days."""
    job = Job(ContractNumber(2026, 25), is_rush=True, agreed_turnaround_days=3)
    repository.add(job)

    job.set_rush(False)
    repository.save(job)

    assert _agreed_turnarounds(repository) == (3, 3)
    assert repository.get(ContractNumber(2026, 25)).is_rush is False


def test_an_unsaved_agreed_turnaround_is_not_kept(repository: JobRepository) -> None:
    """RF-38, ADR-0016: days agreed in the job and not saved are not in the repository."""
    job = Job(ContractNumber(2026, 25), is_rush=True)
    repository.add(job)

    job.set_agreed_turnaround_days(3)

    assert _agreed_turnarounds(repository) == (None, None)


def test_the_agreed_turnaround_is_there_with_a_new_repository(tmp_path: Path) -> None:
    """RF-38, RF-4, RNF-7: after each save, another repository on the same database reads the days, or none."""
    job = Job(ContractNumber(2026, 25), is_rush=True)
    with closing(SqliteJobRepository(tmp_path)) as first:
        first.add(job)

    for days in (3, None):
        job.set_agreed_turnaround_days(days)
        with closing(SqliteJobRepository(tmp_path)) as writer:
            writer.save(job)
        with closing(SqliteJobRepository(tmp_path)) as reader:
            assert _agreed_turnarounds(reader) == (days, days)


def _agreed_revision_days(repository: JobRepository) -> tuple[int | None, int | None]:
    """The agreed revision days of 20260025, obtained and listed."""
    [listed] = repository.list_jobs()
    return repository.get(ContractNumber(2026, 25)).agreed_revision_days, listed.agreed_revision_days


@pytest.mark.parametrize("days", [1, 7, 9999, None], ids=["one day", "agreed", "the most", "none"])
def test_the_agreed_revision_days_are_kept_when_added(repository: JobRepository, days: int | None) -> None:
    """RF-20, RF-4: a job added with agreed revision days, or without them, is read so, obtained and listed."""
    repository.add(Job(ContractNumber(2026, 25), agreed_revision_days=days))
    assert _agreed_revision_days(repository) == (days, days)


def test_setting_and_removing_the_agreed_revision_days_of_a_stored_job_is_kept(repository: JobRepository) -> None:
    """RF-20, RF-4, RNF-7: agreeing the revision days of a stored job and saving keeps them; removing them and saving,
    too."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)

    job.set_agreed_revision_days(7)
    repository.save(job)
    assert _agreed_revision_days(repository) == (7, 7)

    job.set_agreed_revision_days(None)
    repository.save(job)
    assert _agreed_revision_days(repository) == (None, None)


def test_the_agreed_revision_days_of_a_job_marked_as_rush_are_kept(repository: JobRepository) -> None:
    """RF-20, RF-4: marking as rush a job with agreed revision days and saving keeps the days."""
    job = Job(ContractNumber(2026, 25), agreed_revision_days=7)
    repository.add(job)

    job.set_rush(True)
    repository.save(job)

    assert _agreed_revision_days(repository) == (7, 7)
    assert repository.get(ContractNumber(2026, 25)).is_rush is True


def test_unsaved_agreed_revision_days_are_not_kept(repository: JobRepository) -> None:
    """RF-20, ADR-0016: days agreed in the job and not saved are not in the repository."""
    job = Job(ContractNumber(2026, 25))
    repository.add(job)

    job.set_agreed_revision_days(7)

    assert _agreed_revision_days(repository) == (None, None)


def test_the_agreed_revision_days_are_there_with_a_new_repository(tmp_path: Path) -> None:
    """RF-20, RF-4, RNF-7: after each save, another repository on the same database reads the days, or none."""
    job = Job(ContractNumber(2026, 25))
    with closing(SqliteJobRepository(tmp_path)) as first:
        first.add(job)

    for days in (7, None):
        job.set_agreed_revision_days(days)
        with closing(SqliteJobRepository(tmp_path)) as writer:
            writer.save(job)
        with closing(SqliteJobRepository(tmp_path)) as reader:
            assert _agreed_revision_days(reader) == (days, days)


def test_a_locked_job_is_read_with_its_agreed_turnaround(repository: JobRepository) -> None:
    """RF-40, RF-38: a job with the PDF generated is read with its agreed turnaround, and is still locked."""
    job = Job(ContractNumber(2026, 25), is_rush=True, agreed_turnaround_days=3)
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)

    assert _agreed_turnarounds(repository) == (3, 3)
    with pytest.raises(JobLockedError):
        repository.get(ContractNumber(2026, 25)).set_agreed_turnaround_days(5)


# Their texts are in no catalog: what is read can only come from what was stored (RF-39).
MODELING = WorkOrder("140-108", "Modelado – Edificación", Decimal("22.50"), 9)
RENDERING = WorkOrder("140-110", "Render – Renderizado", Decimal("7.00"), 11)
# In the opposite order to the catalog's: the deliverable puts them in the order of the catalog (RF-41).
INTERIOR = DeliverableType("Perspectiva peatonal interior", "Perspectiva interior, en *.JPG.", (RENDERING, MODELING))
EXTERIOR = DeliverableType("Perspectiva peatonal exterior", "Perspectiva exterior, en *.JPG.", ())


def _job_with_deliverables() -> Job:
    """20260031 with three deliverables, two of the same type with different notes and one without a note."""
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    job.set_deliverable_note(job.add_deliverable(INTERIOR), "Vista de zona de baño")
    job.add_deliverable(EXTERIOR)
    job.set_deliverable_note(job.add_deliverable(INTERIOR), "Vista de zona privada")
    return job


BATHROOM = (INTERIOR.short_name, INTERIOR.description, "Vista de zona de baño")
OUTSIDE = (EXTERIOR.short_name, EXTERIOR.description, "")
PRIVATE = (INTERIOR.short_name, INTERIOR.description, "Vista de zona privada")


def _texts(job: Job) -> list[tuple[str, str, str]]:
    return [(deliverable.short_name, deliverable.description, deliverable.note) for deliverable in job.deliverables]


def _stored(repository: JobRepository, contract_number: ContractNumber) -> list[tuple[str, str, str]]:
    """The deliverables of a stored job, after checking that getting it and listing it give the same."""
    obtained = _texts(repository.get(contract_number))
    [listed] = [_texts(job) for job in repository.list_jobs() if job.contract_number == contract_number]
    assert obtained == listed
    return obtained


@pytest.mark.parametrize("operation", ["add", "save"])
def test_deliverables_are_kept_with_their_order_texts_and_notes(repository: JobRepository, operation: str) -> None:
    """RF-4, RF-9, RF-10, RF-39: three deliverables, two of the same type, are read as they were stored."""
    if operation == "save":
        repository.add(Job(ContractNumber(2026, 31)))
    getattr(repository, operation)(_job_with_deliverables())
    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]


def test_a_removed_deliverable_is_not_kept(repository: JobRepository) -> None:
    """RF-11, RF-4: removing one of two of the same type and saving leaves the others, with their order and notes."""
    repository.add(_job_with_deliverables())
    job = repository.get(ContractNumber(2026, 31))
    job.remove_deliverable(job.deliverables[0])
    repository.save(job)
    assert _stored(repository, ContractNumber(2026, 31)) == [OUTSIDE, PRIVATE]

    job.add_deliverable(EXTERIOR)
    repository.save(job)
    assert _stored(repository, ContractNumber(2026, 31)) == [OUTSIDE, PRIVATE, OUTSIDE]


def test_each_job_keeps_its_own_deliverables(repository: JobRepository) -> None:
    """RF-4, RF-9: saving the deliverables of a job does not touch those of another."""
    other = Job(ContractNumber(2026, 32))
    other.add_deliverable(EXTERIOR)
    repository.add(_job_with_deliverables())
    repository.add(other)
    repository.add(Job(ContractNumber(2026, 33)))
    other.add_deliverable(INTERIOR)
    repository.save(other)

    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]
    assert _stored(repository, ContractNumber(2026, 32)) == [OUTSIDE, (INTERIOR.short_name, INTERIOR.description, "")]
    assert _stored(repository, ContractNumber(2026, 33)) == []


def test_an_unsaved_change_of_a_deliverable_is_not_kept(repository: JobRepository) -> None:
    """RF-10, ADR-0016: the repository does not share its deliverables, neither with who stored them nor with who
    reads them."""
    added = _job_with_deliverables()
    repository.add(added)
    obtained = repository.get(ContractNumber(2026, 31))
    [listed] = repository.list_jobs()
    for job in (added, obtained, listed):
        job.set_deliverable_note(job.deliverables[1], "Sin guardar")
        job.remove_deliverable(job.deliverables[0])
    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]


def test_a_locked_job_is_read_with_its_deliverables(repository: JobRepository) -> None:
    """RF-40, RF-10: a job with the PDF generated is read whole, with its notes, and is still locked."""
    job = _job_with_deliverables()
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)

    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]
    obtained = repository.get(ContractNumber(2026, 31))
    with pytest.raises(JobLockedError):
        obtained.remove_deliverable(obtained.deliverables[0])


Line = tuple[str, str, Decimal, int, Decimal]
ZERO = Decimal(0)
MODELING_LINE = (MODELING.code, MODELING.description, MODELING.rate, MODELING.position)
RENDERING_LINE = (RENDERING.code, RENDERING.description, RENDERING.rate, RENDERING.position)


def _lines(job: Job) -> list[list[Line]]:
    """For each deliverable, its work orders in order, with what the job pinned of each one and its hours."""
    return [
        [
            (
                line.work_order.code,
                line.work_order.description,
                line.work_order.rate,
                line.work_order.position,
                line.hours,
            )
            for line in deliverable.estimate_lines
        ]
        for deliverable in job.deliverables
    ]


def _stored_lines(repository: JobRepository, contract_number: ContractNumber) -> list[list[Line]]:
    """The work orders of a stored job, after checking that getting it and listing it give the same."""
    obtained = _lines(repository.get(contract_number))
    [listed] = [_lines(job) for job in repository.list_jobs() if job.contract_number == contract_number]
    assert obtained == listed
    return obtained


def _job_with_hours() -> Job:
    """20260031 with two deliverables of the same type, the first with hours in two work orders and the second without."""
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    first = job.add_deliverable(INTERIOR)
    job.add_deliverable(INTERIOR)
    job.set_hours(first, MODELING.code, Decimal("22.50"))
    job.set_hours(first, RENDERING.code, Decimal("0.33"))
    return job


WITH_HOURS = [(*MODELING_LINE, Decimal("22.50")), (*RENDERING_LINE, Decimal("0.33"))]
WITHOUT_HOURS = [(*MODELING_LINE, ZERO), (*RENDERING_LINE, ZERO)]


@pytest.mark.parametrize("operation", ["add", "save"])
def test_the_work_orders_of_each_deliverable_are_kept_with_their_hours(
    repository: JobRepository, operation: str
) -> None:
    """RF-4, RF-14, RF-39, RF-41, ADR-0012: each deliverable is read with all its work orders in the order of the
    catalog, with the description, the rate and the place they had when they came in and its exact hours, also those
    without hours."""
    if operation == "save":
        repository.add(Job(ContractNumber(2026, 31)))
    getattr(repository, operation)(_job_with_hours())
    assert _stored_lines(repository, ContractNumber(2026, 31)) == [WITH_HOURS, WITHOUT_HOURS]


def test_the_twelve_work_orders_of_the_catalog_are_kept_with_their_hours(repository: JobRepository) -> None:
    """RF-4, RF-14, RF-39, RF-41: two interior perspectives of the example catalog, the first with 0,7 hours in the
    140-108 and 8 in the 140-110, are read with the 140-100 to the 140-111 each, and the same hours."""
    interior = load_configuration(None, SAMPLE_DIR).catalog.deliverable_types[1]
    job = Job(ContractNumber(2026, 31))
    first = job.add_deliverable(interior)
    job.add_deliverable(interior)
    job.set_hours(first, "140-108", Decimal("0.7"))
    job.set_hours(first, "140-110", Decimal(8))
    repository.add(job)

    stored = _stored_lines(repository, ContractNumber(2026, 31))
    assert [[line[0] for line in deliverable] for deliverable in stored] == [[f"140-{n}" for n in range(100, 112)]] * 2
    assert [{line[0]: line[4] for line in deliverable if line[4]} for deliverable in stored] == [
        {"140-108": Decimal("0.7"), "140-110": Decimal(8)},
        {},
    ]
    assert stored[0][8][1:4] == (
        interior.default_work_orders[8].description,
        interior.default_work_orders[8].rate,
        interior.default_work_orders[8].position,
    )


def test_hours_with_many_digits_come_back_exact(repository: JobRepository) -> None:
    """RNF-3, ADR-0012: 19 significant digits are more than a float keeps, and they are read as they were stored."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(INTERIOR)
    job.set_hours(deliverable, RENDERING.code, Decimal("12345678901234567.89"))
    repository.add(job)

    [deliverable] = repository.get(ContractNumber(2026, 31)).deliverables
    assert {line.work_order.code: line.hours for line in deliverable.estimate_lines}[RENDERING.code] == Decimal(
        "12345678901234567.89"
    )


def test_hours_and_rates_are_stored_as_the_text_of_their_decimal(tmp_path: Path) -> None:
    """ADR-0012: the columns hold the digits as they are, '22.50' and not 22.5, and never go through a float."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_hours())

    hours = repository._connection.execute("SELECT code, hours FROM estimate_lines ORDER BY deliverable_id, code")
    assert hours.fetchall()[:2] == [(MODELING.code, "22.50"), (RENDERING.code, "0.33")]
    rates = repository._connection.execute("SELECT code, rate FROM job_work_orders ORDER BY position")
    assert rates.fetchall() == [(MODELING.code, "22.50"), (RENDERING.code, "7.00")]
    repository.close()


def test_changed_hours_are_kept(repository: JobRepository) -> None:
    """RF-14, RF-4: other hours in a work order, and back to none, are what is read after saving."""
    repository.add(_job_with_hours())
    job = repository.get(ContractNumber(2026, 31))
    job.set_hours(job.deliverables[0], MODELING.code, Decimal(8))
    job.set_hours(job.deliverables[1], RENDERING.code, Decimal("1.5"))
    repository.save(job)
    assert _stored_lines(repository, ContractNumber(2026, 31)) == [
        [(*MODELING_LINE, Decimal(8)), (*RENDERING_LINE, Decimal("0.33"))],
        [(*MODELING_LINE, ZERO), (*RENDERING_LINE, Decimal("1.5"))],
    ]

    job.set_hours(job.deliverables[0], MODELING.code, ZERO)
    repository.save(job)
    assert _stored_lines(repository, ContractNumber(2026, 31))[0] == [
        (*MODELING_LINE, ZERO),
        (*RENDERING_LINE, Decimal("0.33")),
    ]


def test_removing_a_deliverable_does_not_move_the_hours_of_another(repository: JobRepository) -> None:
    """RF-14, RF-11, RF-4: of three of the same type with 1, 2 and 3 hours, remove the first and save, and add another
    without hours and save: the hours stay with their deliverable."""
    job = Job(ContractNumber(2026, 31))
    for hours in (1, 2, 3):
        job.set_hours(job.add_deliverable(INTERIOR), RENDERING.code, Decimal(hours))
    repository.add(job)

    job = repository.get(ContractNumber(2026, 31))
    job.remove_deliverable(job.deliverables[0])
    repository.save(job)
    job.add_deliverable(INTERIOR)
    repository.save(job)

    rendering_hours = [
        [line[4] for line in deliverable if line[0] == RENDERING.code]
        for deliverable in _stored_lines(repository, ContractNumber(2026, 31))
    ]
    assert rendering_hours == [[Decimal(2)], [Decimal(3)], [ZERO]]


def test_each_job_keeps_the_work_orders_it_pinned(repository: JobRepository) -> None:
    """RF-39, RF-4: another job with the same code at another rate, description and place does not change this one."""
    repriced = WorkOrder(RENDERING.code, "Render nuevo", Decimal("9.00"), 3)
    other = Job(ContractNumber(2026, 32))
    other.add_deliverable(DeliverableType(INTERIOR.short_name, INTERIOR.description, (repriced,)))
    repository.add(_job_with_hours())
    repository.add(other)

    assert _stored_lines(repository, ContractNumber(2026, 31)) == [WITH_HOURS, WITHOUT_HOURS]
    assert _stored_lines(repository, ContractNumber(2026, 32)) == [
        [(repriced.code, "Render nuevo", Decimal("9.00"), 3, ZERO)]
    ]


def test_an_unsaved_change_of_the_hours_is_not_kept(repository: JobRepository) -> None:
    """RF-14, ADR-0016: the repository does not share its lines, neither with who stored them nor with who reads them."""
    added = _job_with_hours()
    repository.add(added)
    obtained = repository.get(ContractNumber(2026, 31))
    [listed] = repository.list_jobs()
    for job in (added, obtained, listed):
        job.set_hours(job.deliverables[1], MODELING.code, Decimal(5))
        job.set_hours(job.deliverables[0], RENDERING.code, ZERO)
    assert _stored_lines(repository, ContractNumber(2026, 31)) == [WITH_HOURS, WITHOUT_HOURS]


def test_a_locked_job_is_read_with_its_hours(repository: JobRepository) -> None:
    """RF-40, RF-14: a job with the PDF generated is read whole, with its hours, and is still locked."""
    job = _job_with_hours()
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)

    assert _stored_lines(repository, ContractNumber(2026, 31)) == [WITH_HOURS, WITHOUT_HOURS]
    obtained = repository.get(ContractNumber(2026, 31))
    assert obtained.status is JobStatus.PDF_GENERATED
    with pytest.raises(JobLockedError):
        obtained.set_hours(obtained.deliverables[0], MODELING.code, Decimal(1))


def test_a_work_order_that_no_deliverable_uses_is_not_kept(tmp_path: Path) -> None:
    """RF-39, ADR-0016: the work orders pinned are those of the deliverables of the job, and no more."""
    repository = SqliteJobRepository(tmp_path)
    job = _job_with_hours()
    job.add_deliverable(DeliverableType("Otro", "Otro.", (WorkOrder("140-999", "Otra", Decimal(1), 99),)))
    repository.add(job)
    job = repository.get(ContractNumber(2026, 31))
    job.remove_deliverable(job.deliverables[2])
    repository.save(job)

    codes = repository._connection.execute("SELECT code FROM job_work_orders ORDER BY position").fetchall()
    assert codes == [(MODELING.code,), (RENDERING.code,)]
    repository.close()


@pytest.mark.parametrize(
    "insert",
    [
        # A deliverable that does not exist.
        "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (999, 20260031, '140-110', '1')",
        # A work order that the job has not pinned.
        "INSERT INTO estimate_lines (deliverable_id, contract_number, code, hours) VALUES (1, 20260031, '140-999', '1')",
    ],
    ids=["no deliverable", "no work order"],
)
def test_database_rejects_hours_without_their_deliverable_or_their_work_order(tmp_path: Path, insert: str) -> None:
    """RF-14, RNF-7, ADR-0022: hours that belong to no deliverable or to no work order of the job do not get in."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_hours())

    with pytest.raises(sqlite3.IntegrityError) as error:
        repository._connection.execute(insert)
    assert error.value.sqlite_errorname == "SQLITE_CONSTRAINT_FOREIGNKEY"
    repository.close()


# Their texts are in no catalog either. The elevation goes before the plan alphabetically, but after it in the catalog.
PLAN = RequiredDocumentType("Plano de planta.", 1)
ELEVATION = RequiredDocumentType("Plano de alzado.", 2)
OPENINGS = RequiredDocumentType("Esquemas de puertas y ventanas.", 6)


def _job_with_documents() -> Job:
    """20260031 with three documents, added in an order that is not that of the catalog."""
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    for document_type in (OPENINGS, PLAN, ELEVATION):
        job.add_required_document(document_type)
    return job


def _as_read(*document_types: RequiredDocumentType) -> list[tuple[str, int]]:
    return [(each.description, each.position) for each in document_types]


def _documents(job: Job) -> list[tuple[str, int]]:
    return [(document.description, document.catalog_position) for document in job.required_documents]


def _stored_documents(repository: JobRepository, contract_number: ContractNumber) -> list[tuple[str, int]]:
    """The documentation of a stored job, after checking that getting it and listing it give the same."""
    obtained = _documents(repository.get(contract_number))
    [listed] = [_documents(job) for job in repository.list_jobs() if job.contract_number == contract_number]
    assert obtained == listed
    return obtained


@pytest.mark.parametrize("operation", ["add", "save"])
def test_the_documentation_is_kept_with_its_order_and_texts(repository: JobRepository, operation: str) -> None:
    """RF-4, RF-12, RF-39: three documents are read in the order of the catalog, each one with its description."""
    if operation == "save":
        repository.add(Job(ContractNumber(2026, 31)))
    getattr(repository, operation)(_job_with_documents())
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION, OPENINGS)


@pytest.mark.parametrize("operation", ["add", "save"])
def test_documents_with_the_same_position_keep_the_order_in_which_they_were_added(
    repository: JobRepository, operation: str
) -> None:
    """RF-12, RF-39: the catalog changed between adding them, and the first one added still goes first, also after
    saving what was read."""
    first, second = RequiredDocumentType(PLAN.description, 1), RequiredDocumentType(ELEVATION.description, 1)
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(first)
    job.add_required_document(second)
    if operation == "save":
        repository.add(Job(ContractNumber(2026, 31)))
    getattr(repository, operation)(job)
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(first, second)

    repository.save(repository.get(ContractNumber(2026, 31)))
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(first, second)


def test_a_document_added_after_reading_the_job_goes_in_its_place(repository: JobRepository) -> None:
    """RF-12, RF-4: to a job read with the first and the third kind of the catalog, the second is added between them."""
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(PLAN)
    job.add_required_document(OPENINGS)
    repository.add(job)

    read = repository.get(ContractNumber(2026, 31))
    read.add_required_document(ELEVATION)
    repository.save(read)

    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION, OPENINGS)


def test_a_removed_document_is_not_kept(repository: JobRepository) -> None:
    """RF-12, RF-4: removing one and saving leaves the others in order, and removing them all leaves none."""
    repository.add(_job_with_documents())
    job = repository.get(ContractNumber(2026, 31))
    job.remove_required_document(ELEVATION.description)
    repository.save(job)
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, OPENINGS)

    job.remove_required_document(PLAN.description)
    job.remove_required_document(OPENINGS.description)
    repository.save(job)
    assert _stored_documents(repository, ContractNumber(2026, 31)) == []


def test_each_job_keeps_its_own_documentation(repository: JobRepository) -> None:
    """RF-4, RF-12: two jobs can ask for the same kind, and saving one does not touch the other."""
    other = Job(ContractNumber(2026, 32))
    other.add_required_document(PLAN)
    repository.add(_job_with_documents())
    repository.add(other)
    repository.add(Job(ContractNumber(2026, 33)))
    other.add_required_document(OPENINGS)
    repository.save(other)

    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION, OPENINGS)
    assert _stored_documents(repository, ContractNumber(2026, 32)) == _as_read(PLAN, OPENINGS)
    assert _stored_documents(repository, ContractNumber(2026, 33)) == []


def test_an_unsaved_change_of_the_documentation_is_not_kept(repository: JobRepository) -> None:
    """RF-12, ADR-0016: the repository does not share its documentation, neither with who stored it nor with who
    reads it."""
    added = _job_with_documents()
    repository.add(added)
    obtained = repository.get(ContractNumber(2026, 31))
    [listed] = repository.list_jobs()
    for job in (added, obtained, listed):
        job.remove_required_document(PLAN.description)
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION, OPENINGS)


def test_a_locked_job_is_read_with_its_documentation(repository: JobRepository) -> None:
    """RF-40, RF-12: a job with the PDF generated is read whole, with its deliverables and its documentation."""
    job = _job_with_deliverables()
    job.add_required_document(PLAN)
    job.mark_pdf_generated(SOME_PDF)
    repository.add(job)

    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN)
    obtained = repository.get(ContractNumber(2026, 31))
    with pytest.raises(JobLockedError):
        obtained.remove_required_document(PLAN.description)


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
    job.mark_pdf_generated(SOME_PDF)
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


def test_the_connection_checks_the_foreign_keys(tmp_path: Path) -> None:
    """ADR-0022, RNF-7: SQLite does not check them unless the connection asks for it."""
    repository = SqliteJobRepository(tmp_path)
    assert repository._connection.execute("PRAGMA foreign_keys").fetchone() == (1,)
    repository.close()


def test_database_rejects_a_deliverable_of_a_job_that_does_not_exist(tmp_path: Path) -> None:
    """ADR-0022, RNF-7: a row without its parent is an error that is seen and not data that is lost without notice."""
    repository = SqliteJobRepository(tmp_path)
    with pytest.raises(sqlite3.IntegrityError) as error:
        repository._connection.execute(
            "INSERT INTO deliverables (contract_number, short_name, description, note) VALUES (20269999, '', '', '')"
        )
    assert error.value.sqlite_errorname == "SQLITE_CONSTRAINT_FOREIGNKEY"
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_broken_foreign_key_comes_out_as_it_is_and_keeps_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str
) -> None:
    """ADR-0022, ADR-0018, RNF-7: it is a bug and not a write failure, so it is not a JobNotSavedError."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_deliverables())
    number = ContractNumber(2026, 31 if operation == "save" else 32)

    def orphan_deliverable(job: Job) -> None:
        repository._connection.execute(
            "INSERT INTO deliverables (contract_number, short_name, description, note) VALUES (20269999, '', '', '')"
        )

    monkeypatch.setattr(repository, "_insert_deliverables", orphan_deliverable)
    with pytest.raises(sqlite3.IntegrityError) as error:
        getattr(repository, operation)(Job(number, "Estudio Pérez"))
    assert error.value.sqlite_errorname == "SQLITE_CONSTRAINT_FOREIGNKEY"

    [job] = repository.list_jobs()
    assert (job.contract_number, job.client_name) == (ContractNumber(2026, 31), "Interiorismos García")
    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]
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


@contextmanager
def _full_disk(repository: SqliteJobRepository) -> Iterator[None]:
    """The file of the database cannot grow. The job and its short texts fit in it, so what fails is the insertion of a
    deliverable with a long description."""
    connection = repository._connection
    [pages] = connection.execute("PRAGMA page_count").fetchone()
    [limit] = connection.execute("PRAGMA max_page_count").fetchone()
    connection.execute(f"PRAGMA max_page_count = {pages:d}")
    yield
    connection.execute(f"PRAGMA max_page_count = {limit:d}")


@contextmanager
def _busy_database(repository: SqliteJobRepository) -> Iterator[None]:
    """Another program is reading, so every statement works and what fails is the COMMIT."""
    connection = repository._connection
    connection.execute("PRAGMA busy_timeout = 0")
    [(_, _, database_path)] = connection.execute("PRAGMA database_list").fetchall()
    with closing(sqlite3.connect(database_path, autocommit=True)) as reader:
        reader.execute("BEGIN")
        reader.execute("SELECT * FROM jobs").fetchall()
        yield


LONG = DeliverableType("Largo", "No cabe. " * 10_000, ())

failures = pytest.mark.parametrize(
    ("failure", "error_name"),
    [(_full_disk, "SQLITE_FULL"), (_busy_database, "SQLITE_BUSY")],
    ids=["inserting a deliverable", "committing"],
)
Failure = Callable[[SqliteJobRepository], AbstractContextManager[None]]


@failures
def test_a_save_that_fails_halfway_keeps_what_was_saved(tmp_path: Path, failure: Failure, error_name: str) -> None:
    """RNF-7, RF-4, ADR-0018: the job keeps its client and deliverables, and it can be saved whole afterwards."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_deliverables())
    job = repository.get(ContractNumber(2026, 31))
    job.set_client_name("Estudio Pérez")
    job.remove_deliverable(job.deliverables[0])
    job.add_deliverable(LONG)

    with failure(repository), pytest.raises(JobNotSavedError) as caught:
        repository.save(job)
    assert isinstance(caught.value.__cause__, sqlite3.OperationalError)
    assert caught.value.__cause__.sqlite_errorname == error_name
    assert repository.get(ContractNumber(2026, 31)).client_name == "Interiorismos García"
    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]

    repository.save(job)
    assert repository.get(ContractNumber(2026, 31)).client_name == "Estudio Pérez"
    assert _stored(repository, ContractNumber(2026, 31)) == [OUTSIDE, PRIVATE, (LONG.short_name, LONG.description, "")]
    repository.close()


@failures
def test_an_add_that_fails_halfway_leaves_no_job(tmp_path: Path, failure: Failure, error_name: str) -> None:
    """RNF-7, RF-2, ADR-0018: the new job does not exist, and it can be added whole afterwards."""
    repository = SqliteJobRepository(tmp_path)
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(LONG)

    with failure(repository), pytest.raises(JobNotSavedError) as caught:
        repository.add(job)
    assert isinstance(caught.value.__cause__, sqlite3.OperationalError)
    assert caught.value.__cause__.sqlite_errorname == error_name
    assert repository.list_jobs() == []

    repository.add(job)
    assert _stored(repository, ContractNumber(2026, 31)) == [(LONG.short_name, LONG.description, "")]
    repository.close()


@failures
def test_a_save_that_fails_halfway_keeps_the_hours_that_were_saved(
    tmp_path: Path, failure: Failure, error_name: str
) -> None:
    """RNF-7, RF-14, ADR-0018: the hours of the last save stay, and the changes can be saved whole afterwards."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_hours())
    job = repository.get(ContractNumber(2026, 31))
    job.set_hours(job.deliverables[0], MODELING.code, Decimal(8))
    job.set_hours(job.deliverables[1], RENDERING.code, Decimal(2))
    job.add_deliverable(LONG)

    with failure(repository), pytest.raises(JobNotSavedError) as caught:
        repository.save(job)
    assert isinstance(caught.value.__cause__, sqlite3.OperationalError)
    assert caught.value.__cause__.sqlite_errorname == error_name
    assert _stored_lines(repository, ContractNumber(2026, 31)) == [WITH_HOURS, WITHOUT_HOURS]

    repository.save(job)
    assert _stored_lines(repository, ContractNumber(2026, 31)) == [
        [(*MODELING_LINE, Decimal(8)), (*RENDERING_LINE, Decimal("0.33"))],
        [(*MODELING_LINE, ZERO), (*RENDERING_LINE, Decimal(2))],
        [],
    ]
    repository.close()


LONG_DOCUMENT = RequiredDocumentType("No cabe. " * 10_000, 9)


def _job_with_two_of_each() -> Job:
    """20260031 with two deliverables and two documents."""
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    job.add_deliverable(INTERIOR)
    job.add_deliverable(EXTERIOR)
    job.add_required_document(PLAN)
    job.add_required_document(ELEVATION)
    return job


TWO_DELIVERABLES = [(INTERIOR.short_name, INTERIOR.description, ""), OUTSIDE]


@pytest.mark.parametrize(
    ("failure", "error_name"),
    [(_full_disk, "SQLITE_FULL"), (_busy_database, "SQLITE_BUSY")],
    ids=["inserting a document", "committing"],
)
def test_a_save_that_fails_in_the_documentation_keeps_what_was_saved(
    tmp_path: Path, failure: Failure, error_name: str
) -> None:
    """RNF-7, RF-4, RF-12, ADR-0018: the job keeps its client, deliverables and documentation, and it can be saved
    whole afterwards. The only long text is that of a document, so a full disk fails when inserting it."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_two_of_each())
    job = repository.get(ContractNumber(2026, 31))
    job.set_client_name("Estudio Pérez")
    job.remove_deliverable(job.deliverables[0])
    job.remove_required_document(PLAN.description)
    job.add_required_document(LONG_DOCUMENT)

    with failure(repository), pytest.raises(JobNotSavedError) as caught:
        repository.save(job)
    assert isinstance(caught.value.__cause__, sqlite3.OperationalError)
    assert caught.value.__cause__.sqlite_errorname == error_name
    assert repository.get(ContractNumber(2026, 31)).client_name == "Interiorismos García"
    assert _stored(repository, ContractNumber(2026, 31)) == TWO_DELIVERABLES
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION)

    repository.save(job)
    assert repository.get(ContractNumber(2026, 31)).client_name == "Estudio Pérez"
    assert _stored(repository, ContractNumber(2026, 31)) == [OUTSIDE]
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(ELEVATION, LONG_DOCUMENT)
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_broken_constraint_in_a_document_comes_out_and_keeps_nothing(tmp_path: Path, operation: str) -> None:
    """RNF-7, ADR-0018: it is a bug and not a write failure, so it comes out as it is, with nothing half done."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_two_of_each())
    number = ContractNumber(2026, 31 if operation == "save" else 32)
    # NULL breaks the NOT NULL constraint of the position.
    broken = RequiredDocument(PLAN.description, None)  # type: ignore[arg-type]
    with pytest.raises(sqlite3.IntegrityError):
        getattr(repository, operation)(Job(number, "Estudio Pérez", required_documents=[broken]))

    [job] = repository.list_jobs()
    assert (job.contract_number, job.client_name) == (ContractNumber(2026, 31), "Interiorismos García")
    assert _stored(repository, ContractNumber(2026, 31)) == TWO_DELIVERABLES
    assert _stored_documents(repository, ContractNumber(2026, 31)) == _as_read(PLAN, ELEVATION)
    repository.close()


@pytest.mark.parametrize("operation", ["add", "save"])
def test_a_broken_constraint_in_a_deliverable_comes_out_and_keeps_nothing(tmp_path: Path, operation: str) -> None:
    """RNF-7, ADR-0018: it is a bug and not a write failure, so it comes out as it is, with nothing half done."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(_job_with_deliverables())
    number = ContractNumber(2026, 31 if operation == "save" else 32)
    broken = Deliverable(INTERIOR.short_name, INTERIOR.description)
    # Behind the constructor, which would strip it: NULL breaks the NOT NULL constraint of the note.
    broken._note = None  # type: ignore[assignment]
    with pytest.raises(sqlite3.IntegrityError):
        getattr(repository, operation)(Job(number, "Estudio Pérez", deliverables=[broken]))

    [job] = repository.list_jobs()
    assert (job.contract_number, job.client_name) == (ContractNumber(2026, 31), "Interiorismos García")
    assert _stored(repository, ContractNumber(2026, 31)) == [BATHROOM, OUTSIDE, PRIVATE]
    repository.close()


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
