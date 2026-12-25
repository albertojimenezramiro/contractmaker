"""The work orders of a deliverable: DeliverableEstimate, EstimateLineRow and WorkOrderPicker (docs/interfaz.md,
ADR-0017)."""

import json
import re
from collections.abc import Callable, Iterable
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.configuration.loader import load_configuration
from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.formats import InvalidRateError
from contractmaker.domain.job import Deliverable, Job, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import AMOUNT_CLASSES, Amount, ConfirmDialog, EmptyState, HoursField, Notice, RateField
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.estimate import (
    NO_WORK_ORDERS,
    RATE_TOO_BIG,
    DeliverableEstimate,
    EstimateLineRow,
    WorkOrderPicker,
)
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_list import JobList
from contractmaker.ui.job_saver import CHANGE_NOT_SAVED, JobSaver
from tests.reference_jobs import DESIGNER, reference_job
from tests.ui.conftest import change_the_rate
from tests.ui.estimate_steps import (
    add_deliverable,
    add_work_order,
    field_of,
    press_rush_mark,
    rates_of,
    rows,
    texts,
    total,
    write_hours,
    write_rate,
)

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
HEADER = ["Código", "Descripción", "Horas", "Tarifa", "Importe"]
# The hours of the "Perspectiva baño 4K" of the contract 20240024 (CA-7 of E2-H1).
BATHROOM_4K = {
    "140-100": "0.5",
    "140-102": "0.3",
    "140-103": "0.2",
    "140-104": "0.5",
    "140-105": "0.4",
    "140-108": "0.2",
    "140-109": "0.2",
    "140-110": "8",
    "140-111": "0.5",
}


def _interior() -> DeliverableType:
    return next(
        each
        for each in load_configuration(None, SAMPLE_DIR).catalog.deliverable_types
        if each.short_name == "Perspectiva peatonal interior"
    )


def _work_order(code: str) -> WorkOrder:
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories
    return next(order for category in categories for order in category.work_orders if order.code == code)


