"""Generating the contract from the page of a job (E3-H1): the file, what goes in it and the notices.

The tests press the button of the page and check the file of the output directory, the Contract that reaches what
composes the PDF and, with it, the text of the HTML.
"""

import re
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from html import unescape
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract import ContractDeliverable
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobNotSavedError, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import HoursField, Notice, RateField
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.estimate import WorkOrderPicker
from contractmaker.ui.job_deadlines import JobDeadlines
from tests.png_files import GRAYSCALE, png
from tests.reference_jobs import ELEVATION_PLAN, FLOOR_PLAN, WORK_ORDERS, reference_job
from tests.ui.conftest import Composed, set_clock
from tests.ui.estimate_steps import field_of, press_rush_mark, rows, texts, write_hours

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
FILE_NAME = "20260031 - Interiorismos García.pdf"
GENERATED_ON = "PDF generado el 01/02/2027. Para cambiar algo, vuelve a ponerlo en preparación."
GENERATED = f"PDF generado: {FILE_NAME}"
NOT_READY = "No se puede generar el contrato."
PDF_NOT_SAVED = (
    "El contrato no se ha generado, porque no se ha podido guardar el PDF. "
    "Comprueba que se puede escribir en el directorio de salida."
)
JOB_NOT_SAVED = (
    "El contrato no se ha generado, porque no se ha podido guardar el encargo. "
    "Comprueba que se puede escribir en el directorio de datos."
)
CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."
CHANGED_ELSEWHERE = "El encargo ha cambiado en otra ventana. Comprueba los datos y vuelve a generar el contrato."
# The sizes in pixels of the images of a contract, which tell them apart.
LOGO, SAMPLE_SIGNATURE, OWN_SIGNATURE = (755, 200), (360, 120), (500, 100)
# 01/02/2027 at noon in Spain.
TODAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)
INTERIOR = "Perspectiva peatonal interior"
FRONTAL = "Perspectiva frontal desde la puerta 4K"
BATHROOM = "Perspectiva baño 4K"
NO_SIGNATURE = (
    "Falta tu firma, «firma.png», en tu directorio de configuración. Después de ponerla, reinicia la herramienta."
)
INVALID_SIGNATURE = "Tu firma, «firma.png», no es una imagen PNG válida. Después de cambiarla, reinicia la herramienta."
TOO_LARGE_SIGNATURE = "Tu firma, «firma.png», es demasiado grande. Redúcela y reinicia la herramienta."
GRAYSCALE_SIGNATURE = (
    "Tu firma, «firma.png», está en grises de 16 bits y no saldría bien en el PDF. "
    "Guárdala en 8 bits y reinicia la herramienta."
)
FIX_DATE = f"{NOT_READY} Corrige la fecha de comienzo."
# The first field of hours of the reference job.
FIX_HOURS = f"{NOT_READY} Corrige las horas de la orden 130-100 del entregable 1, «{FRONTAL}»."

# The first field of rate of the reference job.
FIX_RATE = f"{NOT_READY} Corrige la tarifa de la orden 130-100 del entregable 1, «{FRONTAL}»."


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> None:
    set_clock(monkeypatch, TODAY)


def _store(data_dir: Path, job: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    repository.add(job)
    repository.close()


def _stored(data_dir: Path) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return job


def _pdfs(output_dir: Path) -> list[str]:
    return sorted(each.name for each in output_dir.iterdir())


def _press_generate(user: User) -> None:
    user.find(kind=ui.button, content="Generar contrato").click()


async def _generate(user: User, data_dir: Path, job: Job) -> None:
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    _press_generate(user)


def _notices(user: User) -> list[str]:
    """The texts of the notices in sight."""
    try:
        notices = user.find(Notice).elements
    except AssertionError:
        return []
    return [each.text for notice in notices for each in notice.descendants() if isinstance(each, ui.label)]


def _status(user: User) -> str:
    """The status the page shows. Not looked for as a text: the notice of a job with a PDF says "en preparación" too."""
    [badge] = user.find(ui.badge).elements
    return badge.text


def _button_texts(user: User) -> set[str]:
    """The texts of the buttons in sight: once the contract is generated there is none."""
    try:
        return {each.text for each in user.find(kind=ui.button).elements}
    except AssertionError:
        return set()


def _fields(user: User, label: str) -> list[ui.input]:
    return sorted(user.find(kind=ui.input, content=label).elements, key=lambda each: each.id)


def _types() -> dict[str, DeliverableType]:
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    return {each.short_name: each for each in catalog.deliverable_types}


def _job_with(add_deliverables: Callable[[Job], None], client: str = "Interiorismos García") -> Job:
    """The job 20260031 with everything its contract needs but the deliverables, which the function adds."""
    job = Job(ContractNumber(2026, 31), client, "Reforma para baño estrecho", start_date=date(2027, 2, 5))
    job.add_required_document(FLOOR_PLAN)
    add_deliverables(job)
    return job


def _one_deliverable(hours: str = "8") -> Callable[[Job], None]:
    def add(job: Job) -> None:
        deliverable = job.add_deliverable(DeliverableType(INTERIOR, "Una perspectiva.", (WORK_ORDERS["140-110"],)))
        job.set_hours(deliverable, "140-110", Decimal(hours))

    return add


async def test_the_contract_has_the_data_of_the_job(
    user: User, data_dir: Path, output_dir: Path, composed: Composed
) -> None:
    """RF-23, RF-24, RNF-10: CA-1 and CA-10, the PDF is left in the output directory with the number and the client, the
    designer is told, and it has the data of the reference job."""
    await _generate(user, data_dir, reference_job())

    await user.should_see(GENERATED)
    assert _pdfs(output_dir) == [FILE_NAME]
    assert (output_dir / FILE_NAME).read_bytes().startswith(b"%PDF")
    contract = composed.contract
    assert (contract.number, contract.client_name, contract.project_name) == (
        ContractNumber(2026, 31),
        "Interiorismos García",
        "Reforma para baño estrecho",
    )
    quote = contract.quote_summary
    assert (quote.total, quote.deposit, quote.final_payment) == (
        Decimal("448.18"),
        Decimal("224.09"),
        Decimal("224.09"),
    )
    assert (quote.turnaround_days, quote.revision_days) == (5, 10)
    for text in ("20260031", "Interiorismos García", "Reforma para baño estrecho", "01/02/2027", "05/02/2027"):
        assert text in composed.text
    for text in ("448,18 €", "224,09 €", "5 días laborables", "10 días laborables"):
        assert text in composed.text
    assert "{{" not in composed.text


async def test_the_page_passes_to_pdf_generated_without_loading_it_again(user: User, data_dir: Path) -> None:
    """RF-5, RF-40: after generating, the same page shows "PDF generado" and no longer offers to generate."""
    await _generate(user, data_dir, reference_job())

    await user.should_see("PDF generado")
    await user.should_not_see(kind=ui.button, content="Generar contrato")
    stored = _stored(data_dir)
    assert (stored.status, stored.last_pdf_date) == (JobStatus.PDF_GENERATED, date(2027, 2, 1))


async def test_the_page_offers_no_way_to_write_the_date_or_the_text_nor_to_send_the_contract(
    user: User, data_dir: Path
) -> None:
    """RF-29, RF-34, RF-35, RF-36: CA-5, CA-7 and CA-10, the only fields are the data of the job and its revision
    days, and no button nor link sends or shares the contract, before or after generating it."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")

    for _ in ("before generating", "after generating"):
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
        buttons = _button_texts(user)
        assert buttons <= {"Quitar", "Añadir entregable", "Añadir orden", "Generar contrato", "Poner en preparación"}
        assert {each.text for each in user.find(kind=ui.link).elements} == {"← Encargos"}
        if "Generar contrato" in buttons:
            _press_generate(user)


@pytest.fixture
def other_designer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A configuration directory with the data of another designer, set before the application starts."""
    directory = tmp_path / "config"
    directory.mkdir()
    (directory / "disenador.toml").write_text(
        'nombre = "Berta Otra Ruiz"\nemail = "berta@example.org"\niban = "GB00 0000 0000 0000 0000 00"\n',
        encoding="utf-8",
    )
    (directory / "firma.png").write_bytes(png(*OWN_SIGNATURE))
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(directory))


