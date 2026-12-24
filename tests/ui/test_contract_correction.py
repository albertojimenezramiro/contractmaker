"""Generating again the contract of a job put back "en preparación" (E5-H1).

Every test generates the first contract from the page, puts the job back from the page and generates again. Then it
checks what reaches what composes the PDF and, with it, the text of the HTML, the files of the output directory and the
list of jobs.
"""

import os
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import Notice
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


@pytest.fixture
def saved_pdfs(monkeypatch: pytest.MonkeyPatch) -> list[bytes]:
    """The PDFs that have been left in the output directory, in the order in which they were generated."""
    pdfs: list[bytes] = []
    save = ContractFolder.save

    def spy(
        folder: ContractFolder, number: ContractNumber, file_name: str, pdf: bytes, previous_file_name: str | None
    ) -> None:
        pdfs.append(pdf)
        save(folder, number, file_name, pdf, previous_file_name)

    monkeypatch.setattr(ContractFolder, "save", spy)
    return pdfs


def _files(directory: Path) -> dict[str, bytes]:
    """Every file of the directory, with its content."""
    return {each.name: each.read_bytes() for each in directory.iterdir()}


def _field(user: User, label: str) -> ui.input:
    """The only field with that label."""
    [field] = [each for each in user.find(ui.input).elements if each.props["label"] == label]
    return field


def _notices(user: User) -> list[str]:
    """The texts of the notices in sight, from top to bottom."""
    notices = sorted(user.find(Notice).elements, key=lambda each: each.id)
    return [each.text for notice in notices for each in notice.descendants() if isinstance(each, ui.label)]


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


@pytest.mark.parametrize(
    ("previous_client", "new_client", "file_name"),
    [
        ("Interiorismos García", "Interiorismos García", FILE_NAME),
        ("Interiorismos García", "García Interiorismo", "20260031 - García Interiorismo.pdf"),
        # Two clients and one file name: the previous PDF and the new one are the same file.
        ("Pérez/Hijos", "Pérez-Hijos", "20260031 - Pérez-Hijos.pdf"),
    ],
    ids=["same client", "other client", "same file name"],
)
async def test_only_the_last_pdf_of_the_job_is_left_in_the_output_directory(
    user: User,
    data_dir: Path,
    output_dir: Path,
    saved_pdfs: list[bytes],
    monkeypatch: pytest.MonkeyPatch,
    previous_client: str,
    new_client: str,
    file_name: str,
) -> None:
    """RF-23: CA-8, the only PDF of the job is that of the new client, with the new content, and the files that are
    not of the job stay as they were."""
    others = {"20260032 - Interiorismos García.pdf": b"%PDF-of another job"}
    for name, content in others.items():
        (output_dir / name).write_bytes(content)
    job = reference_job()
    job.set_client_name(previous_client)
    await _generate_and_reopen(user, data_dir, monkeypatch, job)

    _write(user, _field(user, "Cliente"), new_client)
    _press(user, GENERATE)

    first, second = saved_pdfs
    assert first != second
    assert _files(output_dir) == others | {file_name: second}


def _delete(pdf: Path, elsewhere: Path) -> dict[Path, bytes]:
    pdf.unlink()
    return {}


def _move(pdf: Path, elsewhere: Path) -> dict[Path, bytes]:
    moved = pdf.rename(elsewhere / pdf.name)
    return {moved: moved.read_bytes()}


def _rename(pdf: Path, elsewhere: Path) -> dict[Path, bytes]:
    renamed = pdf.rename(pdf.with_name("Enviado.pdf"))
    return {renamed: renamed.read_bytes()}


def _rename_keeping_the_number(pdf: Path, elsewhere: Path) -> dict[Path, bytes]:
    """A copy the designer tells apart by its name: it is not the PDF of the job any more, whatever it begins with."""
    renamed = pdf.rename(pdf.with_name(f"{pdf.stem} (enviado).pdf"))
    return {renamed: renamed.read_bytes()}


