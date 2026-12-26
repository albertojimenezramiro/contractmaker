"""The journey that ends epic E3, from the home page to the contract and the job on disk."""

import re
from datetime import UTC, date, datetime
from html import unescape
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker import open_jobs
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.domain import calculation
from contractmaker.domain.contract import Contract
from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import Notice
from contractmaker.ui.required_document_list import RequiredDocumentList
from tests.reference_jobs import job_20240024
from tests.ui.estimate_steps import add_deliverable, add_work_order, rows, write_hours

INTERIOR = "Perspectiva peatonal interior"
NOTES = ("Vista desde la puerta", "Vista de la zona de baño", "Vista del inodoro")
# 01/02/2027 at noon in Spain, the date of the contract.
TODAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)
# The sizes in pixels of the two images of the contract: the logo and the sample signature.
IMAGES = {(755, 200), (360, 120)}
# The table "Presupuesto" of the contract, row by row: the amounts are those of the contract 20240024.
BUDGET = [
    ("Concepto", "Importe"),
    (f"{INTERIOR}. {NOTES[0]}", "159,40 €"),
    (f"{INTERIOR}. {NOTES[1]}", "117,60 €"),
    (f"{INTERIOR}. {NOTES[2]}", "93,40 €"),
    ("Subtotal", "370,40 €"),
    ("IVA (21 %)", "77,78 €"),
    ("Total", "448,18 €"),
    ("Anticipo", "224,09 €"),
    ("Último pago", "224,09 €"),
    ("Plazo de realización", "5 días laborables"),
    ("Plazo de cambios", "10 días laborables"),
]


