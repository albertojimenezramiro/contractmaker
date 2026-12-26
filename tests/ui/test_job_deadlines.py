"""The deadlines of a job: its total of hours, its turnaround and its time for revisions."""

from collections.abc import Callable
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
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_saver import CHANGE_NOT_SAVED, JobSaver
from tests.reference_jobs import DESIGNER, SOME_PDF, WORK_ORDERS, job_20230023, job_20240024, reference_job
from tests.ui.conftest import Composed, set_clock
from tests.ui.estimate_steps import press_rush_mark, total, write_hours

LABELS = ("Total de horas", "Plazo de realización", "Plazo de cambios")


def _job_without_hours() -> Job:
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "...", (WORK_ORDERS["140-100"],)))
    return job


async def _open(user: User, job: Job) -> None:
    """The deadlines of the job on their own page."""

    repository = InMemoryJobRepository()
    repository.add(job)
    open_jobs = OpenJobs(repository, lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path("unused")), DESIGNER)

    @ui.page("/job-deadlines-check")
    def page() -> None:
        JobDeadlines(job, JobSaver(open_jobs, job))

    await user.open("/job-deadlines-check")


def _shown(user: User) -> list[str]:
    """The texts of the block of deadlines, in the order they are drawn."""
    [block] = user.find(JobDeadlines).elements
    return [each.text for each in block.descendants() if isinstance(each, ui.label)]


def _fields_in_sight(user: User) -> list[ui.input | ui.number | ui.select]:
    """The fields of the block of deadlines that can be seen."""
    [block] = user.find(JobDeadlines).elements
    return [
        each
        for each in block.descendants()
        if isinstance(each, ui.input | ui.number | ui.select)
        and all(shown.visible for shown in (each, *each.ancestors()))
    ]


def _expected(*values: str) -> list[str]:
    return ["Plazos del encargo", *(text for pair in zip(LABELS, values, strict=True) for text in pair)]


@pytest.mark.parametrize(
    ("job", "values"),
    [
        (job_20240024(), ("33,2 horas", "5 días laborables", "10 días laborables")),
        (job_20230023(), ("26,85 horas", "4 días laborables", "8 días laborables")),
        (_job_without_hours(), ("0 horas", "0 días laborables", "0 días laborables")),
    ],
    ids=["contract 20240024", "contract 20230023", "no hours"],
)
async def test_the_deadlines_of_a_job_are_shown(user: User, job: Job, values: tuple[str, ...]) -> None:
    """RF-18, RF-19, RF-21, RNF-10: CA-1, CA-2 and CA-4 of E2-H4, without generating the PDF."""
    await _open(user, job)

    assert _shown(user) == _expected(*values)


async def test_the_deadlines_are_aligned_like_amounts(user: User) -> None:
    """RF-21, RNF-10: the values end at the same place and their figures have the same width (docs/interfaz.md, §3)."""
    await _open(user, job_20240024())

    [block] = user.find(JobDeadlines).elements
    aligned = [each for each in block.descendants() if {"text-right", "tabular-nums"} <= set(each.classes)]
    assert [each.text for each in aligned] == ["33,2 horas", "5 días laborables", "10 días laborables"]


async def test_the_deadlines_of_a_job_can_only_be_read_in_its_page_after_the_amounts(
    user: User, data_dir: Path
) -> None:
    """RF-35, RF-18, RF-19, RF-20: CA-8 of E2-H4, the page of the job has its deadlines, after its amounts, and no field
    to write any of them in but the one of the revision days agreed, empty, as it is not rush."""
    repository = SqliteJobRepository(data_dir)
    repository.add(job_20240024())
    repository.close()

    await user.open("/encargo/20260031")

    assert _shown(user) == _expected("33,2 horas", "5 días laborables", "10 días laborables")
    [block] = user.find(JobDeadlines).elements
    [field] = _fields_in_sight(user)
    assert (field.props["label"], field.value) == (REVISION_LABEL, "")
    [amounts] = user.find(JobAmounts).elements
    siblings = amounts.parent_slot.children
    assert siblings.index(block) == siblings.index(amounts) + 1


LABEL = "Plazo acordado (días laborables)"
REVISION_LABEL = "Plazo de cambios acordado (días laborables)"
NOT_A_WHOLE_NUMBER = "Escribe un número entero de días, 1 o más"


