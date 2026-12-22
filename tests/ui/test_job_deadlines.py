"""The deadlines of a job: its total of hours, its turnaround and its time for revisions."""

from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from tests.reference_jobs import WORK_ORDERS, job_20230023, job_20240024

LABELS = ("Total de horas", "Plazo de realización", "Plazo de cambios")


def _job_without_hours() -> Job:
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "...", (WORK_ORDERS["140-100"],)))
    return job


async def _open(user: User, job: Job) -> None:
    """The deadlines of the job on their own page."""

    @ui.page("/job-deadlines-check")
    def page() -> None:
        JobDeadlines(job)

    await user.open("/job-deadlines-check")


def _shown(user: User) -> list[str]:
    """The texts of the block of deadlines, in the order they are drawn."""
    [block] = user.find(JobDeadlines).elements
    return [each.text for each in block.descendants() if isinstance(each, ui.label)]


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
    """RF-35, RF-18, RF-19: CA-8 of E2-H4, the page of the job has its deadlines, after its amounts, and no field to
    write any of them in."""
    repository = SqliteJobRepository(data_dir)
    repository.add(job_20240024())
    repository.close()

    await user.open("/encargo/20260031")

    assert _shown(user) == _expected("33,2 horas", "5 días laborables", "10 días laborables")
    [block] = user.find(JobDeadlines).elements
    assert not [each for each in block.descendants() if isinstance(each, ui.input | ui.number | ui.select)]
    [amounts] = user.find(JobAmounts).elements
    siblings = amounts.parent_slot.children
    assert siblings.index(block) == siblings.index(amounts) + 1