@pytest.fixture
def htmls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The HTML of each contract composed, which is what its PDF says."""
    seen: list[str] = []
    compose = ContractPdfRenderer.compose

    def spy(renderer: ContractPdfRenderer, contract: Contract) -> str:
        seen.append(compose(renderer, contract))
        return seen[-1]

    monkeypatch.setattr(ContractPdfRenderer, "compose", spy)
    return seen


def _press_generate(user: User) -> None:
    user.find(kind=ui.button, content="Generar contrato").click()


def _notices(user: User) -> list[str]:
    """The texts of the notices in sight."""
    notices = user.find(Notice).elements
    return [each.text for notice in notices for each in notice.descendants() if isinstance(each, ui.label)]


def _plain(html: str) -> str:
    """The text of a piece of HTML, without its tags."""
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", html)).split())


def _budget(html: str) -> list[tuple[str, ...]]:
    """The cells of each row of the only table of the contract."""
    [table] = re.findall(r"<table[^>]*>(.*?)</table>", html, re.DOTALL)
    return [
        tuple(_plain(cell) for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.DOTALL))
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.DOTALL)
    ]


def _assert_no_way_to_write_the_text_nor_to_send(user: User) -> None:
    """The only fields are the data of the job and its revision days, and no button nor link sends or shares the contract."""
    labels = {each.props.get("label") for each in user.find(kind=ui.input).elements}
    assert labels == {
        "Cliente",
        "Proyecto",
        "Fecha de comienzo",
        "Nota",
        "Horas",
        "Tarifa",
        "Plazo de cambios acordado (días laborables)",
    }
    try:
        buttons = {each.text for each in user.find(kind=ui.button).elements}
    except AssertionError:  # None is left in sight.
        buttons = set()
    assert buttons <= {"Quitar", "Añadir entregable", "Añadir orden", "Generar contrato", "Poner en preparación"}
    assert {each.text for each in user.find(kind=ui.link).elements} == {"← Encargos"}


def _check(user: User, position: int) -> None:
    """Press the checkbox of the kind of documentation in that position, counted from 1."""
    [shown] = user.find(RequiredDocumentList).elements
    boxes = [each for each in shown.descendants() if isinstance(each, ui.checkbox)]
    UserInteraction(user, {boxes[position - 1]}, None).click()


def _stored(data_dir: Path) -> Job:
    """What a tool started again would read: a new repository on the same directory."""
    repository = SqliteJobRepository(data_dir)
    [job] = repository.list_jobs()
    repository.close()
    return job


async def test_the_designer_generates_the_signed_contract_of_a_job(
    user: User, data_dir: Path, output_dir: Path, htmls: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-22, RF-23, RF-24, RF-25, RF-26, RF-28, RF-29, RF-30, RF-33, RF-34, RF-36, RF-40: the end of E3, a job that
    lacks something is not generated and the designer is told what; completed, its contract is left in the output
    directory, signed, and the job is left on disk with its PDF."""
    contract_date = calculation.contract_date
    monkeypatch.setattr(open_jobs, "contract_date", lambda _: contract_date(TODAY))
    # The hours of the contract 20240024, from the one source of the tests.
    hours_of_each = [
        {line.work_order.code: line.hours for line in each.estimate_lines} for each in job_20240024().deliverables
    ]
    await user.open("/")
    for label, text in (
        ("Cliente", "Interiorismos García"),
        ("Proyecto", "Reforma para baño estrecho"),
        ("Fecha de comienzo", "05/02/2027"),
    ):
        [field] = user.find(kind=ui.input, content=label).elements
        field.value = text
    user.find("Crear encargo").click()
    await user.should_see("← Encargos")

    for position, (hours, note) in enumerate(zip(hours_of_each, NOTES, strict=True)):
        add_deliverable(user, INTERIOR)
        written = max(user.find(kind=ui.input, content="Nota").elements, key=lambda each: each.id)
        written.value = note
        UserInteraction(user, {written}, None).trigger("blur")
        for code in hours:
            if code not in rows(user, position):
                add_work_order(user, position, code)
            write_hours(user, position, code, hours[code])

    # Without its documentation the job is not complete.
    _press_generate(user)

    assert _notices(user) == ["No se puede generar el contrato. Falta la documentación requerida."]
    assert list(output_dir.iterdir()) == []
    assert _stored(data_dir).status is JobStatus.DRAFT

    _check(user, 1)
    _check(user, 2)
    _assert_no_way_to_write_the_text_nor_to_send(user)
    _press_generate(user)

    stored = _stored(data_dir)
    file_name = f"{stored.contract_number} - Interiorismos García.pdf"
    await user.should_see(f"PDF generado: {file_name}")
    await user.should_not_see(kind=ui.button, content="Generar contrato")
    assert (stored.status, stored.last_pdf_date) == (JobStatus.PDF_GENERATED, date(2027, 2, 1))
    assert stored.last_pdf is not None
    assert stored.last_pdf.file_name == file_name
    assert [
        {line.work_order.code: line.hours for line in each.estimate_lines if line.hours} for each in stored.deliverables
    ] == hours_of_each
    _assert_no_way_to_write_the_text_nor_to_send(user)

    [pdf] = output_dir.iterdir()
    assert pdf.name == file_name
    content = pdf.read_bytes()
    assert content.startswith(b"%PDF")
    # The dictionaries of the images are not compressed: the logo and the sample signature.
    widths, heights = (re.findall(rb"/%s ([0-9]+)" % side, content) for side in (b"Width", b"Height"))
    assert {(int(width), int(height)) for width, height in zip(widths, heights, strict=True)} == IMAGES

    [html] = htmls
    assert _budget(html) == BUDGET
    text = _plain(html)
    for expected in (
        str(stored.contract_number),
        "Interiorismos García",
        "Reforma para baño estrecho",
        "05/02/2027",
        "Fecha: 01/02/2027",
        "validez hasta la fecha 03/03/2027",
        *(each.description for each in stored.deliverables),
        *NOTES,
        *(each.description for each in stored.required_documents),
    ):
        assert expected in text
    assert len(stored.required_documents) == 2
    assert user.notify.messages == [f"PDF generado: {file_name}"]