def _image_sizes(pdf: Path) -> set[tuple[int, int]]:
    """The size in pixels of each image embedded in the PDF: their dictionaries are not compressed."""
    content = pdf.read_bytes()
    widths, heights = (re.findall(rb"/%s ([0-9]+)" % side, content) for side in (b"Width", b"Height"))
    return {(int(width), int(height)) for width, height in zip(widths, heights, strict=True)}


async def test_without_configuring_anything_the_contract_is_signed_with_the_sample_signature(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-30, RF-33: CA-1 of E3-H3, the PDF has the logo and the sample signature."""
    await _generate(user, data_dir, reference_job())

    await user.should_see(GENERATED)
    assert _image_sizes(output_dir / FILE_NAME) == {LOGO, SAMPLE_SIGNATURE}


async def test_with_own_data_the_contract_is_signed_with_the_own_signature(
    other_designer: None, user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-30, RF-33: CA-2 of E3-H3, and not with the sample one."""
    await _generate(user, data_dir, reference_job())

    await user.should_see(GENERATED)
    assert _image_sizes(output_dir / FILE_NAME) == {LOGO, OWN_SIGNATURE}


async def test_the_designer_data_come_from_their_file(
    other_designer: None, user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-24, RF-33: CA-2, the name, the email and the IBAN are those of the file, and none of the example ones."""
    await _generate(user, data_dir, reference_job())

    for text in ("Berta Otra Ruiz", "berta@example.org", "GB00 0000 0000 0000 0000 00"):
        assert text in composed.text
    for text in ("Alex Ejemplo García", "alex.ejemplo@example.com", "ES00 0000 0000 0000 0000 0000"):
        assert text not in composed.text


async def test_the_deliverables_come_with_their_description_and_note_in_their_order(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-25, RF-9: CA-3."""
    interior = _types()[INTERIOR]
    notes = ("", "Vista de zona de baño", "Vista de zona privada")

    def add(job: Job) -> None:
        for note in notes:
            deliverable = job.add_deliverable(interior)
            job.set_deliverable_note(deliverable, note)
            job.set_hours(deliverable, "140-110", Decimal(8))

    await _generate(user, data_dir, _job_with(add))

    assert composed.contract.deliverables == tuple(ContractDeliverable(interior.description, note) for note in notes)
    positions = [composed.text.index(note) for note in notes[1:]]
    assert positions == sorted(positions)
    assert composed.text.count(interior.description) == 3


async def test_only_the_chosen_documentation_comes_in_the_order_of_the_catalog(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-26, RF-12: CA-4, two documents added in the opposite order to that of the catalog."""
    job = _job_with(_one_deliverable())
    job.remove_required_document(FLOOR_PLAN.description)
    job.add_required_document(ELEVATION_PLAN)
    job.add_required_document(FLOOR_PLAN)

    await _generate(user, data_dir, job)

    assert composed.contract.required_documents == (FLOOR_PLAN.description, ELEVATION_PLAN.description)
    assert composed.text.index(FLOOR_PLAN.description) < composed.text.index(ELEVATION_PLAN.description)


@pytest.mark.parametrize(
    ("instant", "day", "valid_until"),
    [
        (TODAY, "01/02/2027", "03/03/2027"),
        # 00:30 of the 2nd in Spain, still the 1st in UTC.
        (datetime(2027, 2, 1, 23, 30, tzinfo=UTC), "02/02/2027", "04/03/2027"),
    ],
)
async def test_the_contract_has_the_date_of_spain_and_is_valid_for_30_days(
    user: User,
    data_dir: Path,
    composed: Composed,
    monkeypatch: pytest.MonkeyPatch,
    instant: datetime,
    day: str,
    valid_until: str,
) -> None:
    """RF-29: CA-5 and CA-6."""
    set_clock(monkeypatch, instant)

    await _generate(user, data_dir, reference_job())

    assert f"Fecha: {day}" in composed.text
    assert f"validez hasta la fecha {valid_until}" in composed.text


async def test_a_term_of_one_day_is_written_in_the_singular(user: User, data_dir: Path, composed: Composed) -> None:
    """RF-24: CA-8, 8 hours in total."""
    await _generate(user, data_dir, _job_with(_one_deliverable("8")))

    assert "1 día laborable, que empezará a contar" in composed.text
    assert "2 días laborables, que empezarán a contar" in composed.text


@pytest.mark.parametrize("count", [1, 10])
async def test_a_long_job_is_generated_whole(
    user: User, data_dir: Path, output_dir: Path, composed: Composed, count: int
) -> None:
    """RNF-4: CA-9, 1 and 10 deliverables with notes of 140 characters and a client of 100 characters. Its layout is
    checked in tests/integration/test_contract_pdf.py."""

    def add(job: Job) -> None:
        for _ in range(count):
            deliverable = job.add_deliverable(_types()[INTERIOR])
            job.set_deliverable_note(deliverable, "n" * 140)
            job.set_hours(deliverable, "140-110", Decimal(8))

    await _generate(user, data_dir, _job_with(add, client="c" * 100))

    # Once in the clause of the deliverables and once in the quote.
    assert composed.text.count("n" * 140) == 2 * count
    assert _pdfs(output_dir) == [f"20260031 - {'c' * 100}.pdf"]


@pytest.mark.parametrize(
    ("client", "file_name"),
    [
        ("Pérez/Hijos", "20260031 - Pérez-Hijos.pdf"),
        ("Estudio: Norte?", "20260031 - Estudio- Norte-.pdf"),
        # 300 letters: 11 bytes of the number and 4 of the extension leave 240 for them, and each "ñ" takes two.
        ("ñ" * 300, f"20260031 - {'ñ' * 120}.pdf"),
    ],
    ids=["slash", "colon and question mark", "too long"],
)
async def test_the_file_name_is_valid_and_the_contract_keeps_the_client_as_written(
    user: User, data_dir: Path, output_dir: Path, composed: Composed, client: str, file_name: str
) -> None:
    """RF-23: CA-11."""
    await _generate(user, data_dir, _job_with(_one_deliverable(), client=client))

    assert _pdfs(output_dir) == [file_name]
    assert len(file_name.encode()) <= 255
    assert client in composed.text


async def test_the_contract_has_the_logo(user: User, data_dir: Path, composed: Composed) -> None:
    """RF-24: CA-19. That it is the logo of the template and how it is placed is checked in
    tests/integration/test_contract_pdf.py."""
    await _generate(user, data_dir, reference_job())

    [html] = composed.htmls
    assert '<img src="logo.png" alt="3DMagister">' in html


async def test_a_pdf_that_cannot_be_saved_is_told_and_can_be_tried_again(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-23, RF-40, RNF-10: CA-12, without the output directory the job stays "en preparación" and can be edited;
    once it is back, generating again works and the notice goes."""
    output_dir.rmdir()
    await _generate(user, data_dir, reference_job())

    assert _notices(user) == [PDF_NOT_SAVED]
    assert _status(user) == "en preparación"
    await user.should_not_see(GENERATED)
    stored = _stored(data_dir)
    assert (stored.status, stored.last_pdf) == (JobStatus.DRAFT, None)
    _fields(user, "Cliente")[0].value = "Otro cliente"
    user.find(kind=ui.input, content="Cliente").trigger("blur")
    assert _stored(data_dir).client_name == "Otro cliente"

    output_dir.mkdir()
    _press_generate(user)

    await user.should_see("PDF generado: 20260031 - Otro cliente.pdf")
    assert _notices(user) == [GENERATED_ON]
    assert _stored(data_dir).status is JobStatus.PDF_GENERATED


async def test_a_job_that_cannot_be_saved_is_told_and_is_not_locked(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-23, RF-40, RNF-10: CA-12, when the data directory cannot be written the job stays "en preparación" and can be
    edited; once it can, generating again works."""
    save = SqliteJobRepository.save
    writable = False

    def save_if_writable(self: SqliteJobRepository, job: Job) -> None:
        if not writable:
            raise JobNotSavedError
        save(self, job)

    monkeypatch.setattr(SqliteJobRepository, "save", save_if_writable)
    await _generate(user, data_dir, reference_job())

    assert _notices(user) == [JOB_NOT_SAVED]
    assert _status(user) == "en preparación"
    assert _stored(data_dir).status is JobStatus.DRAFT

    writable = True
    _write(user, "Cliente", "Otro cliente")
    assert _stored(data_dir).client_name == "Otro cliente"
    _press_generate(user)

    await user.should_see("PDF generado: 20260031 - Otro cliente.pdf")
    assert _stored(data_dir).status is JobStatus.PDF_GENERATED


def _refuse_saves(monkeypatch: pytest.MonkeyPatch) -> Callable[[bool], None]:
    """Make the data directory refuse to save jobs until the function returned is told that it can be written."""
    save = SqliteJobRepository.save
    writable = False

    def save_if_writable(self: SqliteJobRepository, job: Job) -> None:
        if not writable:
            raise JobNotSavedError
        save(self, job)

    def allow(value: bool) -> None:
        nonlocal writable
        writable = value

    monkeypatch.setattr(SqliteJobRepository, "save", save_if_writable)
    return allow


async def test_a_change_of_its_own_that_cannot_be_saved_does_not_leave_the_page_behind(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-23, RNF-7: with one window, a change that was not saved is not told as one made in another window."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _refuse_saves(monkeypatch)
    _write(user, "Cliente", "Otro cliente")

    _press_generate(user)

    assert sorted(_notices(user)) == sorted([CHANGE_NOT_SAVED, JOB_NOT_SAVED])


@pytest.mark.parametrize("left", [True, False], ids=["already told", "not left yet"])
async def test_a_change_that_cannot_be_saved_is_still_told_when_the_page_is_drawn_again(
    user: User,
    create_user: Callable[[], User],
    data_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    left: bool,
) -> None:
    """RF-22, RNF-7: drawing again a window left behind keeps the notice, and leaving a field tries to save again."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _write(other, "Cliente", "Otro cliente")
    allow = _refuse_saves(monkeypatch)
    if left:
        _write(user, "Proyecto", "Otra reforma")
    else:
        _fields(user, "Proyecto")[0].value = "Otra reforma"

    _press_generate(user)

    assert sorted(_notices(user)) == sorted([CHANGE_NOT_SAVED, CHANGED_ELSEWHERE])

    allow(True)
    user.find(kind=ui.input, content="Cliente").trigger("blur")

    assert _notices(user) == [CHANGED_ELSEWHERE]
    assert _stored(data_dir).project_name == "Otra reforma"


async def test_a_window_with_a_change_not_saved_says_nothing_of_it_once_the_job_has_its_pdf(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-40, RNF-7: the change went with the job when its contract was generated in another window, so there is nothing
    left to save, although the data directory fails again when the window is drawn as the job has been left."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    allow = _refuse_saves(monkeypatch)
    _write(user, "Proyecto", "Otra reforma")
    allow(True)
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await other.open("/encargo/20260031")
    _press_generate(other)
    allow(False)

    _press_generate(user)

    assert _notices(user) == [GENERATED_ON]


async def test_each_attempt_leaves_only_its_own_notice(user: User, data_dir: Path, output_dir: Path) -> None:
    """RF-22, RF-23, RNF-10: a second failed attempt, for another reason, replaces the notice of the first."""
    output_dir.rmdir()
    await _generate(user, data_dir, reference_job())
    assert _notices(user) == [PDF_NOT_SAVED]

    _write(user, "Cliente", "")
    _press_generate(user)

    assert _notices(user) == [f"{NOT_READY} Falta el cliente."]


async def test_a_notice_of_a_failure_is_not_taken_off_by_leaving_a_field(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-23, RNF-10: CA-12, once the job lacked nothing more, the notice of the PDF not saved stays until the next
    attempt."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    [date_field] = _fields(user, "Fecha de comienzo")
    written = date_field.value
    date_field.value = "31/02/2027"
    _press_generate(user)
    assert _notices(user) == [FIX_DATE]
    # The text the job has, written again and not left: nothing to take.
    date_field.value = written
    output_dir.rmdir()
    _press_generate(user)
    assert _notices(user) == [PDF_NOT_SAVED]

    user.find(kind=ui.input, content="Fecha de comienzo").trigger("blur")

    assert _notices(user) == [PDF_NOT_SAVED]


async def test_hours_written_and_not_left_come_in_the_contract(user: User, data_dir: Path, composed: Composed) -> None:
    """RF-22, RNF-7: the click may arrive before the leaving of the field, and the hours written count all the same."""
    _store(data_dir, _job_with(_one_deliverable("8")))
    await user.open("/encargo/20260031")
    _fields(user, "Horas")[0].value = "9"

    _press_generate(user)

    # 9 h at 7 €/h and the tax.
    assert composed.contract.quote_summary.total == Decimal("76.23")
    assert _stored(data_dir).deliverables[0].estimate_lines[0].hours == Decimal(9)


@pytest.mark.parametrize(
    ("label", "text", "missing"),
    [
        ("Cliente", "", " Falta el cliente."),
        ("Fecha de comienzo", "31/02/2027", " Corrige la fecha de comienzo."),
        ("Horas", "1,234", FIX_HOURS.removeprefix(NOT_READY)),
    ],
    ids=["incomplete", "invalid date", "invalid hours"],
)
async def test_an_incomplete_job_or_a_value_that_is_not_valid_is_not_generated(
    user: User, data_dir: Path, output_dir: Path, label: str, text: str, missing: str
) -> None:
    """RF-22: the notice says that it cannot be generated, there is no PDF and the job stays "en preparación"."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    written = _fields(user, label)[0]
    written.value = text
    UserInteraction(user, {written}, None).trigger("blur")

    _press_generate(user)

    assert _notices(user) == [NOT_READY + missing]
    assert _pdfs(output_dir) == []
    assert _stored(data_dir).status is JobStatus.DRAFT


def _write(user: User, label: str, text: str) -> None:
    """Write in the field of that label and leave it."""
    written = _fields(user, label)[0]
    written.value = text
    UserInteraction(user, {written}, None).trigger("blur")


async def _open_in_two_windows(user: User, create_user: Callable[[], User], data_dir: Path) -> User:
    """The reference job in two windows: `user` and the one returned."""
    _store(data_dir, reference_job())
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    return other


async def test_a_job_changed_in_another_window_is_shown_and_not_generated(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-22: the window left behind shows the job as it is and tells so; pressing again generates it."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _write(other, "Cliente", "Otro cliente")
    assert _fields(user, "Cliente")[0].value == "Interiorismos García"

    _press_generate(user)

    assert _notices(user) == [CHANGED_ELSEWHERE]
    assert _fields(user, "Cliente")[0].value == "Otro cliente"
    assert _pdfs(output_dir) == []
    assert _stored(data_dir).status is JobStatus.DRAFT

    _press_generate(user)

    await user.should_see("PDF generado: 20260031 - Otro cliente.pdf")
    assert _pdfs(output_dir) == ["20260031 - Otro cliente.pdf"]


async def test_what_is_written_in_a_window_left_behind_is_taken_before_showing_the_job_again(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-22, RNF-7: the project written and not left is saved, and saving it does not bring the window up to date."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _write(other, "Cliente", "Otro cliente")
    _fields(user, "Proyecto")[0].value = "Otra reforma"

    _press_generate(user)

    stored = _stored(data_dir)
    assert (stored.client_name, stored.project_name, stored.status) == ("Otro cliente", "Otra reforma", JobStatus.DRAFT)
    assert _fields(user, "Proyecto")[0].value == "Otra reforma"
    assert _notices(user) == [CHANGED_ELSEWHERE]
    assert _pdfs(output_dir) == []


async def test_a_window_left_behind_keeps_a_value_that_is_not_valid_to_be_corrected(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-22: the window is not drawn again over what is written; once it is corrected, the change is told."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _write(other, "Cliente", "Otro cliente")
    _fields(user, "Fecha de comienzo")[0].value = "31/02/2027"

    _press_generate(user)

    assert _notices(user) == [FIX_DATE]
    assert _fields(user, "Fecha de comienzo")[0].value == "31/02/2027"
    assert _pdfs(output_dir) == []

    _write(user, "Fecha de comienzo", "08/02/2027")
    _press_generate(user)

    assert _notices(user) == [CHANGED_ELSEWHERE]
    assert _pdfs(output_dir) == []


async def test_drawing_again_a_window_left_behind_does_not_leave_the_other_one_behind(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-22: with nothing left to save, showing the job again changes nothing, and the window that was up to date
    generates it at once."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _write(other, "Cliente", "Otro cliente")
    _press_generate(user)

    _press_generate(other)

    assert _pdfs(output_dir) == ["20260031 - Otro cliente.pdf"]


async def test_a_job_generated_in_another_window_is_not_generated_again(
    user: User, create_user: Callable[[], User], data_dir: Path, composed: Composed
) -> None:
    """RF-40: the window left behind is drawn again, without the button, and no second contract is composed."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _press_generate(other)
    # Written and not left: a locked job cannot take it.
    _fields(user, "Proyecto")[0].value = "Otra reforma"

    _press_generate(user)

    await user.should_see("PDF generado")
    await user.should_not_see(kind=ui.button, content="Generar contrato")
    assert len(composed.contracts) == 1


def _without_client(job: Job) -> None:
    job.set_client_name("")


def _without_project(job: Job) -> None:
    job.set_project_name("")


def _without_start_date(job: Job) -> None:
    job.set_start_date(None)


def _without_deliverables(job: Job) -> None:
    for deliverable in job.deliverables:
        job.remove_deliverable(deliverable)


def _without_documents(job: Job) -> None:
    for document in job.required_documents:
        job.remove_required_document(document.description)


def _without_the_hours_of_the_second_deliverable(job: Job) -> None:
    second = job.deliverables[1]
    job.set_deliverable_note(second, "Vista de zona de baño")
    for line in second.estimate_lines:
        job.set_hours(second, line.work_order.code, Decimal(0))


def _without_project_and_documents(job: Job) -> None:
    _without_project(job)
    _without_documents(job)


@pytest.mark.parametrize(
    ("take_away", "missing"),
    [
        (_without_client, "Falta el cliente."),
        (_without_project, "Falta el proyecto."),
        (_without_start_date, "Falta la fecha de comienzo."),
        (_without_deliverables, "Faltan los entregables."),
        (_without_documents, "Falta la documentación requerida."),
        (
            _without_the_hours_of_the_second_deliverable,
            "Faltan las horas del entregable 2, «Perspectiva baño 4K» («Vista de zona de baño»).",
        ),
        (_without_project_and_documents, "Falta el proyecto. Falta la documentación requerida."),
    ],
    ids=["client", "project", "start date", "deliverables", "documentation", "hours", "project and documentation"],
)
async def test_the_notice_says_everything_the_job_lacks(
    user: User, data_dir: Path, output_dir: Path, take_away: Callable[[Job], None], missing: str
) -> None:
    """RF-22: CA-13, each row of its table, with no PDF and the job "en preparación"."""
    job = reference_job()
    take_away(job)

    await _generate(user, data_dir, job)

    assert _notices(user) == [f"{NOT_READY} {missing}"]
    assert _pdfs(output_dir) == []
    assert _stored(data_dir).status is JobStatus.DRAFT


async def test_two_equal_deliverables_without_hours_are_told_apart(user: User, data_dir: Path) -> None:
    """RF-22: two deliverables of the same type and without note are named by their place in the list."""

    def add(job: Job) -> None:
        for _ in range(2):
            job.add_deliverable(_types()[INTERIOR])

    await _generate(user, data_dir, _job_with(add))

    assert _notices(user) == [
        f"{NOT_READY} Faltan las horas del entregable 1, «{INTERIOR}». Faltan las horas del entregable 2, «{INTERIOR}»."
    ]


@pytest.mark.parametrize(("start", "generated"), [(date(2027, 1, 31), False), (date(2027, 2, 1), True)])
async def test_the_start_date_cannot_be_before_the_date_of_the_contract(
    user: User, data_dir: Path, output_dir: Path, start: date, generated: bool
) -> None:
    """RF-22: CA-14, the same day is valid."""
    job = reference_job()
    job.set_start_date(start)

    await _generate(user, data_dir, job)

    assert _pdfs(output_dir) == ([FILE_NAME] if generated else [])
    before = f"{NOT_READY} La fecha de comienzo es anterior a la fecha del contrato."
    assert _notices(user) == ([GENERATED_ON] if generated else [before])


async def test_the_notice_shrinks_as_the_job_is_completed_and_goes(user: User, data_dir: Path) -> None:
    """RF-22: it is not shown before the first attempt; then it follows the job and goes when nothing is missing."""
    job = reference_job()
    _without_project_and_documents(job)
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    _write(user, "Cliente", "Otro cliente")
    assert _notices(user) == []

    _press_generate(user)
    _write(user, "Proyecto", "Otra reforma")

    assert _notices(user) == [f"{NOT_READY} Falta la documentación requerida."]

    user.find(kind=ui.checkbox, content="Plano arquitectónico ortogonal de planta").click()

    assert _notices(user) == []


@pytest.mark.parametrize("left", [True, False], ids=["left", "not left"])
@pytest.mark.parametrize(
    ("label", "text", "notice"),
    [
        ("Fecha de comienzo", "31/02/2027", FIX_DATE),
        ("Horas", "1,234", FIX_HOURS),
        ("Tarifa", "-1", FIX_RATE),
        # A rate by its form, with which the totals cannot be calculated.
        ("Tarifa", "99999999999999999999999999", FIX_RATE),
    ],
    ids=["date", "hours", "rate", "rate too big for the totals"],
)
async def test_the_notice_says_which_value_has_to_be_corrected(
    user: User, data_dir: Path, output_dir: Path, label: str, text: str, notice: str, left: bool
) -> None:
    """RF-22, RF-43, RF-14, RF-16: CA-15, whether the field has been left or not."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    if left:
        _write(user, label, text)
    else:
        _fields(user, label)[0].value = text

    _press_generate(user)

    assert _notices(user) == [notice]
    assert _pdfs(output_dir) == []


@pytest.mark.parametrize(
    ("label", "first", "second", "notice"),
    [
        ("Fecha de comienzo", "31/02/2027", "32/01/2027", FIX_DATE),
        ("Horas", "1,234", "1,2345", FIX_HOURS),
        # Hours by their form, with an amount that cannot be calculated.
        ("Horas", "1,234", "99999999999999999999999999", FIX_HOURS),
        ("Tarifa", "-1", "22,505", FIX_RATE),
        ("Tarifa", "-1", "1000000000000000000000000000", FIX_RATE),
    ],
    ids=["date", "hours", "hours too big", "rate", "rate too big"],
)
async def test_the_notice_stays_while_what_is_written_and_not_left_is_not_valid(
    user: User, data_dir: Path, label: str, first: str, second: str, notice: str
) -> None:
    """RF-22, RF-43, RF-14, RF-16: the field no longer shows its error once its text changes."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _write(user, label, first)
    _press_generate(user)
    _fields(user, label)[0].value = second

    # Saving another datum brings the notice up to date.
    _write(user, "Cliente", "Otro cliente")

    assert _notices(user) == [notice]


@pytest.mark.parametrize(
    ("label", "invalid", "valid"),
    [("Fecha de comienzo", "31/02/2027", "08/02/2027"), ("Horas", "1,234", "9"), ("Tarifa", "-1", "30")],
    ids=["date", "hours", "rate"],
)
async def test_a_value_written_again_and_not_left_is_not_told_to_be_corrected(
    user: User, data_dir: Path, label: str, invalid: str, valid: str
) -> None:
    """RF-22, RF-43, RF-14, RF-16: it is valid, although the job has not taken it yet."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _write(user, label, invalid)
    _press_generate(user)
    _fields(user, label)[0].value = valid

    _write(user, "Cliente", "Otro cliente")

    assert _notices(user) == []


async def test_every_value_to_correct_comes_after_what_is_missing_in_the_order_of_the_page(
    user: User, data_dir: Path
) -> None:
    """RF-22: all at once. A work order added from the page is shown above the ones its deliverable had, and it is told
    in that place."""
    job = reference_job()
    _without_project(job)
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    hours = _fields(user, "Horas")
    picker = sorted(user.find(WorkOrderPicker).elements, key=lambda each: each.id)[-1]
    picker.choose("130-100")
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()
    [added] = [each for each in _fields(user, "Horas") if each not in hours]
    added.value = "y"
    hours[-1].value = "1,234"
    hours[0].value = "x"
    _fields(user, "Fecha de comienzo")[0].value = "31/02/2027"

    _press_generate(user)

    assert _notices(user) == [
        f"{NOT_READY} Falta el proyecto. Corrige la fecha de comienzo. "
        f"Corrige las horas de la orden 130-100 del entregable 1, «{FRONTAL}». "
        "Corrige las horas de la orden 130-100 del entregable 3, «Perspectiva inodoro 4K». "
        "Corrige las horas de la orden 140-111 del entregable 3, «Perspectiva inodoro 4K»."
    ]


async def test_the_rate_that_is_not_valid_is_that_of_its_row_and_comes_after_its_hours(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-22, RF-16: the 140-100 of the second deliverable is told, and the hours of that row before its rate."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    row = rows(user, 1)["140-100"]
    field_of(row, RateField).value = "-1"
    field_of(row, HoursField).value = "x"

    _press_generate(user)

    assert _notices(user) == [
        f"{NOT_READY} Corrige las horas de la orden 140-100 del entregable 2, «{BATHROOM}». "
        f"Corrige la tarifa de la orden 140-100 del entregable 2, «{BATHROOM}»."
    ]
    assert _pdfs(output_dir) == []


async def test_a_rate_that_is_not_valid_is_told_along_with_the_hours_that_are_missing(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-22, RF-16: the second deliverable has no hours and a rate that is not valid, and both are told at once."""
    job = reference_job()
    _without_the_hours_of_the_second_deliverable(job)
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    field_of(rows(user, 1)["140-100"], RateField).value = "-1"

    _press_generate(user)

    second = f"entregable 2, «{BATHROOM}» («Vista de zona de baño»)"
    assert _notices(user) == [
        f"{NOT_READY} Faltan las horas del {second}. Corrige la tarifa de la orden 140-100 del {second}."
    ]
    assert _pdfs(output_dir) == []


async def test_a_rate_written_and_not_left_comes_in_the_contract(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-16, RF-22, RNF-7: the click may arrive before the leaving of the field, and the rate written counts in every
    deliverable all the same."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    field_of(rows(user, 0)["140-100"], RateField).value = "30"

    _press_generate(user)

    assert composed.contract.quote_summary.total == Decimal("464.64")
    lines = [line for each in _stored(data_dir).deliverables for line in each.estimate_lines]
    assert [line.work_order.rate for line in lines if line.work_order.code == "140-100"] == [Decimal(30)] * 3


@pytest.mark.parametrize("start", [None, date(2027, 1, 31)], ids=["without date", "date before the contract"])
async def test_a_date_that_is_not_valid_is_not_named_as_missing_nor_as_too_early(
    user: User, data_dir: Path, start: date | None
) -> None:
    """RF-22, RF-43."""
    job = reference_job()
    job.set_start_date(start)
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    _write(user, "Fecha de comienzo", "31/02/2027")

    _press_generate(user)

    assert _notices(user) == [FIX_DATE]


async def test_hours_that_are_not_valid_are_not_also_named_as_missing(user: User, data_dir: Path) -> None:
    """RF-22, RF-14: the only field of hours of a deliverable without hours."""
    await _generate(user, data_dir, _job_with(_one_deliverable("0")))
    _write(user, "Horas", "1,234")

    assert _notices(user) == [f"{NOT_READY} Corrige las horas de la orden 140-110 del entregable 1, «{INTERIOR}»."]


@pytest.mark.parametrize(
    ("label", "wrong", "right"),
    [
        ("Fecha de comienzo", "31/02/2027", "08/02/2027"),
        ("Fecha de comienzo", "31/02/2027", "05/02/2027"),
        ("Horas", "1,234", "2"),
        ("Horas", "1,234", "0,1"),
        ("Tarifa", "-1", "30"),
        ("Tarifa", "-1", "22"),
    ],
    ids=["another date", "the date it had", "other hours", "the hours it had", "another rate", "the rate it had"],
)
async def test_the_notice_goes_when_the_value_is_corrected(
    user: User, data_dir: Path, output_dir: Path, label: str, wrong: str, right: str
) -> None:
    """RF-22, RF-16: CA-15, and then the contract can be generated."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _write(user, label, wrong)
    _press_generate(user)

    _write(user, label, right)

    assert _notices(user) == []
    _press_generate(user)
    assert _pdfs(output_dir) == [FILE_NAME]


def _click(user: User, button: ui.button) -> None:
    UserInteraction(user, {button}, None).click()


def _remove_buttons(user: User) -> list[ui.button]:
    """The "Quitar" buttons: that of a deliverable comes before those of its work orders."""
    return sorted(user.find(kind=ui.button, content="Quitar").elements, key=lambda each: each.id)


async def test_the_notice_goes_when_the_work_order_is_removed(user: User, data_dir: Path) -> None:
    """RF-22: CA-15, the deliverable keeps hours in other work orders."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _write(user, "Horas", "1,234")
    _press_generate(user)

    _click(user, _remove_buttons(user)[1])

    assert _notices(user) == []


async def test_the_notice_goes_when_the_deliverable_is_removed(user: User, data_dir: Path) -> None:
    """RF-22, RF-11: CA-15."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    _write(user, "Horas", "1,234")
    _press_generate(user)

    _click(user, _remove_buttons(user)[0])
    await user.should_see("¿Quitar")
    _click(user, _remove_buttons(user)[-1])
    await user.should_not_see("¿Quitar")

    assert _notices(user) == []


async def test_a_value_of_a_deliverable_removed_in_another_window_is_still_told(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-22: it has no place in the list any more, and the window is not drawn again over what is written."""
    other = await _open_in_two_windows(user, create_user, data_dir)
    _click(other, _remove_buttons(other)[0])
    await other.should_see("¿Quitar")
    _click(other, _remove_buttons(other)[-1])
    await other.should_not_see("¿Quitar")
    _fields(user, "Horas")[0].value = "1,234"

    _press_generate(user)

    assert _notices(user) == [f"{NOT_READY} Corrige las horas de la orden 130-100 del entregable «{FRONTAL}»."]
    assert _pdfs(output_dir) == []


INTERIOR_DAY_AND_NIGHT = "Perspectiva peatonal interior con iluminación diurna y artificial"


def _quote_rows(composed: Composed) -> list[tuple[str, ...]]:
    """Every row of the table of the quote of the composed contract, from its header."""
    [html] = composed.htmls
    [table] = re.findall(r"<table[^>]*>(.*?)</table>", html, re.DOTALL)
    return [
        tuple(unescape(cell).strip() for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.DOTALL))
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.DOTALL)
    ]


def _quoted_reference_job() -> Job:
    """The reference job of E3-H2: the hours of that of E3-H1 in three deliverables of the same type, two with a note."""
    source = reference_job()
    interior = _types()[INTERIOR_DAY_AND_NIGHT]

    def add(job: Job) -> None:
        notes = ("", "Vista de zona de baño", "Vista de zona privada")
        for original, note in zip(source.deliverables, notes, strict=True):
            lines = original.estimate_lines
            orders = tuple(line.work_order for line in lines)
            deliverable = job.add_deliverable(DeliverableType(interior.short_name, interior.description, orders))
            job.set_deliverable_note(deliverable, note)
            for line in lines:
                job.set_hours(deliverable, line.work_order.code, line.hours)

    return _job_with(add)


async def test_the_quote_of_the_contract_has_the_lines_the_totals_the_payments_and_the_deadlines(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-28, RF-17: CA-1, CA-2 and CA-3, the whole table, with the same payments and deadlines as the particular
    conditions and no rush surcharge."""
    await _generate(user, data_dir, _quoted_reference_job())

    assert _quote_rows(composed) == [
        ("Concepto", "Importe"),
        (INTERIOR_DAY_AND_NIGHT, "159,40 €"),
        (f"{INTERIOR_DAY_AND_NIGHT}. Vista de zona de baño", "117,60 €"),
        (f"{INTERIOR_DAY_AND_NIGHT}. Vista de zona privada", "93,40 €"),
        ("Subtotal", "370,40 €"),
        ("IVA (21 %)", "77,78 €"),
        ("Total", "448,18 €"),
        ("Anticipo", "224,09 €"),
        ("Último pago", "224,09 €"),
        ("Plazo de realización", "5 días laborables"),
        ("Plazo de cambios", "10 días laborables"),
    ]
    for condition in (
        "El importe total del servicio es de 448,18 €",
        "- Anticipo: Con un importe de 224,09 €",
        "el importe restante de 224,09 €",
        "es de 5 días laborables",
        "es de 10 días laborables",
    ):
        assert condition in composed.text


async def test_the_contract_of_a_job_marked_as_rush_in_its_page_has_the_rush_conditions(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-27, RF-28, RF-37: CA-1 to CA-4 of E4-H2, the clause, no time for changes, the line of the surcharge and the
    same amounts in the particular conditions and in the quote."""
    _store(data_dir, _quoted_reference_job())
    await user.open("/encargo/20260031")

    press_rush_mark(user)
    _press_generate(user)

    assert _quote_rows(composed) == [
        ("Concepto", "Importe"),
        (INTERIOR_DAY_AND_NIGHT, "159,40 €"),
        (f"{INTERIOR_DAY_AND_NIGHT}. Vista de zona de baño", "117,60 €"),
        (f"{INTERIOR_DAY_AND_NIGHT}. Vista de zona privada", "93,40 €"),
        ("Subtotal", "370,40 €"),
        ("Recargo por urgencia (50 %)", "185,20 €"),
        ("IVA (21 %)", "116,68 €"),
        ("Total", "672,28 €"),
        ("Anticipo", "336,14 €"),
        ("Último pago", "336,14 €"),
        ("Plazo de realización", "5 días laborables"),
    ]
    particular = composed.text.partition(" Presupuesto ")[0]
    for condition in (
        "- Urgencias - Debido al carácter de urgencia del servicio, no se aceptarán cambios",
        "calificado como urgente. - Tarifa y forma de pago -",
        "El importe total del servicio es de 672,28 €",
        "- Anticipo: Con un importe de 336,14 €",
        "el importe restante de 336,14 €",
        "es de 5 días laborables",
    ):
        assert condition in particular
    assert "El tiempo para cambios es de" not in particular


async def test_the_contract_of_the_page_does_not_show_the_estimate(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-28: CA-4, hours and a rate that are no other piece of data of the contract."""
    secret = WorkOrder("987-654", "Trabajo reservado", Decimal("23.71"), 99)

    def add(job: Job) -> None:
        deliverable = job.add_deliverable(DeliverableType(INTERIOR, "Una perspectiva.", (secret,)))
        job.set_hours(deliverable, "987-654", Decimal("3.37"))

    await _generate(user, data_dir, _job_with(add))

    [html] = composed.htmls
    for hidden in ("987-654", "Trabajo reservado", "3,37", "3.37", "23,71", "23.71"):
        assert hidden not in html


async def test_a_deliverable_of_no_amount_is_quoted_with_zero(user: User, data_dir: Path, composed: Composed) -> None:
    """RF-28: CA-6, the hours of the second deliverable are only of a work order at 0,00 €/h."""
    free = WorkOrder("140-107", "Sin coste", Decimal("0.00"), 11)

    def add(job: Job) -> None:
        _one_deliverable()(job)
        deliverable = job.add_deliverable(DeliverableType(BATHROOM, "Un baño.", (free,)))
        job.set_hours(deliverable, "140-107", Decimal(1))

    await _generate(user, data_dir, _job_with(add))

    assert _quote_rows(composed)[1:3] == [(INTERIOR, "56,00 €"), (BATHROOM, "0,00 €")]


@pytest.fixture
def renamed_type(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer after they have renamed "Perspectiva peatonal interior" as "Vista interior"."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    line = f'nombre_corto = "{INTERIOR}"\n'
    assert text.count(line) == 1
    directory = tmp_path / "config"
    directory.mkdir()
    (directory / "catalogos.toml").write_text(text.replace(line, 'nombre_corto = "Vista interior"\n'), encoding="utf-8")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(directory))


async def test_a_short_name_changed_in_the_catalog_is_only_that_of_the_new_deliverables(
    renamed_type: None, user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-33, RF-39: CA-5, the job was saved with the old name; the tool starts again with the new one and another
    deliverable of that type is added."""
    _store(data_dir, _job_with(_one_deliverable()))
    await user.open("/encargo/20260031")
    [picker] = user.find(DeliverablePicker).elements
    picker.choose("Vista interior")
    user.find(kind=ui.button, content="Añadir entregable").click()
    hours = _fields(user, "Horas")[-1]
    hours.value = "8"
    UserInteraction(user, {hours}, None).trigger("blur")

    _press_generate(user)

    assert [row[0] for row in _quote_rows(composed)[1:3]] == [INTERIOR, "Vista interior"]


def _own_configuration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, signature: bytes | None) -> None:
    """Own designer data with that firma.png, or without one."""
    directory = tmp_path / "config"
    directory.mkdir()
    (directory / "disenador.toml").write_text(
        'nombre = "Berta Propia"\nemail = "berta@example.org"\niban = "ES11"\n', encoding="utf-8"
    )
    if signature is not None:
        (directory / "firma.png").write_bytes(signature)
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(directory))


@pytest.fixture
def signature_problem(request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """A signature that cannot be used, set before the application starts. Returns what the notice says of it."""
    content, notice = request.param
    _own_configuration(tmp_path, monkeypatch, content)
    return notice


@pytest.fixture
def no_signature(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Own designer data and no firma.png, set before the application starts."""
    _own_configuration(tmp_path, monkeypatch, None)


@pytest.mark.parametrize(
    "signature_problem",
    [
        (None, NO_SIGNATURE),
        (b"", INVALID_SIGNATURE),
        (b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + bytes(100), INVALID_SIGNATURE),
        (png()[:40], INVALID_SIGNATURE),
        (png(20_000, 10_000, GRAYSCALE, 1), TOO_LARGE_SIGNATURE),
        (png(color_type=GRAYSCALE, bit_depth=16), GRAYSCALE_SIGNATURE),
    ],
    ids=["missing", "empty", "jpg", "cut", "too large", "16 bit grayscale"],
    indirect=True,
)
async def test_without_a_signature_that_can_be_used_the_page_generates_nothing_and_says_why(
    signature_problem: str, user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-30, RF-22, RNF-10: CA-3 and CA-4, with no PDF and the job "en preparación"."""
    await _generate(user, data_dir, reference_job())

    assert _notices(user) == [f"{NOT_READY} {signature_problem}"]
    assert _pdfs(output_dir) == []
    assert _stored(data_dir).status is JobStatus.DRAFT


async def test_what_the_job_and_the_signature_lack_is_said_at_once(
    no_signature: None, user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-30, RF-22: CA-5, in one notice, which keeps only the signature once the job is completed."""
    job = reference_job()
    _without_documents(job)

    await _generate(user, data_dir, job)

    assert _notices(user) == [f"{NOT_READY} Falta la documentación requerida. {NO_SIGNATURE}"]

    user.find(kind=ui.checkbox, content="Plano arquitectónico ortogonal de planta").click()

    assert _notices(user) == [f"{NOT_READY} {NO_SIGNATURE}"]
    assert _pdfs(output_dir) == []


AGREED_TURNAROUND = "Plazo acordado (días laborables)"


def _rush_reference_job(agreed: int | None = None) -> Job:
    """The reference job, rush: 33,2 hours and 672,28 €."""
    job = reference_job()
    job.set_rush(True)
    if agreed is not None:
        job.set_agreed_turnaround_days(agreed)
    return job


@pytest.mark.parametrize(
    ("days", "conditions", "term"),
    [
        (3, "3 días laborables, que empezarán a contar", "3 días laborables"),
        (1, "1 día laborable, que empezará a contar", "1 día laborable"),
    ],
    ids=["several days", "one day"],
)
async def test_the_contract_has_the_agreed_turnaround(
    user: User, data_dir: Path, composed: Composed, days: int, conditions: str, term: str
) -> None:
    """RF-38, RF-24, RF-28: CA-8 of E4-H3, in the particular conditions and in the quote, instead of the 5 days of its
    hours."""
    await _generate(user, data_dir, _rush_reference_job(days))

    assert composed.contract.quote_summary.turnaround_days == days
    assert conditions in composed.text
    assert composed.text.count(term) == 2


async def test_an_agreed_turnaround_written_and_not_left_comes_in_the_contract(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-38, RF-22: CA-8 of E4-H3, the click may arrive before the leaving of the field."""
    _store(data_dir, _rush_reference_job())
    await user.open("/encargo/20260031")
    _fields(user, AGREED_TURNAROUND)[0].value = "3"

    _press_generate(user)

    assert composed.contract.quote_summary.turnaround_days == 3
    assert "3 días laborables, que empezarán a contar" in composed.text
    assert _stored(data_dir).agreed_turnaround_days == 3


async def test_the_contract_has_the_agreed_revision_days(user: User, data_dir: Path, composed: Composed) -> None:
    """RF-20, RF-24, RF-28: CA-11 of E6-H2, in the particular conditions and in the quote, instead of the 10 days of its
    turnaround."""
    job = reference_job()
    job.set_agreed_revision_days(7)

    await _generate(user, data_dir, job)

    assert composed.contract.quote_summary.revision_days == 7
    assert "El tiempo para cambios es de 7 días laborables" in composed.text
    assert composed.text.count("7 días laborables") == 2
    assert "10 días laborables" not in composed.text


FIX_TURNAROUND = f"{NOT_READY} Corrige el plazo de realización."


@pytest.mark.parametrize("left", [True, False], ids=["left", "not left"])
async def test_an_agreed_turnaround_that_is_not_valid_keeps_the_contract_from_being_generated(
    user: User, data_dir: Path, output_dir: Path, left: bool
) -> None:
    """RF-38, RF-22, RNF-10: CA-9 of E4-H3, whether the field has been left or not."""
    _store(data_dir, _rush_reference_job())
    await user.open("/encargo/20260031")
    if left:
        _write(user, AGREED_TURNAROUND, "0")
    else:
        _fields(user, AGREED_TURNAROUND)[0].value = "0"

    _press_generate(user)

    assert _notices(user) == [FIX_TURNAROUND]
    assert _pdfs(output_dir) == []
    assert _stored(data_dir).status is JobStatus.DRAFT


async def test_an_agreed_turnaround_written_again_and_not_left_is_not_told_to_be_corrected(
    user: User, data_dir: Path
) -> None:
    """RF-38, RF-22: it is valid, although the job has not taken it yet."""
    _store(data_dir, _rush_reference_job())
    await user.open("/encargo/20260031")
    _write(user, AGREED_TURNAROUND, "0")
    _press_generate(user)
    _fields(user, AGREED_TURNAROUND)[0].value = "3"

    # Saving another datum brings the notice up to date.
    _write(user, "Cliente", "Otro cliente")

    assert _notices(user) == []


async def test_the_turnaround_to_correct_comes_after_the_start_date_and_the_hours(user: User, data_dir: Path) -> None:
    """RF-38, RF-22: in the order of the page."""
    _store(data_dir, _rush_reference_job())
    await user.open("/encargo/20260031")
    _fields(user, AGREED_TURNAROUND)[0].value = "0"
    _fields(user, "Horas")[0].value = "1,234"
    _fields(user, "Fecha de comienzo")[0].value = "31/02/2027"

    _press_generate(user)

    assert _notices(user) == [
        f"{NOT_READY} Corrige la fecha de comienzo. "
        f"Corrige las horas de la orden 130-100 del entregable 1, «{FRONTAL}». "
        "Corrige el plazo de realización."
    ]


@pytest.mark.parametrize("left", [True, False], ids=["left", "not left"])
async def test_a_turnaround_that_is_not_valid_does_not_count_once_the_job_is_not_rush(
    user: User, data_dir: Path, composed: Composed, left: bool
) -> None:
    """RF-38, RF-22: CA-10 of E4-H3, also unmarking the job without leaving the field first. The contract has the 5 days
    of its hours, and the 3 agreed ones are still there for when it is rush again."""
    _store(data_dir, _rush_reference_job(3))
    await user.open("/encargo/20260031")
    if left:
        _write(user, AGREED_TURNAROUND, "0")
    else:
        _fields(user, AGREED_TURNAROUND)[0].value = "0"

    press_rush_mark(user)
    _press_generate(user)

    assert composed.contract.quote_summary.turnaround_days == 5
    assert "5 días laborables, que empezarán a contar" in composed.text
    assert _stored(data_dir).agreed_turnaround_days == 3

    user.find(kind=ui.button, content="Poner en preparación").click()
    press_rush_mark(user)

    assert _fields(user, AGREED_TURNAROUND)[0].value == "3"
    await user.should_see("3 días laborables")
    assert _stored(data_dir).turnaround_days() == 3


async def test_unmarking_the_job_takes_away_the_turnaround_to_correct(user: User, data_dir: Path) -> None:
    """RF-38, RF-22: CA-10 of E4-H3, after trying to generate. The field is no longer in sight to be corrected."""
    _store(data_dir, _rush_reference_job())
    await user.open("/encargo/20260031")
    _write(user, AGREED_TURNAROUND, "0")
    _press_generate(user)
    assert _notices(user) == [FIX_TURNAROUND]

    press_rush_mark(user)

    assert _notices(user) == []


async def test_a_turnaround_not_valid_in_a_window_behind_an_unmarking_does_not_count(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-38, RF-22: unmarked in another window, the window that still shows the field asks nothing of it: it shows the
    job as it is, and then generates the contract."""
    _store(data_dir, _rush_reference_job(3))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    _fields(user, AGREED_TURNAROUND)[0].value = "0"
    press_rush_mark(other)

    _press_generate(user)

    assert _notices(user) == [CHANGED_ELSEWHERE]

    _press_generate(user)

    assert _pdfs(output_dir) == [FILE_NAME]
    assert _stored(data_dir).agreed_turnaround_days == 3


def _reference_job_with_revision_days(days: int) -> Job:
    job = reference_job()
    job.set_agreed_revision_days(days)
    return job


def _too_few_revision_days(revision: str, turnaround: int) -> str:
    return f"{NOT_READY} El plazo de cambios, de {revision}, es menor que el de realización, de {turnaround}."


@pytest.mark.parametrize(("days", "written"), [(4, "4 días"), (1, "1 día")])
async def test_fewer_revision_days_than_the_turnaround_are_told_and_nothing_is_generated(
    user: User, data_dir: Path, output_dir: Path, composed: Composed, days: int, written: str
) -> None:
    """RF-22, RF-20: CA-12 of E6-H2, the notice says both deadlines, and with the same days it is generated."""
    await _generate(user, data_dir, _reference_job_with_revision_days(days))

    assert _notices(user) == [_too_few_revision_days(written, 5)]
    assert _pdfs(output_dir) == []

    _write(user, "Plazo de cambios acordado (días laborables)", "5")
    assert _notices(user) == []
    _press_generate(user)

    await user.should_see(GENERATED)
    assert composed.contract.quote_summary.revision_days == 5


async def test_revision_days_that_the_hours_have_left_short_keep_the_contract_from_being_generated(
    user: User, data_dir: Path, output_dir: Path
) -> None:
    """RF-22, RF-20: CA-13 of E6-H2, the agreed 7 days are still there and the turnaround is 8."""
    _store(data_dir, _reference_job_with_revision_days(7))
    await user.open("/encargo/20260031")
    write_hours(user, 1, "140-110", Decimal(32))

    _press_generate(user)

    [deadlines] = user.find(JobDeadlines).elements
    assert texts(deadlines)[4:7:2] == ["8 días laborables", "7 días laborables"]
    assert _notices(user) == [_too_few_revision_days("7 días", 8)]
    assert _pdfs(output_dir) == []


async def test_a_rush_job_is_generated_with_fewer_revision_days_than_its_turnaround_agreed(
    user: User, data_dir: Path, composed: Composed
) -> None:
    """RF-22, RF-20, RF-19: CA-14 of E6-H2, the contract says no time for changes."""
    _store(data_dir, _reference_job_with_revision_days(4))
    await user.open("/encargo/20260031")
    press_rush_mark(user)

    _press_generate(user)

    await user.should_see(GENERATED)
    assert composed.contract.quote_summary.revision_days == 0
    assert "El tiempo para cambios es de" not in composed.text


REVISION_DAYS_LABEL = "Plazo de cambios acordado (días laborables)"
FIX_REVISION_DAYS = f"{NOT_READY} Corrige el plazo de cambios."


@pytest.mark.parametrize("left", [True, False], ids=["left", "not left"])
@pytest.mark.parametrize("agreed", [None, 4], ids=["none agreed", "too few agreed"])
async def test_revision_days_that_are_not_valid_are_told_to_be_corrected_and_nothing_else(
    user: User, data_dir: Path, output_dir: Path, agreed: int | None, left: bool
) -> None:
    """RF-22, RF-20: CA-9 of E6-H2. What the job says of the agreed days it still has is not told too."""
    job = reference_job()
    job.set_agreed_revision_days(agreed)
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    if left:
        _write(user, REVISION_DAYS_LABEL, "0")
    else:
        _fields(user, REVISION_DAYS_LABEL)[0].value = "0"

    _press_generate(user)

    assert _notices(user) == [FIX_REVISION_DAYS]
    assert _pdfs(output_dir) == []


@pytest.mark.parametrize("left", [True, False], ids=["left", "not left"])
async def test_revision_days_that_are_not_valid_do_not_count_once_the_job_is_rush(
    user: User, data_dir: Path, output_dir: Path, left: bool
) -> None:
    """RF-22, RF-20: CA-10 of E6-H2, the contract is generated and the 7 days agreed before are still there."""
    _store(data_dir, _reference_job_with_revision_days(7))
    await user.open("/encargo/20260031")
    if left:
        _write(user, REVISION_DAYS_LABEL, "0")
    else:
        _fields(user, REVISION_DAYS_LABEL)[0].value = "0"

    press_rush_mark(user)
    _press_generate(user)

    await user.should_see(GENERATED)
    assert _pdfs(output_dir) == [FILE_NAME]
    user.find(kind=ui.button, content="Poner en preparación").click()
    press_rush_mark(user)
    [deadlines] = user.find(JobDeadlines).elements
    assert texts(deadlines)[6] == "7 días laborables"
    assert _fields(user, REVISION_DAYS_LABEL)[0].value == "7"