@pytest.mark.parametrize(
    ("client", "file_name"),
    [("Interiorismos García", FILE_NAME), ("García Interiorismo", "20260031 - García Interiorismo.pdf")],
    ids=["same client", "other client"],
)
@pytest.mark.parametrize(
    "take_away",
    [_delete, _move, _rename, _rename_keeping_the_number],
    ids=["deleted", "moved", "renamed", "renamed keeping the number"],
)
async def test_a_previous_pdf_that_is_missing_does_not_stop_generating(
    user: User,
    data_dir: Path,
    output_dir: Path,
    tmp_path: Path,
    saved_pdfs: list[bytes],
    monkeypatch: pytest.MonkeyPatch,
    take_away: Callable[[Path, Path], dict[Path, bytes]],
    client: str,
    file_name: str,
) -> None:
    """RF-23: CA-9, the new PDF is left with its name, nothing is said about the previous one, and the file that was
    moved or renamed stays where it was, as it was."""
    elsewhere = tmp_path / "sent"
    elsewhere.mkdir()
    await _generate_and_reopen(user, data_dir, monkeypatch)
    taken = take_away(output_dir / FILE_NAME, elsewhere)

    _write(user, _field(user, "Cliente"), client)
    _press(user, GENERATE)

    _, second = saved_pdfs
    assert _files(output_dir) == {file_name: second} | {
        path.name: content for path, content in taken.items() if path.parent == output_dir
    }
    assert {path: path.read_bytes() for path in taken} == taken
    assert _stored(data_dir).status is JobStatus.PDF_GENERATED
    assert _notices(user) == ["PDF generado el 04/02/2027. Para cambiar algo, vuelve a ponerlo en preparación."]
    # Nothing is told but that each contract has been generated.
    assert user.notify.messages == [f"PDF generado: {FILE_NAME}", f"PDF generado: {file_name}"]


def _start_date_passed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Five days after the start date of the reference job."""
    set_clock(monkeypatch, datetime(2027, 2, 10, 11, 0, tzinfo=UTC))


def _output_not_writable(monkeypatch: pytest.MonkeyPatch) -> None:
    """The disk fails when the new PDF is put in its place. Permissions are not used: the tests can run as a user who
    writes anywhere."""

    def fail(*_: object, **__: object) -> None:
        raise OSError("disk failure")

    monkeypatch.setattr(os, "replace", fail)


@pytest.mark.parametrize(
    ("prevent", "notice"),
    [
        (
            _start_date_passed,
            "No se puede generar el contrato. La fecha de comienzo es anterior a la fecha del contrato.",
        ),
        (
            _output_not_writable,
            "El contrato no se ha generado, porque no se ha podido guardar el PDF. "
            "Comprueba que se puede escribir en el directorio de salida.",
        ),
    ],
    ids=["start date passed", "output directory not writable"],
)
async def test_a_contract_that_cannot_be_generated_again_keeps_the_previous_pdf_and_the_corrections(
    user: User,
    data_dir: Path,
    output_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    prevent: Callable[[pytest.MonkeyPatch], None],
    notice: str,
) -> None:
    """RF-22, RF-23, RF-40: CA-10, the notice says what is in the way, the output directory has only the previous PDF,
    as it was, and the job stays "en preparación" with what was corrected and the date of its last PDF."""
    await _generate_and_reopen(user, data_dir, monkeypatch)
    previous = _files(output_dir)
    assert list(previous) == [FILE_NAME]
    _write(user, _field(user, "Cliente"), "García Interiorismo")

    with monkeypatch.context() as in_the_way:
        prevent(in_the_way)
        _press(user, GENERATE)

    assert _notices(user) == [notice]
    assert _files(output_dir) == previous
    assert {each.text for each in user.find(ui.badge).elements} == {"en preparación"}
    stored = _stored(data_dir)
    assert (stored.status, stored.client_name, stored.last_pdf_date) == (
        JobStatus.DRAFT,
        "García Interiorismo",
        date(2027, 2, 1),
    )
    # The list shows the job every window shares, which may differ from the stored one.
    row = await _list_row(user)
    assert (row["client"], row["status"], row["last_pdf"]) == ("García Interiorismo", "en preparación", "01/02/2027")
