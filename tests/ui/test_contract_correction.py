"""Generating again the contract of a job put back "en preparación" (E5-H1).

Every test puts a job with its contract generated back from the page and generates again. Then it checks what reaches
what composes the PDF and, with it, the text of the HTML, the files of the output directory and the list of jobs. The
first contract is generated from the page, except when the designer changes their files before generating again: then it
is generated before the tool starts, with the files of the sample.
"""

import os
import struct
import zlib
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.configuration.loader import load_configuration
from contractmaker.contract_folder import ContractFolder
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.domain.catalog import Catalog, DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobStatus
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import Notice
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.estimate import EstimateLineRow
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_list import JobList
from tests.reference_jobs import reference_job
from tests.ui.conftest import Composed, set_clock

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
INTERIOR = "Perspectiva peatonal interior"
# Both made up: the one of the sample file and the one the designer changes it to.
SAMPLE_IBAN = "ES00 0000 0000 0000 0000 0000"
NEW_IBAN = "GB00 0000 0000 0000 0000 00"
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


def _job_of_the_sample_catalog(catalog: Catalog) -> Job:
    """The reference job made with what the sample catalog has, so that it can be changed or taken out of the file:
    its three deliverables are of the type "Perspectiva peatonal interior", with the same hours, and its documentation
    is the first two kinds of the catalog."""
    interior = {each.short_name: each for each in catalog.deliverable_types}[INTERIOR]
    work_orders = {each.code: each for category in catalog.categories for each in category.work_orders}
    job = Job(
        ContractNumber(2026, 31), "Interiorismos García", "Reforma para baño estrecho", start_date=date(2027, 2, 5)
    )
    for reference in reference_job().deliverables:
        hours = {line.work_order.code: line.hours for line in reference.estimate_lines}
        orders = tuple(work_orders[code] for code in hours)
        deliverable = job.add_deliverable(DeliverableType(interior.short_name, interior.description, orders))
        for code, quantity in hours.items():
            job.set_hours(deliverable, code, quantity)
    for document in catalog.required_document_types[:2]:
        job.add_required_document(document)
    return job


@pytest.fixture
def generated_before_starting(data_dir: Path, output_dir: Path, composed: Composed) -> bytes:
    """The job of the sample catalog with its contract of the first day, made with the files of the sample before the
    tool starts: it has to be asked for before `user`. Gives the PDF."""
    sample = load_configuration(None, SAMPLE_DIR)
    repository = SqliteJobRepository(data_dir)
    job = _job_of_the_sample_catalog(sample.catalog)
    repository.add(job)
    OpenJobs(
        repository,
        clock=lambda: FIRST_DAY,
        compose_pdf=ContractPdfRenderer(sample.designer).render,
        contract_store=ContractFolder(output_dir),
    ).generate_contract(job)
    repository.close()
    return (output_dir / FILE_NAME).read_bytes()