def _rush_job(agreed: int | None = None) -> Job:
    """The job 20260031 of the contract 20240024, rush: 33,2 hours and 672,28 €."""
    job = job_20240024()
    job.set_rush(True)
    if agreed is not None:
        job.set_agreed_turnaround_days(agreed)
    return job


def _store(data_dir: Path, job: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    repository.add(job)
    repository.close()


async def _open_job(user: User, data_dir: Path, job: Job) -> None:
    _store(data_dir, job)
    await user.open("/encargo/20260031")


def _field(user: User, label: str = LABEL) -> ui.input:
    """The only field in sight of the block, which has that label."""
    [field] = _fields_in_sight(user)
    assert isinstance(field, ui.input)
    assert field.props["label"] == label
    return field


def _leave(user: User, label: str = LABEL) -> None:
    UserInteraction(user, {_field(user, label)}, None).trigger("blur")


def _write(user: User, text: str, label: str = LABEL) -> None:
    _field(user, label).value = text
    _leave(user, label)


def _error(user: User, label: str = LABEL) -> str | None:
    field = _field(user, label)
    return field.props["error-message"] if field.props.get("error") else None


def _turnaround(user: User) -> str:
    return _shown(user)[4]


def _revisions(user: User) -> str:
    return _shown(user)[6]


async def test_an_agreed_turnaround_is_shown_instead_of_the_calculated_one(user: User, data_dir: Path) -> None:
    """RF-38: CA-1 of E4-H3, 3 days instead of 5, with the same total, and they are kept."""
    await _open_job(user, data_dir, _rush_job())
    assert (_turnaround(user), _field(user).value) == ("5 días laborables", "")

    _write(user, "3")

    assert (_turnaround(user), _revisions(user), total(user)) == ("3 días laborables", "0 días laborables", "672,28 €")
    await user.open("/encargo/20260031")
    assert (_turnaround(user), _field(user).value) == ("3 días laborables", "3")


async def test_an_agreed_turnaround_may_be_shorter_or_longer_than_the_calculated_one(
    user: User, data_dir: Path
) -> None:
    """RF-38: CA-2 of E4-H3."""
    await _open_job(user, data_dir, _rush_job())

    _write(user, "1")
    assert _turnaround(user) == "1 día laborable"

    _write(user, "12")
    assert _turnaround(user) == "12 días laborables"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("0", NOT_A_WHOLE_NUMBER),
        ("-1", NOT_A_WHOLE_NUMBER),
        ("2,5", NOT_A_WHOLE_NUMBER),
        ("tres", NOT_A_WHOLE_NUMBER),
        ("10000", "Escribe como mucho 9999 días"),
    ],
)
async def test_an_agreed_turnaround_that_is_not_valid_is_not_taken(
    user: User, data_dir: Path, text: str, message: str
) -> None:
    """RF-38, RNF-10: CA-3 of E4-H3, the error below the field, which keeps what was written."""
    await _open_job(user, data_dir, _rush_job(3))

    _write(user, text)

    assert (_error(user), _field(user).value, _turnaround(user)) == (message, text, "3 días laborables")
    # Saving another part of the page does not take it off.
    write_hours(user, 1, "140-110", Decimal("6.8"))
    assert (_error(user), _field(user).value) == (message, text)
    await user.open("/encargo/20260031")
    assert (_error(user), _field(user).value, _turnaround(user)) == (None, "3", "3 días laborables")


@pytest.mark.parametrize(
    ("text", "shown", "turnaround"),
    [("4", "4", "4 días laborables"), ("03", "3", "3 días laborables"), ("3", "3", "3 días laborables")],
    ids=["another one", "the same written another way", "back to the one it had"],
)
async def test_correcting_the_agreed_turnaround_takes_the_error_off(
    user: User, data_dir: Path, text: str, shown: str, turnaround: str
) -> None:
    """RF-38."""
    await _open_job(user, data_dir, _rush_job(3))
    _write(user, "0")

    _write(user, text)

    assert (_error(user), _field(user).value, _turnaround(user)) == (None, shown, turnaround)


async def test_the_agreed_turnaround_does_not_change_with_the_hours(user: User, data_dir: Path) -> None:
    """RF-38: CA-4 of E4-H3, 32 hours instead of 33,2."""
    await _open_job(user, data_dir, _rush_job(3))

    write_hours(user, 1, "140-110", Decimal("6.8"))

    assert (_shown(user)[2], _turnaround(user), _field(user).value) == ("32 horas", "3 días laborables", "3")