def _job(hours: dict[str, str]) -> Job:
    """The job 20260031 with an interior perspective of the example catalog, with those hours in its work orders."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(_interior())
    for code, text in hours.items():
        job.set_hours(deliverable, code, Decimal(text))
    return job


async def _open(user: User, job: Job) -> DeliverableEstimate:
    """The estimate of the first deliverable of the job."""
    estimates: list[DeliverableEstimate] = []
    repository = InMemoryJobRepository()
    repository.add(job)
    saver_jobs = OpenJobs(
        repository, lambda: datetime(2026, 12, 21, tzinfo=UTC), lambda _: b"", ContractFolder(Path("unused")), DESIGNER
    )

    @ui.page("/estimate-check")
    def page() -> None:
        saver = JobSaver(saver_jobs, job)
        categories = load_configuration(None, SAMPLE_DIR).catalog.categories
        estimate = DeliverableEstimate(job, job.deliverables[0], saver, categories, on_job_changed=lambda: None)
        estimates.append(estimate)

    await user.open("/estimate-check")
    [estimate] = estimates
    return estimate


def _texts(element: ui.element) -> list[str]:
    return [each.text for each in element.descendants() if isinstance(each, ui.label)]


def _rows(estimate: DeliverableEstimate) -> list[list[str]]:
    """Code, description, hours, rate and amount of each row: the hours are in a field, the rest are texts."""
    rows = []
    for row in estimate.descendants():
        if isinstance(row, EstimateLineRow):
            code, description, amount = _texts(row)
            [hours] = [each.text for each in row.descendants() if isinstance(each, HoursField)]
            [rate] = [each.text for each in row.descendants() if isinstance(each, RateField)]
            rows.append([code, description, hours, rate, amount])
    return rows


async def test_each_work_order_shows_its_code_description_hours_rate_and_amount(user: User) -> None:
    """RF-21, RF-35, RNF-10: CA-7, the 140-110 "Render – Renderizado" shows 8 hours at 7,00 €/h and 56,00 €."""
    estimate = await _open(user, _job(BATHROOM_4K))

    rows = {row[0]: row for row in _rows(estimate)}
    assert rows["140-110"] == ["140-110", "Render – Renderizado", "8", "7,00", "56,00 €"]
    assert rows["140-102"][2] == "0,3"
    assert rows["140-102"][4] == "6,60 €"


async def test_the_deliverable_shows_the_sum_of_its_work_orders(user: User) -> None:
    """RF-21, RF-35: CA-7, the interior perspective with those hours shows 117,60 €."""
    estimate = await _open(user, _job(BATHROOM_4K))

    await user.should_see("117,60 €")
    assert _texts(estimate)[-1] == "117,60 €"


async def test_the_work_orders_are_shown_in_the_order_of_the_deliverable_under_a_header(user: User) -> None:
    """RF-21, RF-41: CA-1, the 140-100 to the 140-111 in the order of the catalog, without hours and each at 0,00 €."""
    estimate = await _open(user, _job({}))

    texts = _texts(estimate)
    assert texts[:5] == HEADER
    rows = _rows(estimate)
    assert [row[0] for row in rows] == [f"140-{number}" for number in range(100, 112)]
    assert rows[0][:2] == ["140-100", "Render - Dirección creativa"]
    assert all(row[2] == "" and row[4] == "0,00 €" for row in rows)
    assert texts[-1] == "0,00 €"


async def test_a_deliverable_without_work_orders_says_so_and_is_at_zero(user: User) -> None:
    """RF-21, RF-35, RNF-10: a deliverable saved before the work orders says it has none, and its amount is 0,00 €."""
    estimate = await _open(
        user,
        Job(
            ContractNumber(2026, 31),
            deliverables=[Deliverable("Perspectiva peatonal interior", "Perspectiva interior.")],
        ),
    )

    await user.should_see(NO_WORK_ORDERS)
    assert NO_WORK_ORDERS == "Este entregable no tiene órdenes de trabajo."
    assert len([each for each in estimate.descendants() if isinstance(each, EmptyState)]) == 1
    assert not _rows(estimate)
    assert _texts(estimate)[-1] == "0,00 €"


async def test_only_the_hours_and_the_rates_can_be_written_and_never_an_amount(user: User) -> None:
    """RF-14, RF-16, RF-35: the only fields of the estimate are the 12 of the hours and the 12 of the rates; the amounts
    are texts."""
    estimate = await _open(user, _job(BATHROOM_4K))

    fields = [each for each in estimate.descendants() if isinstance(each, ui.input | ui.number | ui.textarea)]
    assert len(fields) == 24
    assert [each.props["label"] for each in fields] == ["Horas", "Tarifa"] * 12
    assert len([each for each in estimate.descendants() if isinstance(each, HoursField)]) == 12


async def test_the_amounts_are_aligned_to_the_right_with_figures_of_the_same_width(user: User) -> None:
    """RNF-10: the amount of each work order and that of the deliverable are an Amount, the deliverable's in bold."""
    estimate = await _open(user, _job(BATHROOM_4K))

    amounts = [each for each in estimate.descendants() if isinstance(each, Amount)]
    assert len(amounts) == 13
    assert all(set(AMOUNT_CLASSES.split()) <= set(each.classes) for each in amounts)
    assert "font-bold" in amounts[-1].classes


async def test_refreshing_a_grid_that_is_up_to_date_does_not_draw_it_again(user: User) -> None:
    """RF-41, RF-21: only a change in the work orders, or in their order, draws the rows again, so that nothing under
    the pointer or the keyboard is lost."""
    estimate = await _open(user, _job(BATHROOM_4K))
    before = [row for row in estimate.descendants() if isinstance(row, EstimateLineRow)]

    estimate.refresh()

    assert [row for row in estimate.descendants() if isinstance(row, EstimateLineRow)] == before


async def test_the_headers_of_the_numbers_are_aligned_to_the_right_like_their_values(user: User) -> None:
    """RNF-10, docs/interfaz.md §5: the text to the left, the hours, the rates and the amounts to the right."""
    estimate = await _open(user, _job(BATHROOM_4K))

    headers = {each.text: each for each in estimate.descendants() if isinstance(each, ui.label) and each.text in HEADER}
    assert [name for name, header in headers.items() if "text-right" in header.classes] == [
        "Horas",
        "Tarifa",
        "Importe",
    ]


