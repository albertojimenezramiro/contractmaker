"""Generating again the contract of a job put back "en preparación" (E5-H1).

Every test generates the first contract from the page, puts the job back from the page and generates again. Then it
checks what reaches what composes the PDF and, with it, the text of the HTML, the files of the output directory and the
list of jobs.
"""

from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.estimate import EstimateLineRow
from contractmaker.ui.job_list import JobList
from tests.reference_jobs import reference_job
from tests.ui.conftest import Composed, set_clock

FILE_NAME = "20260031 - Interiorismos García.pdf"
REOPEN = "Poner en preparación"
GENERATE = "Generar contrato"
# Noon in Spain of the day of the first contract and of the day of the corrected one.
FIRST_DAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)
LATER_DAY = datetime(2027, 2, 4, 11, 0, tzinfo=UTC)


def _store(data_dir: Path, job: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    repository.add(job)
    repository.close()


def _stored(data_dir: Path) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return job


def _press(user: User, text: str) -> None:
    user.find(kind=ui.button, content=text).click()


def _write(user: User, field: ui.input, text: str) -> None:
    """Write in the field and leave it."""
    field.value = text
    UserInteraction(user, {field}, None).trigger("blur")


async def _generate_and_reopen(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, job: Job | None = None
) -> None:
    """The job with its contract of the first day, put back "en preparación"; the clock is left on the later day."""
    set_clock(monkeypatch, FIRST_DAY)
    _store(data_dir, job or reference_job())
    await user.open("/encargo/20260031")
    _press(user, GENERATE)
    _press(user, REOPEN)
    set_clock(monkeypatch, LATER_DAY)


def _hours_of(user: User, code: str) -> list[ui.input]:
    """The fields of hours of that work order, one per deliverable that has it, from top to bottom."""
    rows = sorted(user.find(EstimateLineRow).elements, key=lambda each: each.id)
    return [
        field
        for row in rows
        if any(isinstance(each, ui.label) and each.text == code for each in row.descendants())
        for field in row.descendants()
        if isinstance(field, ui.input)
    ]


async def _list_row(user: User) -> dict[str, object]:
    await user.open("/")
    [job_list] = user.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    [row] = table.rows
    return row


async def test_the_new_contract_has_what_was_corrected_and_the_date_of_the_day(
    user: User, data_dir: Path, output_dir: Path, composed: Composed, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-31, RF-29, RF-40: CA-6, two more hours of the 140-110 of the second deliverable, generated three days
    later."""
    await _generate_and_reopen(user, data_dir, monkeypatch)
    first_pdf = (output_dir / FILE_NAME).read_bytes()
    composed.forget()

    second = _hours_of(user, "140-110")[1]
    assert second.value == "8"
    _write(user, second, "10")
    _press(user, GENERATE)

    quote = composed.contract.quote_summary
    assert (quote.total, quote.deposit, quote.final_payment) == (
        Decimal("465.12"),
        Decimal("232.56"),
        Decimal("232.56"),
    )
    assert composed.contract.contract_date == date(2027, 2, 4)
    for text in ("465,12 €", "232,56 €", "Fecha: 04/02/2027", "validez hasta la fecha 06/03/2027"):
        assert text in composed.text
    assert "448,18 €" not in composed.text
    assert (output_dir / FILE_NAME).read_bytes() != first_pdf
    assert {each.text for each in user.find(ui.button).elements} == {REOPEN}
    assert all(field.props.get("readonly") for field in user.find(ui.input).elements)
    row = await _list_row(user)
    assert (row["status"], row["last_pdf"]) == ("PDF generado", "04/02/2027")


async def test_a_contract_can_be_generated_again_without_changing_anything(
    user: User, data_dir: Path, composed: Composed, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-31, RF-29, RF-40: CA-7, the same total with the date and the validity of the new day."""
    await _generate_and_reopen(user, data_dir, monkeypatch)
    composed.forget()

    _press(user, GENERATE)

    assert composed.contract.quote_summary.total == Decimal("448.18")
    for text in ("448,18 €", "Fecha: 04/02/2027", "validez hasta la fecha 06/03/2027"):
        assert text in composed.text
    stored = _stored(data_dir)
    assert (stored.status, stored.last_pdf_date) == (JobStatus.PDF_GENERATED, date(2027, 2, 4))