async def test_erasing_the_agreed_turnaround_brings_back_the_calculated_one(user: User, data_dir: Path) -> None:
    """RF-38: CA-5 of E4-H3, 4 days for 32 hours and 5 for 33,2."""
    await _open_job(user, data_dir, _rush_job(3))
    write_hours(user, 1, "140-110", Decimal("6.8"))

    _write(user, "")

    assert (_error(user), _field(user).value, _turnaround(user)) == (None, "", "4 días laborables")
    write_hours(user, 1, "140-110", Decimal(8))
    assert _turnaround(user) == "5 días laborables"


async def test_entering_and_leaving_the_empty_field_agrees_nothing(user: User, data_dir: Path) -> None:
    """RF-38: CA-5 of E4-H3, the field is never filled with the calculated turnaround."""
    await _open_job(user, data_dir, _rush_job())

    _leave(user)
    write_hours(user, 1, "140-110", Decimal("6.8"))

    assert (_field(user).value, _turnaround(user)) == ("", "4 días laborables")


async def test_a_job_that_is_not_rush_has_no_field_for_the_turnaround(user: User, data_dir: Path) -> None:
    """RF-38, RF-35: CA-6 of E4-H3."""
    await _open_job(user, data_dir, job_20240024())

    assert [each.props["label"] for each in _fields_in_sight(user)] == [REVISION_LABEL]


async def test_unmarking_the_job_as_rush_keeps_the_agreed_turnaround(user: User, data_dir: Path) -> None:
    """RF-38: CA-7 of E4-H3, without loading the page again."""
    await _open_job(user, data_dir, _rush_job(3))

    press_rush_mark(user)

    assert (_turnaround(user), _revisions(user)) == ("5 días laborables", "10 días laborables")
    assert _field(user, REVISION_LABEL).value == ""

    press_rush_mark(user)

    assert (_turnaround(user), _revisions(user), _field(user).value) == ("3 días laborables", "0 días laborables", "3")


async def test_what_was_written_in_the_field_does_not_count_once_the_job_is_not_rush(
    user: User, data_dir: Path
) -> None:
    """RF-38: a value that is not valid goes with its error, and the field comes back with that of the job."""
    await _open_job(user, data_dir, _rush_job(3))
    _write(user, "0")

    press_rush_mark(user)
    press_rush_mark(user)

    assert (_error(user), _field(user).value, _turnaround(user)) == (None, "3", "3 días laborables")


async def _open_in_two_windows(user: User, create_user: Callable[[], User], data_dir: Path, job: Job) -> User:
    _store(data_dir, job)
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    return other