async def _open_picker(user: User, taken: Iterable[str] = ()) -> tuple[WorkOrderPicker, list[WorkOrder]]:
    """A picker of the sample catalog, with those work orders already taken, and the list of what it adds."""
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories
    pickers: list[WorkOrderPicker] = []
    added: list[WorkOrder] = []

    @ui.page("/picker-check")
    def page() -> None:
        pickers.append(WorkOrderPicker(categories, on_add=added.append, taken=taken))

    await user.open("/picker-check")
    [picker] = pickers
    return picker, added


def _select(picker: WorkOrderPicker) -> ui.select:
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    return select


def _button(picker: WorkOrderPicker) -> ui.button:
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    return button


def _disabled(picker: WorkOrderPicker) -> list[str]:
    """The labels of the options that Quasar does not let choose: the positions written in the "option-disable" prop."""
    select = _select(picker)
    match = re.search(r"\[[^\]]*\]", select.props[":option-disable"])
    assert match
    labels = list(select.options.values())
    return [labels[position] for position in json.loads(match.group())]


async def test_the_picker_offers_the_29_work_orders_under_their_7_categories(user: User) -> None:
    """RF-14, RF-32: CA-4, a header for each category followed by its work orders, each with code, description and rate,
    in the order of the catalog."""
    picker, _ = await _open_picker(user)

    labels = list(_select(picker).options.values())
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories
    assert len(labels) == 36
    assert [label for label in labels if re.match(r"\d{3} · ", label)] == [
        f"{category.code} · {category.name}" for category in categories
    ]
    assert labels[0] == "100 · Misc"
    assert labels[1] == "100-100 · Misc – Costes fijos de negocio · 0,00 €/h"
    assert labels[labels.index("140 · Imagen estática, render") + 11] == "140-110 · Render – Renderizado · 7,00 €/h"
    assert labels[-1].startswith("160-101 · ")


async def test_the_headers_and_the_work_orders_already_there_cannot_be_chosen(user: User) -> None:
    """RF-14: CA-5 and CA-6, the 7 categories and the work orders of the deliverable are the disabled options."""
    picker, _ = await _open_picker(user, taken=["140-110"])

    disabled = _disabled(picker)
    assert len(disabled) == 8
    assert "140 · Imagen estática, render" in disabled
    assert "140-110 · Render – Renderizado · 7,00 €/h" in disabled

    picker.set_taken([])

    assert len(_disabled(picker)) == 7


async def test_the_button_needs_a_work_order_chosen_and_choosing_adds_nothing(user: User) -> None:
    """RF-14, ADR-0017: the button is disabled with nothing chosen or a header, and choosing does not add."""
    picker, added = await _open_picker(user, taken=["140-110"])
    assert not _button(picker).enabled

    picker.choose("140")
    assert not _button(picker).enabled

    picker.choose("140-110")
    assert not _button(picker).enabled

    picker.choose("150-102")
    assert _button(picker).enabled
    assert not added


async def test_adding_gives_the_chosen_work_order_and_empties_the_choice(user: User) -> None:
    """RF-14: the button calls with the WorkOrder of the catalog, and nothing stays chosen."""
    picker, added = await _open_picker(user)
    picker.choose("150-102")

    UserInteraction(user, {_button(picker)}, None).click()

    assert [(order.code, order.rate) for order in added] == [("150-102", Decimal("22.00"))]
    assert _select(picker).value is None
    assert not _button(picker).enabled


async def test_a_chosen_work_order_that_is_taken_meanwhile_is_left_unchosen(user: User) -> None:
    """RF-14: what was chosen is added from elsewhere, so it can no longer be chosen nor added."""
    picker, _ = await _open_picker(user)
    picker.choose("150-102")

    picker.set_taken(["150-102"])

    assert _select(picker).value is None
    assert not _button(picker).enabled


def _row_elements(estimate: DeliverableEstimate) -> dict[str, EstimateLineRow]:
    """The rows by their code, in the order in which they are drawn."""
    return {_texts(row)[0]: row for row in estimate.default_slot.children if isinstance(row, EstimateLineRow)}