def _own_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A configuration directory of the designer, set before the application starts."""
    directory = tmp_path / "config"
    directory.mkdir()
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(directory))
    return directory


@pytest.fixture
def dearer_rate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer after they have changed the rate of the 140-100 from 22 to 25 €/h."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    start = text.index('codigo = "140-100"')
    rate = text.index("tarifa = 22.00", start)
    text = text[:rate] + "tarifa = 25.00" + text[rate + len("tarifa = 22.00") :]
    (_own_dir(tmp_path, monkeypatch) / "catalogos.toml").write_text(text, encoding="utf-8")


def _without_block(text: str, header: str, content: str) -> str:
    """The TOML without its only block of that header with that content."""
    blocks = text.split("\n\n")
    [block] = [each for each in blocks if each.startswith(header) and content in each]
    blocks.remove(block)
    return "\n\n".join(blocks)


@pytest.fixture
def trimmed_catalog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer after they have deleted the type "Perspectiva peatonal interior", the work order
    140-110, also from the usual ones of every type, and the second kind of documentation."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    text = _without_block(text, "[[entregable]]", f'nombre_corto = "{INTERIOR}"\n')
    text = _without_block(text, "[[categoria.orden]]", 'codigo = "140-110"')
    text = _without_block(text, "[[documentacion]]", "ortogonal de alzado")
    text = text.replace('"140-110", ', "")
    assert "140-110" not in text
    (_own_dir(tmp_path, monkeypatch) / "catalogos.toml").write_text(text, encoding="utf-8")


def _texts(element: ui.element) -> list[str]:
    return [each.text for each in element.descendants() if isinstance(each, ui.label)]


def _rates_of(user: User, code: str) -> list[str]:
    """The rate shown for that work order, one per deliverable that has it."""
    return [texts[2] for texts in map(_texts, user.find(EstimateLineRow).elements) if texts[0] == code]


def _total(user: User) -> str:
    """The total of the job, as its page shows it."""
    [block] = user.find(JobAmounts).elements
    texts = _texts(block)
    return texts[texts.index("Total") + 1]


def _offered_types(user: User) -> list[str]:
    """The types of deliverable that the page lets add."""
    [picker] = user.find(DeliverablePicker).elements
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    return list(select.options)


async def test_a_rate_changed_in_the_catalog_does_not_change_the_job(
    dearer_rate: None,
    generated_before_starting: bytes,
    user: User,
    data_dir: Path,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """RF-39: CA-11, the job keeps its 22 €/h while a new one takes the 25 €/h the tool has started with."""
    composed.forget()
    set_clock(monkeypatch, LATER_DAY)
    await user.open("/encargo/20260031")
    shown = (["22,00 €/h"] * 3, "448,18 €")
    assert (_rates_of(user, "140-100"), _total(user)) == shown

    _press(user, REOPEN)
    assert (_rates_of(user, "140-100"), _total(user)) == shown
    _press(user, GENERATE)

    assert composed.contract.quote_summary.total == Decimal("448.18")
    assert "448,18 €" in composed.text
    assert _rates_of(user, "140-100") == shown[0]

    repository = SqliteJobRepository(data_dir)
    repository.add(Job(ContractNumber(2026, 32)))
    repository.close()
    await user.open("/encargo/20260032")
    [picker] = user.find(DeliverablePicker).elements
    picker.choose(INTERIOR)
    _press(user, "Añadir entregable")
    assert _rates_of(user, "140-100") == ["25,00 €/h"]


async def test_what_is_deleted_from_the_catalog_stays_in_the_job_and_in_its_contract(
    trimmed_catalog: None,
    generated_before_starting: bytes,
    user: User,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """RF-39: CA-12, the type of the deliverables, the 140-110 and one of the kinds of documentation are not in the
    catalog the tool has started with, and the new contract has them all."""
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    [interior] = [each for each in catalog.deliverable_types if each.short_name == INTERIOR]
    documents = tuple(each.description for each in catalog.required_document_types[:2])
    composed.forget()
    set_clock(monkeypatch, LATER_DAY)
    await user.open("/encargo/20260031")
    _press(user, REOPEN)
    assert INTERIOR not in _offered_types(user)
    second = _hours_of(user, "140-110")[1]
    assert second.value == "8"
    _write(user, second, "10")
    _press(user, GENERATE)

    contract = composed.contract
    assert [each.description for each in contract.deliverables] == [interior.description] * 3
    assert contract.required_documents == documents
    assert contract.quote_summary.total == Decimal("465.12")
    assert composed.text.count(interior.description) == 3
    for text in (*documents, "465,12 €"):
        assert text in composed.text


def _png() -> bytes:
    """A valid PNG of one black pixel, to sign with."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    pixels = zlib.compress(b"\x00\x00")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", pixels) + chunk(b"IEND", b"")


@pytest.fixture
def new_iban(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The file of the designer after they have changed their IBAN, with a signature next to it."""
    text = (SAMPLE_DIR / "disenador.toml").read_text(encoding="utf-8")
    assert text.count(SAMPLE_IBAN) == 1
    directory = _own_dir(tmp_path, monkeypatch)
    (directory / "disenador.toml").write_text(text.replace(SAMPLE_IBAN, NEW_IBAN), encoding="utf-8")
    (directory / "firma.png").write_bytes(_png())


async def test_the_new_contract_has_the_data_the_designer_has_now(
    new_iban: None,
    generated_before_starting: bytes,
    user: User,
    output_dir: Path,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """RF-33, RF-39: CA-13, the tool has started with another IBAN. The previous PDF stays as it was, with the old one,
    until the contract is generated again with the new one."""
    assert SAMPLE_IBAN in composed.text
    composed.forget()
    set_clock(monkeypatch, LATER_DAY)
    await user.open("/encargo/20260031")
    _press(user, REOPEN)
    assert (output_dir / FILE_NAME).read_bytes() == generated_before_starting

    _press(user, GENERATE)

    assert NEW_IBAN in composed.text
    assert SAMPLE_IBAN not in composed.text
    assert (output_dir / FILE_NAME).read_bytes() != generated_before_starting