async def test_leaving_the_field_of_a_window_left_behind_does_not_undo_what_another_one_agreed(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-38, RNF-7, ADR-0016: the field not changed there shows what the job has now."""
    other = await _open_in_two_windows(user, create_user, data_dir, _rush_job())
    _write(other, "3")

    _leave(user)

    assert (_field(user).value, _turnaround(user)) == ("3", "3 días laborables")


async def test_a_window_still_showing_the_field_of_a_job_no_longer_rush_takes_nothing_from_it(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-38: unmarked in another window, what is written is not taken, and the field goes."""
    other = await _open_in_two_windows(user, create_user, data_dir, _rush_job(3))
    press_rush_mark(other)

    _write(user, "7")

    assert _field(user, REVISION_LABEL).value == ""
    assert _turnaround(user) == "5 días laborables"
    press_rush_mark(other)
    await user.open("/encargo/20260031")
    assert _field(user).value == "3"


async def test_the_agreed_turnaround_is_kept_as_soon_as_its_field_is_left(user: User, data_dir: Path) -> None:
    """RF-38, RNF-7: CA-11 of E4-H3, it is on disk without doing anything else, so that closing the tool by force does
    not lose it (the killed process is in tests/integration/test_durability.py)."""
    await _open_job(user, data_dir, _rush_job())

    _write(user, "3")

    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (stored.agreed_turnaround_days, stored.turnaround_days()) == (3, 3)


async def test_an_agreed_turnaround_that_cannot_be_saved_is_told_and_saved_later(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-38, RNF-7, RNF-10: CA-12 of E4-H3, the field keeps what was written, and leaving it again saves it."""
    await _open_job(user, data_dir, _rush_job())
    save = SqliteJobRepository.save

    def refuse(self: SqliteJobRepository, job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "save", refuse)

    _write(user, "3")

    await user.should_see(CHANGE_NOT_SAVED)
    assert (_field(user).value, _turnaround(user)) == ("3", "3 días laborables")

    monkeypatch.setattr(SqliteJobRepository, "save", save)
    _leave(user)

    await user.should_not_see(CHANGE_NOT_SAVED)
    await user.open("/encargo/20260031")
    assert _field(user).value == "3"


@pytest.mark.parametrize("text", ["0", "03"], ids=["not valid", "the same days written another way"])
async def test_a_change_not_saved_is_tried_again_on_leaving_an_agreed_turnaround_that_takes_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    """RNF-7, RF-38: leaving any field tries again, also the agreed turnaround when it gives nothing new to the job."""
    await _open_job(user, data_dir, _rush_job(3))
    save = SqliteJobRepository.save

    def refuse(self: SqliteJobRepository, job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "save", refuse)
    write_hours(user, 1, "140-110", Decimal("6.8"))
    await user.should_see(CHANGE_NOT_SAVED)
    monkeypatch.setattr(SqliteJobRepository, "save", save)

    _write(user, text)

    await user.should_not_see(CHANGE_NOT_SAVED)
    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (stored.total_hours(), stored.agreed_turnaround_days) == (Decimal(32), 3)


async def test_the_agreed_turnaround_of_a_job_with_a_pdf_can_only_be_read(user: User, data_dir: Path) -> None:
    """RF-38, RF-40: CA-14 of E4-H3, and once the job is put back "en preparación" it can be changed again."""
    job = _rush_job(3)
    job.mark_pdf_generated(SOME_PDF)
    await _open_job(user, data_dir, job)
    assert (_turnaround(user), _field(user).value) == ("3 días laborables", "3")
    assert "readonly" in _field(user).props

    _write(user, "7")

    assert _turnaround(user) == "3 días laborables"

    user.find(kind=ui.button, content="Poner en preparación").click()

    assert (_turnaround(user), _field(user).value) == ("3 días laborables", "3")
    assert "readonly" not in _field(user).props
    _write(user, "7")
    assert _turnaround(user) == "7 días laborables"


async def test_a_window_left_behind_cannot_agree_a_turnaround_once_the_job_has_its_pdf(
    user: User,
    create_user: Callable[[], User],
    data_dir: Path,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """RF-38, RF-40: CA-15 of E4-H3, generated in the first window with the 5 days of its hours."""
    # Before the start date of the job.
    set_clock(monkeypatch, datetime(2027, 2, 1, 11, 0, tzinfo=UTC))
    job = reference_job()
    job.set_rush(True)
    other = await _open_in_two_windows(user, create_user, data_dir, job)
    user.find(kind=ui.button, content="Generar contrato").click()
    assert composed.contract.quote_summary.turnaround_days == 5

    _write(other, "3")

    await other.should_see("PDF generado el 01/02/2027")
    assert (_turnaround(other), "readonly" in _field(other).props) == ("5 días laborables", True)
    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (stored.agreed_turnaround_days, stored.turnaround_days()) == (None, 5)


async def test_a_change_of_project_in_a_window_left_behind_keeps_the_agreed_turnaround(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-38, RNF-7, ADR-0016: CA-13 of E4-H3, both changes are there when the job is opened again."""
    other = await _open_in_two_windows(user, create_user, data_dir, _rush_job())
    _write(user, "3")
    assert _field(other).value == ""
    [project] = other.find(kind=ui.input, content="Proyecto").elements

    project.value = "Reforma de baño y aseo"
    UserInteraction(other, {project}, None).trigger("blur")

    await user.open("/encargo/20260031")
    assert (_turnaround(user), _field(user).value) == ("3 días laborables", "3")
    [project] = user.find(kind=ui.input, content="Proyecto").elements
    assert project.value == "Reforma de baño y aseo"


def _job(agreed: int | None = None) -> Job:
    """The job 20260031 of the contract 20240024, not rush: 33,2 hours and 10 revision days."""
    job = job_20240024()
    if agreed is not None:
        job.set_agreed_revision_days(agreed)
    return job


def _agreed(user: User) -> str:
    """What the field of the agreed revision days has."""
    return _field(user, REVISION_LABEL).value


def _agree(user: User, text: str) -> None:
    _write(user, text, REVISION_LABEL)


async def test_agreed_revision_days_are_shown_instead_of_the_calculated_ones(user: User, data_dir: Path) -> None:
    """RF-20: CA-1 of E6-H2, 7 days instead of 10, with the same turnaround and total, and they are kept."""
    await _open_job(user, data_dir, _job())
    assert (_revisions(user), _agreed(user)) == ("10 días laborables", "")

    _agree(user, "7")

    assert (_turnaround(user), _revisions(user), total(user)) == ("5 días laborables", "7 días laborables", "448,18 €")
    await user.open("/encargo/20260031")
    assert (_revisions(user), _agreed(user)) == ("7 días laborables", "7")


async def test_agreed_revision_days_may_be_fewer_or_more_than_the_calculated_ones(user: User, data_dir: Path) -> None:
    """RF-20: CA-2 of E6-H2."""
    await _open_job(user, data_dir, _job())

    _agree(user, "1")
    assert _revisions(user) == "1 día laborable"

    _agree(user, "30")
    assert _revisions(user) == "30 días laborables"


async def test_the_agreed_revision_days_do_not_change_with_the_hours(user: User, data_dir: Path) -> None:
    """RF-20: CA-3 of E6-H2, 32 hours instead of 33,2."""
    await _open_job(user, data_dir, _job(7))

    write_hours(user, 1, "140-110", Decimal("6.8"))

    assert (_shown(user)[2], _turnaround(user), _revisions(user), _agreed(user)) == (
        "32 horas",
        "4 días laborables",
        "7 días laborables",
        "7",
    )


async def test_erasing_the_agreed_revision_days_brings_back_the_calculated_ones(user: User, data_dir: Path) -> None:
    """RF-20: CA-4 of E6-H2, 8 days for 32 hours and 10 for 33,2."""
    await _open_job(user, data_dir, _job(7))
    write_hours(user, 1, "140-110", Decimal("6.8"))

    _agree(user, "")

    assert (_error(user, REVISION_LABEL), _agreed(user), _revisions(user)) == (None, "", "8 días laborables")
    write_hours(user, 1, "140-110", Decimal(8))
    assert _revisions(user) == "10 días laborables"


async def test_entering_and_leaving_the_empty_field_agrees_no_revision_days(user: User, data_dir: Path) -> None:
    """RF-20: CA-4 of E6-H2, the field is never filled with the calculated revision days."""
    await _open_job(user, data_dir, _job())

    _leave(user, REVISION_LABEL)
    write_hours(user, 1, "140-110", Decimal("6.8"))

    assert (_agreed(user), _revisions(user)) == ("", "8 días laborables")


async def test_the_agreed_revision_days_are_only_of_their_job(user: User, data_dir: Path) -> None:
    """RF-20: CA-5 of E6-H2."""
    other = Job(ContractNumber(2026, 32))
    deliverable = other.add_deliverable(DeliverableType("Perspectiva", "...", (WORK_ORDERS["140-100"],)))
    other.set_hours(deliverable, "140-100", Decimal(40))
    _store(data_dir, other)
    await _open_job(user, data_dir, _job())

    _agree(user, "7")

    await user.open("/encargo/20260032")
    assert (_revisions(user), _agreed(user)) == ("10 días laborables", "")


async def test_a_rush_job_has_no_field_for_the_revision_days(user: User, data_dir: Path) -> None:
    """RF-20, RF-19: CA-6 of E6-H2, the only field is that of the turnaround."""
    await _open_job(user, data_dir, _rush_job())

    assert [each.props["label"] for each in _fields_in_sight(user)] == [LABEL]
    assert _revisions(user) == "0 días laborables"


async def test_marking_the_job_as_rush_keeps_the_agreed_revision_days(user: User, data_dir: Path) -> None:
    """RF-20: CA-7 of E6-H2, without loading the page again."""
    await _open_job(user, data_dir, _job(7))

    press_rush_mark(user)

    assert (_revisions(user), _field(user).value) == ("0 días laborables", "")

    press_rush_mark(user)

    assert (_revisions(user), _agreed(user)) == ("7 días laborables", "7")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("0", NOT_A_WHOLE_NUMBER),
        ("-1", NOT_A_WHOLE_NUMBER),
        ("2,5", NOT_A_WHOLE_NUMBER),
        ("tres", NOT_A_WHOLE_NUMBER),
        ("10000", "Escribe como mucho 9999 días"),
    ],
)
async def test_agreed_revision_days_that_are_not_valid_are_not_taken(
    user: User, data_dir: Path, text: str, message: str
) -> None:
    """RF-20, RNF-10: CA-8 of E6-H2, the error below the field, which keeps what was written."""
    await _open_job(user, data_dir, _job(7))

    _agree(user, text)

    assert (_error(user, REVISION_LABEL), _agreed(user), _revisions(user)) == (message, text, "7 días laborables")
    await user.open("/encargo/20260031")
    assert (_error(user, REVISION_LABEL), _agreed(user), _revisions(user)) == (None, "7", "7 días laborables")