async def test_refreshing_after_adding_and_removing_work_orders_keeps_the_other_rows(user: User) -> None:
    """RF-41, RF-14, RNF-7: the row of the added work order goes to its place and that of the removed one goes away;
    the others are the same elements, with what is being written in their fields."""
    job = _job({})
    estimate = await _open(user, job)
    deliverable = job.deliverables[0]
    before = _row_elements(estimate)
    [field] = [each for each in before["140-110"].descendants() if isinstance(each, HoursField)]
    field.text = "3"

    job.add_work_order(deliverable, _work_order("130-102"))
    job.remove_work_order(deliverable, "140-101")
    estimate.refresh()

    after = _row_elements(estimate)
    assert list(after) == ["130-102", "140-100", *(f"140-{number}" for number in range(102, 112))]
    assert all(after[code] is row for code, row in before.items() if code != "140-101")
    assert before["140-101"].is_deleted
    assert field.text == "3"
    assert _texts(estimate)[:5] == HEADER


async def test_the_amount_of_the_deliverable_follows_the_work_orders_of_the_job(user: User) -> None:
    """RF-21, RF-42: with the 140-110 removed, refreshing shows the amount without its 56,00 €."""
    job = _job(BATHROOM_4K)
    estimate = await _open(user, job)

    job.remove_work_order(job.deliverables[0], "140-110")
    estimate.refresh()

    assert _texts(estimate)[-1] == "61,60 €"


@pytest.mark.parametrize(
    ("changes", "expected", "drawn_again"),
    [
        ({"rate": Decimal("9.00")}, ["140-110", "Render – Renderizado", "", "9,00", "0,00 €"], False),
        ({"description": "Otra"}, ["140-110", "Otra", "", "7,00", "0,00 €"], True),
    ],
    ids=["only the rate", "only the description"],
)
async def test_a_work_order_with_another_rate_or_description_shows_what_is_new(
    user: User, changes: dict[str, Any], expected: list[str], drawn_again: bool
) -> None:
    """RF-39, RF-21, RF-16: removed and added again from another catalog, the row shows what is new. Another description
    draws the row again; another rate goes to its field."""
    job = _job({})
    estimate = await _open(user, job)
    deliverable = job.deliverables[0]
    row = _row_elements(estimate)["140-110"]

    job.remove_work_order(deliverable, "140-110")
    job.add_work_order(deliverable, replace(_work_order("140-110"), **changes))
    estimate.refresh()

    assert {shown[0]: shown for shown in _rows(estimate)}["140-110"] == expected
    assert (_row_elements(estimate)["140-110"] is not row) is drawn_again


async def test_the_header_and_the_empty_state_follow_the_work_orders(user: User) -> None:
    """RF-42, RNF-10: without work orders there is no header and it says so; adding one brings the header back."""
    job = _job({})
    estimate = await _open(user, job)
    deliverable = job.deliverables[0]
    for line in deliverable.estimate_lines:
        job.remove_work_order(deliverable, line.work_order.code)

    estimate.refresh()

    await user.should_see(NO_WORK_ORDERS)
    await user.should_not_see("Descripción")

    job.add_work_order(deliverable, _work_order("130-102"))
    estimate.refresh()

    await user.should_see("Descripción")
    await user.should_not_see(NO_WORK_ORDERS)


def _remove_button(row: EstimateLineRow) -> ui.button:
    [button] = [each for each in row.descendants() if isinstance(each, ui.button)]
    return button


async def test_each_work_order_has_a_secondary_button_that_removes_it(user: User) -> None:
    """RF-42, RNF-2: every row has its "Quitar", secondary, under no header."""
    estimate = await _open(user, _job(BATHROOM_4K))

    buttons = [_remove_button(row) for row in _row_elements(estimate).values()]
    assert len(buttons) == 12
    assert all(button.text == "Quitar" and button.props["flat"] for button in buttons)
    assert _texts(estimate)[:5] == HEADER


