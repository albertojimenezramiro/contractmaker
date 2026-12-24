"""The journey that ends epic E5: a generated job is corrected, generated again and left alone by the catalog.

The tool only reads the catalog when it starts, so the journey starts it twice, on the same directories: the second time
with the catalog of the designer, after they have changed a rate. That is why it does not use the `user` fixture.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User, user_simulation
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.estimate import EstimateLineRow
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.required_document_list import RequiredDocumentList
from tests.reference_jobs import job_20240024
from tests.ui.conftest import Composed, set_clock
from tests.ui.estimate_steps import add_deliverable, add_work_order, rows, texts, write_hours

ROOT = Path(__file__).resolve().parents[2]
INTERIOR = "Perspectiva peatonal interior"
# Noon in Spain of the day of the first contract and of the day of the corrected one.
FIRST_DAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)
LATER_DAY = datetime(2027, 2, 4, 11, 0, tzinfo=UTC)
REOPEN = "Poner en preparación"
GENERATE = "Generar contrato"


@asynccontextmanager
async def _started_tool(caplog: pytest.LogCaptureFixture) -> AsyncGenerator[User]:
    """The tool started on the directories of the test, with its page open in no job yet. It is stopped on leaving, and
    fails the test if it has logged an error, as the `user` fixture does."""
    async with user_simulation(main_file=ROOT / "main.py") as user:
        user.http_client.base_url = "http://localhost"
        yield user
    assert [each for each in caplog.get_records("call") if each.levelname == "ERROR"] == []


def _change_the_rate(directory: Path, code: str, old: str, new: str) -> None:
    """Leave in the directory the sample catalog with another rate for that work order."""
    text = (ROOT / "config-sample" / "catalogos.toml").read_text(encoding="utf-8")
    block = text.index(f'codigo = "{code}"')
    rate = text.index(f"tarifa = {old}", block)
    text = text[:rate] + f"tarifa = {new}" + text[rate + len(f"tarifa = {old}") :]
    (directory / "catalogos.toml").write_text(text, encoding="utf-8")


def _press(user: User, text: str) -> None:
    user.find(kind=ui.button, content=text).click()


async def _open_from_the_list(user: User, job: Job) -> None:
    """Go to the home page and press the row of the job."""
    await user.open("/")
    # What the browser sends with the arguments the list asks for: nothing of the event, and only the number of the row.
    user.find(ui.table).trigger("rowClick", [{}, {"contract_number": int(job.contract_number)}])
    await user.should_see(f"Encargo {job.contract_number}")


def _write_an_order(user: User, start_date: str) -> None:
    """From the home page to a job with all that its contract needs, with the hours of the contract 20240024."""
    for label, text in (
        ("Cliente", "Interiorismos García"),
        ("Proyecto", "Reforma para baño estrecho"),
        ("Fecha de comienzo", start_date),
    ):
        [field] = user.find(kind=ui.input, content=label).elements
        field.value = text
    _press(user, "Crear encargo")


def _write_the_estimate(user: User) -> None:
    for position, deliverable in enumerate(job_20240024().deliverables):
        add_deliverable(user, INTERIOR)
        for line in deliverable.estimate_lines:
            code = line.work_order.code
            if code not in rows(user, position):
                add_work_order(user, position, code)
            write_hours(user, position, code, line.hours)
    [documents] = user.find(RequiredDocumentList).elements
    first, second = [each for each in documents.descendants() if isinstance(each, ui.checkbox)][:2]
    for box in (first, second):
        UserInteraction(user, {box}, None).click()


def _rates_of(user: User, code: str) -> list[str]:
    """The rate shown for that work order, one per deliverable that has it."""
    shown = map(texts, user.find(EstimateLineRow).elements)
    return [each[2] for each in shown if each[0] == code]


def _total(user: User) -> str:
    """The total of the job, as its page shows it."""
    [block] = user.find(JobAmounts).elements
    shown = texts(block)
    return shown[shown.index("Total") + 1]


def _stored(data_dir: Path) -> Job:
    """What a tool started again would read: a new repository on the same directory."""
    repository = SqliteJobRepository(data_dir)
    [job] = repository.list_jobs()
    repository.close()
    return job


def _content(job: Job) -> object:
    """Everything a job keeps that the catalog gave it or the designer wrote, to compare two readings of it."""
    return (
        job.client_name,
        job.project_name,
        job.start_date,
        job.status,
        job.last_pdf,
        [(each.short_name, each.description, each.note, each.estimate_lines) for each in job.deliverables],
        job.required_documents,
        job.total(),
    )


async def test_the_designer_corrects_a_quote_and_the_catalog_does_not_change_the_job(
    data_dir: Path,
    output_dir: Path,
    tmp_path: Path,
    composed: Composed,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """N-FUN-3, RF-7, RF-23, RF-31, RF-39, RF-40: the end of E5. A generated job cannot be edited; it is opened from
    the list, put back "en preparación", two hours are changed and it is generated again, replacing its PDF. After a
    rate is changed in the catalog and the tool is started again, the job does not vary."""
    set_clock(monkeypatch, FIRST_DAY)
    async with _started_tool(caplog) as user:
        await user.open("/")
        _write_an_order(user, "05/02/2027")
        await user.should_see("← Encargos")
        _write_the_estimate(user)
        _press(user, GENERATE)

        generated = _stored(data_dir)
        assert (generated.status, generated.total()) == (JobStatus.PDF_GENERATED, Decimal("448.18"))
        [first_pdf] = output_dir.iterdir()
        first_content = first_pdf.read_bytes()

        set_clock(monkeypatch, LATER_DAY)
        await _open_from_the_list(user, generated)
        await user.should_not_see(kind=ui.button, content=GENERATE)
        assert all(each.props.get("readonly") for each in user.find(ui.input).elements)

        _press(user, REOPEN)
        lines = sorted(user.find(EstimateLineRow).elements, key=lambda each: each.id)
        fields = [
            field
            for line in lines
            if texts(line)[0] == "140-110"
            for field in line.descendants()
            if isinstance(field, ui.input)
        ]
        second = fields[1]
        assert second.value == "8"
        second.value = "10"
        UserInteraction(user, {second}, None).trigger("blur")
        composed.forget()
        _press(user, GENERATE)

        [pdf] = output_dir.iterdir()
        assert pdf.name == first_pdf.name
        assert pdf.read_bytes() != first_content
        assert "465,12 €" in composed.text
        corrected = _stored(data_dir)
        assert (corrected.status, corrected.last_pdf_date) == (JobStatus.PDF_GENERATED, date(2027, 2, 4))
        assert corrected.total() == Decimal("465.12")
        rates = _rates_of(user, "140-100")
        assert rates == ["22,00 €/h"] * 3

    own_dir = tmp_path / "config"
    own_dir.mkdir()
    _change_the_rate(own_dir, "140-100", "22.00", "25.00")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))
    pdf_content = pdf.read_bytes()

    async with _started_tool(caplog) as user:
        await _open_from_the_list(user, corrected)

        assert (_rates_of(user, "140-100"), _total(user)) == (rates, "465,12 €")
        _press(user, REOPEN)
        assert (_rates_of(user, "140-100"), _total(user)) == (rates, "465,12 €")

        # The tool has started with the new rate: a job made now takes it.
        await user.open("/")
        _press(user, "Crear encargo")
        await user.should_see("← Encargos")
        add_deliverable(user, INTERIOR)
        assert _rates_of(user, "140-100") == ["25,00 €/h"]

    repository = SqliteJobRepository(data_dir)
    read = repository.get(corrected.contract_number)
    repository.close()
    reopened = _content(corrected)
    assert _content(read) == (*reopened[:3], JobStatus.DRAFT, *reopened[4:])
    assert pdf.read_bytes() == pdf_content