async def test_the_agreed_revision_days_are_kept_as_soon_as_their_field_is_left(user: User, data_dir: Path) -> None:
    """RF-20, RNF-7: CA-17 of E6-H2, they are on disk without doing anything else, so that closing the tool by force does
    not lose them (the killed process is in tests/integration/test_durability.py)."""
    await _open_job(user, data_dir, _job())

    _agree(user, "7")

    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (stored.agreed_revision_days, stored.revision_days()) == (7, 7)


async def test_agreed_revision_days_that_cannot_be_saved_are_told_and_saved_later(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-20, RNF-7, RNF-10: CA-18 of E6-H2, the field keeps what was written, and leaving it again saves it."""
    await _open_job(user, data_dir, _job())
    save = SqliteJobRepository.save

    def refuse(self: SqliteJobRepository, job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "save", refuse)

    _agree(user, "7")

    await user.should_see(CHANGE_NOT_SAVED)
    assert (_agreed(user), _revisions(user)) == ("7", "7 días laborables")

    monkeypatch.setattr(SqliteJobRepository, "save", save)
    _leave(user, REVISION_LABEL)

    await user.should_not_see(CHANGE_NOT_SAVED)
    await user.open("/encargo/20260031")
    assert _agreed(user) == "7"


async def test_the_agreed_revision_days_of_a_job_with_a_pdf_can_only_be_read(user: User, data_dir: Path) -> None:
    """RF-20, RF-40: CA-15 of E6-H2, and once the job is put back "en preparación" they can be changed again."""
    job = _job(7)
    job.mark_pdf_generated(SOME_PDF)
    await _open_job(user, data_dir, job)
    assert (_revisions(user), _agreed(user)) == ("7 días laborables", "7")
    assert "readonly" in _field(user, REVISION_LABEL).props

    _agree(user, "3")

    assert _revisions(user) == "7 días laborables"

    user.find(kind=ui.button, content="Poner en preparación").click()

    assert (_revisions(user), _agreed(user)) == ("7 días laborables", "7")
    assert "readonly" not in _field(user, REVISION_LABEL).props
    _agree(user, "3")
    assert _revisions(user) == "3 días laborables"


async def test_a_window_left_behind_cannot_agree_revision_days_once_the_job_has_its_pdf(
    user: User,
    create_user: Callable[[], User],
    data_dir: Path,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """RF-20, RF-40: CA-16 of E6-H2, generated in the first window with the 10 days calculated."""
    # Before the start date of the job.
    set_clock(monkeypatch, datetime(2027, 2, 1, 11, 0, tzinfo=UTC))
    other = await _open_in_two_windows(user, create_user, data_dir, reference_job())
    user.find(kind=ui.button, content="Generar contrato").click()
    assert composed.contract.quote_summary.revision_days == 10

    _agree(other, "7")

    await other.should_see("PDF generado el 01/02/2027")
    assert (_revisions(other), "readonly" in _field(other, REVISION_LABEL).props) == ("10 días laborables", True)
    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (stored.agreed_revision_days, stored.revision_days()) == (None, 10)


async def test_a_change_of_project_in_a_window_left_behind_keeps_the_agreed_revision_days(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-20, RNF-7, ADR-0016: both changes are there when the job is opened again."""
    other = await _open_in_two_windows(user, create_user, data_dir, _job())
    _agree(user, "7")
    assert _agreed(other) == ""
    [project] = other.find(kind=ui.input, content="Proyecto").elements

    project.value = "Reforma de baño y aseo"
    UserInteraction(other, {project}, None).trigger("blur")

    await user.open("/encargo/20260031")
    assert (_revisions(user), _agreed(user)) == ("7 días laborables", "7")
    [project] = user.find(kind=ui.input, content="Proyecto").elements
    assert project.value == "Reforma de baño y aseo"
