"""The rush mark of a job, in its page: what it changes in the amounts, the deadlines and the list."""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.sqlite_repository import DATABASE_NAME, SqliteJobRepository
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_list import JobList
from contractmaker.ui.job_page import JobPage
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.required_document_list import RequiredDocumentList
from contractmaker.ui.rush_mark import RushMark
from contractmaker.ui.theme import READ_ONLY_CLASS
from tests.reference_jobs import DESIGNER, SOME_PDF, WORK_ORDERS, job_20240024, reference_job
from tests.ui.estimate_steps import texts, write_hours

# Subtotal, surcharge if the job is rush, VAT, total, deposit and final payment.
AMOUNTS = ["370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €"]
RUSH_AMOUNTS = ["370,40 €", "185,20 €", "116,68 €", "672,28 €", "336,14 €", "336,14 €"]
# Total of hours, turnaround and time for revisions.
DEADLINES = ["33,2 horas", "5 días laborables", "10 días laborables"]
RUSH_DEADLINES = ["33,2 horas", "5 días laborables", "0 días laborables"]


def _rush(job: Job) -> Job:
    job.set_rush(True)
    return job


def _store(data_dir: Path, job: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    repository.add(job)
    repository.close()


def _stored_job(data_dir: Path) -> Job:
    """The job 20260031 as it is on disk, not as the running application holds it."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return job


def _job_with_hours(hours: dict[str, str]) -> Job:
    """The job 20260031 with one deliverable that has those hours in those work orders."""
    job = Job(ContractNumber(2026, 31))
    work_orders = tuple(WORK_ORDERS[code] for code in hours)
    deliverable = job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "...", work_orders))
    for code, text in hours.items():
        job.set_hours(deliverable, code, Decimal(text))
    return job


def _box(user: User) -> ui.checkbox:
    [mark] = user.find(RushMark).elements
    [box] = [each for each in mark.descendants() if isinstance(each, ui.checkbox)]
    return box


def _press(user: User) -> None:
    UserInteraction(user, {_box(user)}, None).click()


def _amounts(user: User) -> list[str]:
    [block] = user.find(JobAmounts).elements
    # The title, and then each label with its amount.
    return texts(block)[2::2]


def _deadlines(user: User) -> list[str]:
    [block] = user.find(JobDeadlines).elements
    return texts(block)[2::2]


@pytest.mark.parametrize(
    ("job", "checked", "read_only"),
    [
        (job_20240024(), False, False),
        (_rush(job_20240024()), True, False),
        (reference_job(), False, True),
    ],
    ids=["not rush", "rush", "with a PDF"],
)
async def test_the_mark_shows_whether_the_job_is_rush(user: User, job: Job, checked: bool, read_only: bool) -> None:
    """RF-13, RF-40: the checkbox "Urgente" is checked if the job is rush; with a PDF, neither the keyboard nor the
    pointer reaches it, without being disabled."""
    if read_only:
        job.mark_pdf_generated(SOME_PDF)
    repository = InMemoryJobRepository()
    repository.add(job)
    open_jobs = OpenJobs(repository, lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path("unused")), DESIGNER)

    @ui.page("/rush-mark-check")
    def page() -> None:
        RushMark(job, JobSaver(open_jobs, job))

    await user.open("/rush-mark-check")

    box = _box(user)
    assert (box.text, box.value, box.enabled) == ("Urgente", checked, True)
    assert (READ_ONLY_CLASS in box.classes, box.props.get("tabindex") == -1) == (read_only, read_only)


async def test_the_mark_is_between_the_documentation_and_the_amounts(user: User, data_dir: Path) -> None:
    """RF-13, ADR-0017: beside what it changes, right above the amounts of the job."""
    _store(data_dir, job_20240024())

    await user.open("/encargo/20260031")

    [page] = user.find(JobPage).elements
    blocks = [
        type(each) for each in page.descendants() if isinstance(each, RequiredDocumentList | RushMark | JobAmounts)
    ]
    assert blocks == [RequiredDocumentList, RushMark, JobAmounts]


async def test_marking_a_job_as_rush_adds_the_surcharge_and_takes_the_time_for_revisions(
    user: User, data_dir: Path
) -> None:
    """RF-13, RF-37, RF-19, RF-17: CA-1 and CA-2 of E4-H1, without loading the page again."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    assert (_amounts(user), _deadlines(user)) == (AMOUNTS, DEADLINES)

    _press(user)

    assert (_amounts(user), _deadlines(user)) == (RUSH_AMOUNTS, RUSH_DEADLINES)


async def test_unmarking_a_rush_job_brings_back_the_price_and_the_time_for_revisions(
    user: User, data_dir: Path
) -> None:
    """RF-13, RF-37, RF-19: CA-3 of E4-H1, and it is still unmarked when the job is opened again."""
    _store(data_dir, _rush(job_20240024()))
    await user.open("/encargo/20260031")

    _press(user)

    assert (_amounts(user), _deadlines(user)) == (AMOUNTS, DEADLINES)
    assert not _stored_job(data_dir).is_rush
    await user.open("/encargo/20260031")
    assert (_box(user).value, _amounts(user)) == (False, AMOUNTS)


async def test_the_surcharge_is_rounded_with_the_half_cent_going_up(user: User, data_dir: Path) -> None:
    """RF-37, RNF-3: CA-4 of E4-H1, a subtotal of 99,77 €."""
    _store(data_dir, _job_with_hours({"140-100": "4.5", "140-110": "0.11"}))
    await user.open("/encargo/20260031")

    _press(user)

    assert _amounts(user) == ["99,77 €", "49,89 €", "31,43 €", "181,09 €", "90,55 €", "90,54 €"]


async def test_changing_some_hours_of_a_rush_job_calculates_the_surcharge_again(user: User, data_dir: Path) -> None:
    """RF-37, RF-17, RNF-7: CA-5 of E4-H1, 7 hours instead of 8 in the 140-110 of the second deliverable."""
    _store(data_dir, _rush(job_20240024()))
    await user.open("/encargo/20260031")

    write_hours(user, 1, "140-110", Decimal(7))

    assert _amounts(user) == ["363,40 €", "181,70 €", "114,47 €", "659,57 €", "329,79 €", "329,78 €"]


async def test_a_rush_job_without_hours_has_a_surcharge_of_zero(user: User, data_dir: Path) -> None:
    """RF-37: CA-6 of E4-H1."""
    _store(data_dir, _job_with_hours({"140-100": "0"}))
    await user.open("/encargo/20260031")

    _press(user)

    assert _amounts(user) == ["0,00 €"] * 6


async def test_a_job_just_created_is_not_rush(user: User) -> None:
    """RF-13: CA-10 of E4-H1, the mark unchecked and no line of the surcharge."""
    await user.open("/")
    user.find(kind=ui.button, content="Crear encargo").click()
    await user.should_see(kind=RushMark)

    assert _box(user).value is False
    assert _amounts(user) == ["0,00 €"] * 5


@pytest.fixture
def job_of_before_the_rush_mark(data_dir: Path) -> None:
    """A database of the version without the rush mark, with the job 20260031, which the tool migrates when it starts."""
    _store(data_dir, job_20240024())
    with closing(sqlite3.connect(data_dir / DATABASE_NAME, autocommit=True)) as database:
        database.execute("ALTER TABLE jobs DROP COLUMN is_rush")
        database.execute("ALTER TABLE jobs DROP COLUMN agreed_turnaround_days")
        database.execute("ALTER TABLE jobs DROP COLUMN agreed_revision_days")
        database.execute("PRAGMA user_version = 6")


# The fixture goes first, so that the database is there before the tool starts.
async def test_a_job_of_before_the_rush_mark_is_not_rush(job_of_before_the_rush_mark: None, user: User) -> None:
    """RF-13, RNF-7, ADR-0016: CA-10 of E4-H1."""
    await user.open("/encargo/20260031")

    assert (_box(user).value, _amounts(user)) == (False, AMOUNTS)


async def test_the_list_shows_the_total_of_a_job_marked_as_rush(user: User, data_dir: Path) -> None:
    """RF-5, RF-37: CA-7 of E4-H1, after going back to the list."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")

    _press(user)
    await user.open("/")

    [shown] = user.find(JobList).elements
    [table] = [each for each in shown.descendants() if isinstance(each, ui.table)]
    assert [row["total"] for row in table.rows] == ["672,28 €"]