async def test_removing_takes_that_work_order_off_the_deliverable_and_the_grid(user: User) -> None:
    """RF-42, RF-21: pressing the "Quitar" of the 140-110 removes it from the job, its row goes and the amount of the
    deliverable goes down its 56,00 €; the other rows are the same elements."""
    job = _job(BATHROOM_4K)
    estimate = await _open(user, job)
    before = _row_elements(estimate)

    UserInteraction(user, {_remove_button(before["140-110"])}, None).click()

    assert "140-110" not in [line.work_order.code for line in job.deliverables[0].estimate_lines]
    after = _row_elements(estimate)
    assert list(after) == [code for code in before if code != "140-110"]
    assert all(after[code] is before[code] for code in after)
    assert _texts(estimate)[-1] == "61,60 €"


def _store(data_dir: Path, *jobs: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    for job in jobs:
        repository.add(job)
    repository.close()


def _stored(data_dir: Path, number: int = 31) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, number))
    repository.close()
    return job


def _stored_rates(data_dir: Path, code: str) -> list[Decimal]:
    lines = [line for each in _stored(data_dir).deliverables for line in each.estimate_lines]
    return [line.work_order.rate for line in lines if line.work_order.code == code]


async def _open_reference(user: User, data_dir: Path, *, rate: str | None = None) -> None:
    """The page of the reference job, the 20260031, with the 140-100 at that rate if one is given."""
    job = reference_job()
    if rate is not None:
        job.set_rate("140-100", Decimal(rate))
    _store(data_dir, job)
    await user.open("/encargo/20260031")


def _job_figures(user: User) -> list[str]:
    [block] = user.find(JobAmounts).elements
    return texts(block)


def _figure(user: User, name: str) -> str:
    shown = _job_figures(user)
    return shown[shown.index(name) + 1]


def _deadlines(user: User) -> list[str]:
    [block] = user.find(JobDeadlines).elements
    return texts(block)


def _deliverable_amounts(user: User) -> list[str]:
    return [texts(each)[-1] for each in _estimates(user)]


def _estimates(user: User) -> list[DeliverableEstimate]:
    return sorted(user.find(DeliverableEstimate).elements, key=lambda each: each.id)


def _count_saves(monkeypatch: pytest.MonkeyPatch) -> list[Job]:
    saved: list[Job] = []
    original = SqliteJobRepository.save

    def save(repository: SqliteJobRepository, job: Job) -> None:
        original(repository, job)
        saved.append(job)

    monkeypatch.setattr(SqliteJobRepository, "save", save)
    return saved


async def test_a_rate_changes_in_every_deliverable_and_in_the_price_of_the_job(user: User, data_dir: Path) -> None:
    """RF-16, RF-35, RNF-7: CA-1, at 30 in one deliverable, the three take it, with the same hours and deadlines, and
    the list shows the new total."""
    await _open_reference(user, data_dir)
    deadlines = _deadlines(user)

    write_rate(user, 1, "140-100", "30")

    assert rates_of(user, "140-100") == ["30,00 €/h"] * 3
    assert _deliverable_amounts(user) == ["167,40 €", "121,60 €", "95,00 €"]
    assert _figure(user, "Subtotal") == "384,00 €"
    assert total(user) == "464,64 €"
    assert (_figure(user, "Anticipo (50 %)"), _figure(user, "Último pago")) == ("232,32 €", "232,32 €")
    assert _deadlines(user) == deadlines
    assert _stored_rates(data_dir, "140-100") == [Decimal(30)] * 3
    await user.open("/")
    [job_list] = user.find(JobList).elements
    [table] = [each for each in job_list if isinstance(each, ui.table)]
    assert [row["total"] for row in table.rows] == ["464,64 €"]


async def test_another_job_and_a_new_one_keep_the_rate_of_the_catalog(user: User, data_dir: Path) -> None:
    """RF-16, RF-39: CA-2."""
    other = Job(ContractNumber(2026, 32))
    other.set_hours(other.add_deliverable(_interior()), "140-100", Decimal(1))
    _store(data_dir, reference_job(), other)
    await user.open("/encargo/20260031")

    write_rate(user, 0, "140-100", "30")

    await user.open("/encargo/20260032")
    assert (rates_of(user, "140-100"), total(user)) == (["22,00 €/h"], "26,62 €")
    add_deliverable(user, "Perspectiva peatonal interior")
    assert rates_of(user, "140-100") == ["22,00 €/h"] * 2
    _store(data_dir, Job(ContractNumber(2026, 33)))
    await user.open("/encargo/20260033")
    add_deliverable(user, "Perspectiva peatonal interior")
    assert rates_of(user, "140-100") == ["22,00 €/h"]


