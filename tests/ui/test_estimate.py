"""The work orders of a deliverable, as a grid: DeliverableEstimate and EstimateLineRow (docs/interfaz.md, ADR-0017)."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from nicegui import ui
from nicegui.testing import User

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, Job
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.ui.base import AMOUNT_CLASSES, Amount, EmptyState, HoursField
from contractmaker.ui.estimate import NO_WORK_ORDERS, DeliverableEstimate, EstimateLineRow
from contractmaker.ui.job_saver import JobSaver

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
    saver_jobs = OpenJobs(repository, clock=lambda: datetime(2026, 12, 21, tzinfo=UTC))

    @ui.page("/estimate-check")
    def page() -> None:
        saver = JobSaver(saver_jobs, job)
        estimates.append(DeliverableEstimate(job, job.deliverables[0], saver, on_removed=lambda: None))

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
            code, description, rate, amount = _texts(row)
            [hours] = [each.text for each in row.descendants() if isinstance(each, HoursField)]
            rows.append([code, description, hours, rate, amount])
    return rows


async def test_each_work_order_shows_its_code_description_hours_rate_and_amount(user: User) -> None:
    """RF-21, RF-35, RNF-10: CA-7, the 140-110 "Render – Renderizado" shows 8 hours at 7,00 €/h and 56,00 €."""
    estimate = await _open(user, _job(BATHROOM_4K))

    rows = {row[0]: row for row in _rows(estimate)}
    assert rows["140-110"] == ["140-110", "Render – Renderizado", "8", "7,00 €/h", "56,00 €"]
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


async def test_only_the_hours_can_be_written_and_never_an_amount_or_a_rate(user: User) -> None:
    """RF-14, RF-35: CA-10, the only fields of the estimate are the 12 of the hours; the amounts and the rates are texts."""
    estimate = await _open(user, _job(BATHROOM_4K))

    fields = [each for each in estimate.descendants() if isinstance(each, ui.input | ui.number | ui.textarea)]
    assert len(fields) == 12
    assert {each.props["label"] for each in fields} == {"Horas"}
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
