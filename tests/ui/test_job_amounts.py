"""The amounts of a job: subtotal, VAT, total, deposit and final payment."""

from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.job_amounts import JobAmounts
from tests.reference_jobs import WORK_ORDERS, job_20230023, job_20240024

LABELS = ("Subtotal", "IVA (21 %)", "Total", "Anticipo (50 %)", "Último pago")


def _job_with_half_cents() -> Job:
    """The job 20260031 with 4,5 h of the 140-100 and 0,5 h of the 140-110: a subtotal of 102,50 €."""
    hours = {"140-100": "4.5", "140-110": "0.5"}
    job = Job(ContractNumber(2026, 31))
    work_orders = tuple(WORK_ORDERS[code] for code in hours)
    deliverable = job.add_deliverable(DeliverableType("Perspectiva", "...", work_orders))
    for code, text in hours.items():
        job.set_hours(deliverable, code, Decimal(text))
    return job


def _job_without_hours() -> Job:
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "...", (WORK_ORDERS["140-100"],)))
    return job


async def _open(user: User, job: Job) -> None:
    """The amounts of the job on their own page."""

    @ui.page("/job-amounts-check")
    def page() -> None:
        JobAmounts(job)

    await user.open("/job-amounts-check")


def _shown(user: User) -> list[str]:
    """The texts of the block of amounts, in the order they are drawn."""
    [block] = user.find(JobAmounts).elements
    return [each.text for each in block.descendants() if isinstance(each, ui.label)]


def _expected(*amounts: str) -> list[str]:
    return ["Importes del encargo", *(text for pair in zip(LABELS, amounts, strict=True) for text in pair)]


@pytest.mark.parametrize(
    ("job", "amounts"),
    [
        (job_20240024(), ("370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €")),
        (job_20230023(), ("455,70 €", "95,70 €", "551,40 €", "275,70 €", "275,70 €")),
        (_job_with_half_cents(), ("102,50 €", "21,53 €", "124,03 €", "62,02 €", "62,01 €")),
        (_job_without_hours(), ("0,00 €",) * 5),
    ],
    ids=["contract 20240024", "contract 20230023", "half a cent", "no hours"],
)
async def test_the_amounts_of_a_job_are_shown(user: User, job: Job, amounts: tuple[str, ...]) -> None:
    """RF-17, RF-21, RNF-3, RNF-10: CA-1, CA-2, CA-3 and CA-6 of E2-H3, without generating the PDF."""
    await _open(user, job)

    assert _shown(user) == _expected(*amounts)


async def test_only_the_total_is_in_bold(user: User) -> None:
    """RF-21: the total of the job stands out from the other amounts."""
    await _open(user, job_20240024())

    [block] = user.find(JobAmounts).elements
    bold = [each for each in block.descendants() if "font-bold" in each.classes]
    assert [label.text for each in bold for label in each.descendants() if isinstance(label, ui.label)] == ["448,18 €"]


async def test_the_amounts_of_a_job_can_only_be_read_in_its_page(user: User, data_dir: Path) -> None:
    """RF-35, RF-17: CA-8 of E2-H3, the page of the job has its amounts and no field to write any of them in."""
    repository = SqliteJobRepository(data_dir)
    repository.add(job_20240024())
    repository.close()

    await user.open("/encargo/20260031")

    assert _shown(user) == _expected("370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €")
    [block] = user.find(JobAmounts).elements
    assert not [each for each in block.descendants() if isinstance(each, ui.input | ui.number | ui.select)]