@pytest.mark.parametrize(
    ("text", "shown", "subtotal", "expected_total"),
    [("22,50", "22,50 €/h", "371,25 €", "449,21 €"), ("0", "0,00 €/h", "333,00 €", "402,93 €")],
)
async def test_a_rate_takes_two_decimals_and_can_be_zero(
    user: User, data_dir: Path, text: str, shown: str, subtotal: str, expected_total: str
) -> None:
    """RF-16, RNF-10: CA-6 and CA-7."""
    await _open_reference(user, data_dir)
    deadlines = _deadlines(user)

    write_rate(user, 0, "140-100", text)

    assert rates_of(user, "140-100") == [shown] * 3
    assert (_figure(user, "Subtotal"), total(user)) == (subtotal, expected_total)
    assert _deadlines(user) == deadlines


async def test_the_surcharge_of_a_rush_job_comes_from_the_new_amounts(user: User, data_dir: Path) -> None:
    """RF-37, RF-16: CA-12."""
    await _open_reference(user, data_dir)
    press_rush_mark(user)

    write_rate(user, 0, "140-100", "30")

    assert (_figure(user, "Recargo por urgencia (50 %)"), total(user)) == ("192,00 €", "696,96 €")


async def test_leaving_a_rate_as_it_was_saves_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-16, RNF-7, ADR-0016: also written another way, "22"."""
    await _open_reference(user, data_dir)
    saved = _count_saves(monkeypatch)

    write_rate(user, 0, "140-100", "22,00")
    write_rate(user, 0, "140-100", "22")

    assert saved == []
    assert rates_of(user, "140-100") == ["22,00 €/h"] * 3


async def test_changing_a_rate_keeps_what_is_written_and_not_taken(user: User, data_dir: Path) -> None:
    """RF-16, RNF-7: the hours with an error keep their text and their error, and their order shows the amount of the
    hour the job has."""
    await _open_reference(user, data_dir)
    write_hours(user, 0, "140-100", Decimal("0.333"))
    hours = field_of(rows(user, 0)["140-100"], HoursField)
    error = hours.error

    write_rate(user, 1, "140-100", "30")

    assert error is not None
    assert (hours.value, hours.error) == ("0,333", error)
    assert texts(rows(user, 0)["140-100"])[-1] == "30,00 €"


async def test_a_rate_that_cannot_be_saved_is_told_and_stays_in_its_field(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, RF-16."""
    await _open_reference(user, data_dir)

    def save(repository: SqliteJobRepository, job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "save", save)

    write_rate(user, 0, "140-100", "30")

    await user.should_see(CHANGE_NOT_SAVED)
    assert field_of(rows(user, 0)["140-100"], RateField).value == "30,00"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("-1", str(InvalidRateError())),
        ("22,505", str(InvalidRateError())),
        ("abc", str(InvalidRateError())),
        ("22.5", str(InvalidRateError())),
        ("", str(InvalidRateError())),
        ("1" + "0" * 27, RATE_TOO_BIG),
    ],
)
async def test_a_rate_that_is_not_valid_is_told_in_its_field_and_not_taken(
    user: User, data_dir: Path, text: str, message: str
) -> None:
    """RF-16, RF-37, RNF-10: CA-8; the field keeps what was written and the job, the rate it had."""
    await _open_reference(user, data_dir, rate="30")

    write_rate(user, 0, "140-100", text)

    field = field_of(rows(user, 0)["140-100"], RateField)
    assert (field.value, field.error) == (text, message)
    assert _stored_rates(data_dir, "140-100") == [Decimal(30)] * 3
    assert total(user) == "464,64 €"

    write_rate(user, 0, "140-100", "30")
    assert field.error is None


@pytest.fixture
def dearer_rate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer after they have changed the rate of the 140-100 from 22 to 25 €/h. Ask for it before
    `user`: the tool reads the catalog when it starts."""
    directory = tmp_path / "config"
    directory.mkdir()
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(directory))
    change_the_rate(directory, "140-100", "22.00", "25.00")


def _press(user: User, button: ui.element) -> None:
    UserInteraction(user, {button}, None).click()


def _remove_work_order(user: User, deliverable: int, code: str) -> None:
    _press(user, _remove_button(rows(user, deliverable)[code]))


async def _remove_first_deliverable(user: User) -> None:
    """Press the "Quitar" of the first deliverable and confirm it: it has hours."""
    [shown] = user.find(DeliverableList).elements
    of_rows = {each for row in shown.descendants() if isinstance(row, EstimateLineRow) for each in row.descendants()}
    buttons = [
        each
        for each in shown.descendants()
        if isinstance(each, ui.button) and each.text == "Quitar" and each not in of_rows
    ]
    _press(user, buttons[0])
    await user.should_see(kind=ConfirmDialog)
    [dialog] = user.find(ConfirmDialog).elements
    [confirm] = [each for each in dialog._dialog.descendants() if isinstance(each, ui.button) and each.text == "Quitar"]
    _press(user, confirm)
    await user.should_not_see(kind=ConfirmDialog)


async def test_a_rate_changed_in_the_catalog_does_not_undo_the_agreed_one(
    dearer_rate: None, user: User, data_dir: Path
) -> None:
    """RF-39, RF-16: CA-3, with the tool started on a catalog at 25 €/h, the job keeps its 30 €/h."""
    await _open_reference(user, data_dir, rate="30")

    assert rates_of(user, "140-100") == ["30,00 €/h"] * 3
    assert total(user) == "464,64 €"


async def test_what_is_added_later_takes_the_agreed_rate(user: User, data_dir: Path) -> None:
    """RF-39, RF-16: CA-4, the work order removed and added again, and a deliverable that has it among its usual ones."""
    await _open_reference(user, data_dir, rate="30")

    _remove_work_order(user, 1, "140-100")
    add_work_order(user, 1, "140-100")
    add_deliverable(user, "Perspectiva peatonal interior")

    assert rates_of(user, "140-100") == ["30,00 €/h"] * 4
    assert _stored_rates(data_dir, "140-100") == [Decimal(30)] * 4


async def test_the_agreed_rate_of_a_work_order_gone_with_its_deliverable_is_forgotten(
    user: User, data_dir: Path
) -> None:
    """RF-39, RF-42: CA-5, the 150-102, only in the first deliverable, comes back at 22 €/h without any notice."""
    job = reference_job()
    job.set_rate("150-102", Decimal(30))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    assert rates_of(user, "150-102") == ["30,00 €/h"]

    await _remove_first_deliverable(user)
    add_work_order(user, 0, "150-102")

    assert rates_of(user, "150-102") == ["22,00 €/h"]
    assert _stored_rates(data_dir, "150-102") == [Decimal(22)]
    await user.should_not_see(kind=Notice)


async def test_removing_a_work_order_from_every_deliverable_forgets_its_agreed_rate(user: User, data_dir: Path) -> None:
    """RF-39, RF-42: CA-5."""
    await _open_reference(user, data_dir, rate="30")

    for deliverable in range(3):
        _remove_work_order(user, deliverable, "140-100")
    add_work_order(user, 0, "140-100")

    assert rates_of(user, "140-100") == ["22,00 €/h"]


async def test_a_window_left_behind_does_not_bring_the_old_rate_back(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-16, RNF-7, ADR-0016: in the second window, leaving the field of the rate untouched and changing some hours
    keeps the 30 €/h of the first one, and shows it."""
    _store(data_dir, reference_job())
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    with user:
        write_rate(user, 0, "140-100", "30")
    assert rates_of(other, "140-100") == ["22,00 €/h"] * 3

    with other:
        field = field_of(rows(other, 1)["140-100"], RateField)
        UserInteraction(other, {field}, None).trigger("blur")
        write_hours(other, 2, "140-100", Decimal("0.3"))

    assert rates_of(other, "140-100") == ["30,00 €/h"] * 3
    assert _stored_rates(data_dir, "140-100") == [Decimal(30)] * 3
