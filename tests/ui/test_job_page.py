"""The page of a job: its data, the changes made to them and the way back to the list."""

import asyncio
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.elements.mixins.value_element import ValueElement
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.calculation import contract_date
from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.formats import InvalidRateError, format_amount, format_date, format_rate
from contractmaker.domain.job import NOTE_MAX_LENGTH, Deliverable, Job, JobNotSavedError, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import ConfirmDialog, EmptyState, HoursField, Notice, RateField
from contractmaker.ui.deliverable_list import REMOVAL_QUESTION, DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.estimate import (
    HOURS_TOO_BIG,
    NO_WORK_ORDERS,
    RATE_TOO_BIG,
    DeliverableEstimate,
    EstimateLineRow,
    WorkOrderPicker,
)
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_list import JobList
from contractmaker.ui.job_page import JobPage
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.page_fields import PageFields
from contractmaker.ui.required_document_list import RequiredDocumentList
from contractmaker.ui.rush_mark import RushMark
from contractmaker.ui.theme import READ_ONLY_CLASS
from tests.reference_jobs import SOME_PDF, job_20240024, reference_job
from tests.ui.estimate_steps import field_of, rows, texts, write_rate

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
FIELDS = ("Cliente", "Proyecto", "Fecha de comienzo")
INVALID_DATE = "La fecha no existe. Escríbela como dd/mm/aaaa"
GENERATED_ON = "PDF generado el 01/02/2027. Para cambiar algo, vuelve a ponerlo en preparación."
REOPEN = "Poner en preparación"
NOT_REOPENED = (
    "El encargo no se ha puesto en preparación, porque no se ha podido guardar. "
    "Comprueba que se puede escribir en el directorio de datos."
)
CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."
NO_DELIVERABLES = "Este encargo aún no tiene entregables. Añade el primero desde el catálogo."
EXTERIOR = "Perspectiva peatonal exterior"
INTERIOR = "Perspectiva peatonal interior"
PLAN = "Perspectiva de planta con corte superior"
BATHROOM = "Vista de zona de baño"
PRIVATE = "Vista de zona privada"
NO_REQUIRED_DOCUMENTS = "Este encargo aún no pide documentación. Marca la que debe aportar el cliente."


def _store(data_dir: Path, *jobs: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    for job in jobs:
        repository.add(job)
    repository.close()


def _stored(data_dir: Path) -> tuple[str, str, date | None]:
    """The client, the project and the start date of the job 20260031 as they are on disk."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return job.client_name, job.project_name, job.start_date


def _stored_deliverables(data_dir: Path) -> list[tuple[str, str]]:
    """The short name and the note of each deliverable of the job 20260031 as they are on disk, in order."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return [(each.short_name, each.note) for each in job.deliverables]


def _sample_types() -> tuple[DeliverableType, ...]:
    """The deliverable types of the catalog that comes with the tool, which is the one these tests run with."""
    return load_configuration(None, SAMPLE_DIR).catalog.deliverable_types


def _shown_deliverables(user: User) -> list[str]:
    """The short names in the list of deliverables, from top to bottom."""
    [shown] = user.find(DeliverableList).elements
    names = {each.short_name for each in _sample_types()}
    return [each.text for each in shown.descendants() if isinstance(each, ui.label) and each.text in names]


def _job_with_notes(*notes: str) -> Job:
    """The job 20260031 with a deliverable of the same type for each note."""
    return Job(ContractNumber(2026, 31), deliverables=[Deliverable(INTERIOR, "...", note) for note in notes])


def _note_fields(user: User) -> list[ui.input]:
    """The note fields in the list of deliverables, from top to bottom."""
    [shown] = user.find(DeliverableList).elements
    return [each for each in shown.descendants() if isinstance(each, ui.input) and each.props["label"] == "Nota"]


def _shown_notes(user: User) -> list[str]:
    return [field.value for field in _note_fields(user)]


def _leave_note(user: User, position: int) -> None:
    UserInteraction(user, {_note_fields(user)[position]}, None).trigger("blur")


def _write_note(user: User, position: int, text: str) -> None:
    """Write the note of the deliverable in that position, counting from 0, and leave its field."""
    _note_fields(user)[position].value = text
    _leave_note(user, position)


def _remove(user: User, position: int) -> None:
    """Press the "Quitar" of the deliverable in that position, counting from 0."""
    [shown] = user.find(DeliverableList).elements
    # Not those of the work orders.
    of_rows = {each for row in shown.descendants() if isinstance(row, EstimateLineRow) for each in row.descendants()}
    buttons = [
        each
        for each in shown.descendants()
        if isinstance(each, ui.button) and each.text == "Quitar" and each not in of_rows
    ]
    UserInteraction(user, {buttons[position]}, None).click()


def _change_first(user: User, action: str) -> None:
    """Change the first deliverable: write its note ("note") or remove it ("removal")."""
    if action == "note":
        _write_note(user, 0, "Vista del pasillo")
    else:
        _remove(user, 0)


def _choose(user: User, short_name: str) -> None:
    [picker] = user.find(DeliverablePicker).elements
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    select.value = short_name


def _add(user: User, short_name: str) -> None:
    """Choose the type and press the button."""
    _choose(user, short_name)
    user.find(kind=ui.button, content="Añadir entregable").click()


def _field(user: User, label: str) -> ui.input:
    [field] = user.find(kind=ui.input, content=label).elements
    return field


def _leave(user: User, label: str) -> None:
    user.find(kind=ui.input, content=label).trigger("blur")


def _choose_in_the_calendar(user: User, day: str) -> None:
    """What Quasar sends when a day is pressed. Pressing the chosen one again sends null, which trigger() cannot send:
    an empty day leaves the field the same."""
    user.find(ui.date).trigger("update:model-value", day)


def _write(user: User, label: str, text: str) -> None:
    """Write the text in the field and leave it."""
    _field(user, label).value = text
    _leave(user, label)


def _count_saves(monkeypatch: pytest.MonkeyPatch) -> list[Job]:
    """Every job saved from now on."""
    saved: list[Job] = []
    original = SqliteJobRepository.save

    def save(repository: SqliteJobRepository, job: Job) -> None:
        original(repository, job)
        saved.append(job)

    monkeypatch.setattr(SqliteJobRepository, "save", save)
    return saved


def _refuse_to_save(monkeypatch: pytest.MonkeyPatch) -> list[Job]:
    """Make every save fail as with a data directory without write permission. Returns the jobs it was asked to save."""
    refused: list[Job] = []

    def save(repository: SqliteJobRepository, job: Job) -> None:
        refused.append(job)
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "save", save)
    return refused


async def test_the_page_of_a_job_shows_its_number_its_data_and_its_status(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: CA-1, the number, the client, the project and the start date empty, and "en preparación"."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))

    await user.open("/encargo/20260031")

    await user.should_see("Encargo 20260031")
    assert _status(user) == "en preparación"
    await user.should_see("← Encargos")
    assert [_field(user, label).value for label in FIELDS] == ["Interiorismos García", "", ""]


async def test_the_page_of_a_job_shows_its_project_and_its_start_date(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: the stored project is shown, and the start date written "dd/mm/aaaa"."""
    _store(
        data_dir,
        Job(ContractNumber(2026, 31), project_name="Reforma para baño estrecho", start_date=date(2027, 2, 5)),
    )

    await user.open("/encargo/20260031")

    assert [_field(user, label).value for label in FIELDS] == ["", "Reforma para baño estrecho", "05/02/2027"]


async def test_the_contract_number_is_text_and_is_in_no_field(user: User, data_dir: Path) -> None:
    """RF-7, RF-2: CA-8, the number is in the title of the page and there is no field to change it."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")

    await user.should_see("Encargo 20260031")
    fields = user.find(kind=ui.input).elements
    # The three data of the job and the revision days agreed with the client.
    assert len(fields) == 4
    assert not [field for field in fields if "20260031" in field.value]


@pytest.mark.parametrize("number", ["20269999", "abc", "31", "2026_0031", "020260031", "+20260031"])
async def test_a_number_that_does_not_exist_says_so_with_the_way_back(user: User, data_dir: Path, number: str) -> None:
    """RF-7, RNF-10: a number with no job, a text, a number that is not a contract number and one written otherwise
    than its 8 digits say in Spanish that the job does not exist, with no fields and with the link to the list."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))

    await user.open(f"/encargo/{number}")

    await user.should_see(f"No existe el encargo {number}.")
    assert len(user.find(EmptyState).elements) == 1
    await user.should_not_see(kind=ui.input)
    user.find("← Encargos").trigger("click")
    await user.should_see("Preparación de ofertas y contratos")


async def test_the_way_back_of_a_job_goes_to_the_list(user: User, data_dir: Path) -> None:
    """RF-7: "← Encargos" shows the list of jobs."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    user.find("← Encargos").trigger("click")

    await user.should_see("Preparación de ofertas y contratos")


async def test_the_page_of_a_job_with_a_pdf_says_so(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: the status shown is that of the job."""
    generated = Job(ContractNumber(2026, 31))
    generated.mark_pdf_generated(SOME_PDF)
    _store(data_dir, generated)

    await user.open("/encargo/20260031")

    assert _status(user) == "PDF generado"


async def test_a_change_is_saved_on_leaving_the_field_and_is_in_the_list(user: User, data_dir: Path) -> None:
    """RF-7, RNF-7: CA-2, the client is corrected and the project written; each is saved on leaving its field, saying
    nothing, and the list shows both."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos Garcia"))
    await user.open("/encargo/20260031")

    _write(user, "Cliente", "Interiorismos García")
    assert _stored(data_dir) == ("Interiorismos García", "", None)
    _write(user, "Proyecto", "Reforma para baño estrecho")
    assert _stored(data_dir) == ("Interiorismos García", "Reforma para baño estrecho", None)
    assert not user.notify.messages

    user.find("← Encargos").trigger("click")
    await user.should_see("Preparación de ofertas y contratos")
    [job_list] = user.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    assert [(row["client"], row["project"]) for row in table.rows] == [
        ("Interiorismos García", "Reforma para baño estrecho")
    ]


async def test_the_project_can_be_left_empty(user: User, data_dir: Path) -> None:
    """RF-7, RF-1: a deleted project is saved empty."""
    _store(data_dir, Job(ContractNumber(2026, 31), project_name="Reforma para baño estrecho"))
    await user.open("/encargo/20260031")

    _write(user, "Proyecto", "")

    assert _stored(data_dir) == ("", "", None)


async def test_a_datum_of_only_spaces_is_left_empty(user: User, data_dir: Path) -> None:
    """RF-7, RF-1: CA-4, the spaces at the ends are taken away, also from the field."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")

    _write(user, "Cliente", "   ")

    assert _field(user, "Cliente").value == ""
    assert _stored(data_dir) == ("", "", None)

    _write(user, "Proyecto", "  Ático ")

    assert _field(user, "Proyecto").value == "Ático"
    assert _stored(data_dir) == ("", "Ático", None)


async def test_leaving_a_field_without_changing_it_saves_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-7, RF-43, RNF-7: only a change is saved, also after one has been saved; a date that does not exist is not
    one."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    saved = _count_saves(monkeypatch)
    await user.open("/encargo/20260031")

    for label in FIELDS:
        _leave(user, label)
    assert saved == []

    _write(user, "Cliente", "Estudio Martín")
    _leave(user, "Cliente")
    assert len(saved) == 1

    _write(user, "Fecha de comienzo", "31/02/2027")
    assert len(saved) == 1


async def test_changes_made_in_two_tabs_are_both_kept(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-7, RNF-7: CA-11, one tab changes the client and another the project of the same job."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos Garcia"))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")

    _write(user, "Cliente", "Interiorismos García")
    _write(other, "Proyecto", "Reforma para baño estrecho")

    assert _stored(data_dir) == ("Interiorismos García", "Reforma para baño estrecho", None)


async def test_a_tab_with_an_old_datum_does_not_bring_it_back(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-7, RNF-7, ADR-0016: CA-11, leaving the field that still shows the client of before, without changing it,
    and then changing the project keeps the client corrected in the other tab."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos Garcia"))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    _write(user, "Cliente", "Interiorismos García")

    assert _field(other, "Cliente").value == "Interiorismos Garcia"
    _leave(other, "Cliente")
    _write(other, "Proyecto", "Reforma para baño estrecho")

    assert _stored(data_dir) == ("Interiorismos García", "Reforma para baño estrecho", None)


async def test_the_designer_is_told_when_a_change_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-7, RNF-10, ADR-0018: CA-10, the notice says so in Spanish, the client stays in its field and the error goes
    to the log."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")
    await user.should_not_see(CHANGE_NOT_SAVED)

    _write(user, "Cliente", "Estudio Martín")

    await user.should_see(CHANGE_NOT_SAVED)
    assert _field(user, "Cliente").value == "Estudio Martín"
    assert _stored(data_dir) == ("Interiorismos García", "", None)
    assert not user.notify.messages
    [record] = [record for record in caplog.records if record.name == "contractmaker.ui.job_saver"]
    assert record.exc_info is not None
    assert record.exc_info[0] is JobNotSavedError


async def test_the_page_has_one_notice_of_a_change_not_saved_for_all_of_it(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7: the notice is one, and a direct child of the page: inside a shorter container, it would not stay in sight
    when the page scrolls."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")

    _write(user, "Cliente", "Estudio Martín")

    [notice] = user.find(Notice).elements
    [saver] = user.find(JobSaver).elements
    [page] = user.find(JobPage).elements
    assert notice.parent_slot is not None
    assert notice.parent_slot.parent is saver
    assert saver.parent_slot is not None
    assert saver.parent_slot.parent is page
    # z-10 keeps it above the fields, which would otherwise be drawn over it when they scroll under it.
    assert {"sticky", "top-0", "z-10"} <= set(saver.classes)


@pytest.mark.parametrize("label", FIELDS)
async def test_a_change_not_saved_is_saved_on_leaving_any_field(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, label: str
) -> None:
    """RNF-7: leaving any field, without changing it, tries again; once saved, the notice goes and nothing else is
    saved."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write(user, "Cliente", "Estudio Martín")
    [notice] = user.find(Notice).elements
    saved = _count_saves(monkeypatch)

    _leave(user, label)

    assert not notice.visible
    assert _stored(data_dir) == ("Estudio Martín", "", None)
    _leave(user, label)
    assert len(saved) == 1


async def test_a_change_that_still_cannot_be_saved_keeps_the_notice(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7: each attempt that fails leaves the notice, and the next leaving of a field tries once more."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    refused = _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")
    _write(user, "Cliente", "Estudio Martín")

    _leave(user, "Proyecto")
    _leave(user, "Proyecto")

    assert len(refused) == 3
    await user.should_see(CHANGE_NOT_SAVED)


async def test_a_bug_when_saving_a_change_is_not_reported_as_a_change_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-7, ADR-0018: a programming error is not blamed on the data directory and comes out as an error."""

    def fail(repository: SqliteJobRepository, job: Job) -> None:
        raise RuntimeError("a bug")

    monkeypatch.setattr(SqliteJobRepository, "save", fail)
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _write(user, "Cliente", "Estudio Martín")

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert [record.levelname for record in caplog.records if record.exc_info] == ["ERROR"]
    # The error was expected: without this, the fixture would fail the test for it.
    caplog.clear()


async def test_the_start_date_is_saved_on_leaving_its_field(user: User, data_dir: Path) -> None:
    """RF-7, RF-43: CA-5, the date is written once it is known."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _write(user, "Fecha de comienzo", "05/02/2027")

    assert _stored(data_dir) == ("", "", date(2027, 2, 5))
    assert _field(user, "Fecha de comienzo").value == "05/02/2027"


async def test_the_start_date_of_before_can_be_written_again(user: User, data_dir: Path) -> None:
    """RF-7, RF-43: after a change is saved, writing the date of before is a new change and is saved too."""
    _store(data_dir, Job(ContractNumber(2026, 31), start_date=date(2027, 2, 5)))
    await user.open("/encargo/20260031")
    _write(user, "Fecha de comienzo", "13/02/2027")

    _write(user, "Fecha de comienzo", "05/02/2027")

    assert _stored(data_dir) == ("", "", date(2027, 2, 5))


async def test_the_project_and_the_start_date_can_be_left_empty(user: User, data_dir: Path) -> None:
    """RF-7, RF-43: CA-3, both are deleted and saved empty, with no error."""
    _store(
        data_dir,
        Job(ContractNumber(2026, 31), project_name="Reforma para baño estrecho", start_date=date(2027, 2, 5)),
    )
    await user.open("/encargo/20260031")

    _write(user, "Proyecto", "")
    _write(user, "Fecha de comienzo", "")

    assert _stored(data_dir) == ("", "", None)
    assert _field(user, "Fecha de comienzo").error is None


@pytest.mark.parametrize("text", ["31/02/2027", "05/02"])
async def test_a_wrong_start_date_is_not_saved_and_the_one_before_is_kept(
    user: User, data_dir: Path, text: str
) -> None:
    """RF-43, RNF-10: CA-6, a date that does not exist, or a date half written, shows its error in Spanish and stays in
    the field; the job keeps 05/02/2027. Writing it again takes the error away."""
    _store(data_dir, Job(ContractNumber(2026, 31), start_date=date(2027, 2, 5)))
    await user.open("/encargo/20260031")
    start_date = _field(user, "Fecha de comienzo")

    _write(user, "Fecha de comienzo", text)

    assert (start_date.error, start_date.value) == (INVALID_DATE, text)
    assert _stored(data_dir) == ("", "", date(2027, 2, 5))

    _write(user, "Fecha de comienzo", "05/02/2027")

    assert start_date.error is None
    assert _stored(data_dir) == ("", "", date(2027, 2, 5))


async def test_a_wrong_start_date_is_not_taken_when_another_datum_is_changed(user: User, data_dir: Path) -> None:
    """RF-7, RF-43: the job that is saved for a change of the client still has the date of before."""
    _store(data_dir, Job(ContractNumber(2026, 31), start_date=date(2027, 2, 5)))
    await user.open("/encargo/20260031")

    _write(user, "Fecha de comienzo", "31/02/2027")
    _write(user, "Cliente", "Estudio Martín")

    assert _stored(data_dir) == ("Estudio Martín", "", date(2027, 2, 5))


async def test_a_start_date_before_today_is_saved_without_a_warning(user: User, data_dir: Path) -> None:
    """RF-43: CA-7, 01/12/2026 is before today and it is saved, with no error and no warning."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _write(user, "Fecha de comienzo", "01/12/2026")

    assert _stored(data_dir) == ("", "", date(2026, 12, 1))
    assert _field(user, "Fecha de comienzo").error is None
    await user.should_not_see(kind=Notice)
    assert not user.notify.messages


async def test_a_day_chosen_in_the_calendar_is_saved_without_leaving_the_field(user: User, data_dir: Path) -> None:
    """RF-7, RF-43: the day is saved when it is chosen; pressing it again leaves the job without a date."""
    _store(data_dir, Job(ContractNumber(2026, 31), start_date=date(2027, 2, 5)))
    await user.open("/encargo/20260031")

    _choose_in_the_calendar(user, "13/02/2027")

    assert _stored(data_dir) == ("", "", date(2027, 2, 13))

    _choose_in_the_calendar(user, "")

    assert _stored(data_dir) == ("", "", None)
    assert _field(user, "Fecha de comienzo").error is None


async def test_a_tab_with_an_old_start_date_does_not_bring_it_back(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-7, RNF-7, ADR-0016: leaving the date field that still shows the date of before, without changing it, keeps
    the one written in the other tab."""
    _store(data_dir, Job(ContractNumber(2026, 31), start_date=date(2027, 2, 5)))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    _write(user, "Fecha de comienzo", "13/02/2027")

    assert _field(other, "Fecha de comienzo").value == "05/02/2027"
    _leave(other, "Fecha de comienzo")

    assert _stored(data_dir) == ("", "", date(2027, 2, 13))


async def test_a_change_not_saved_is_tried_again_on_leaving_a_wrong_date(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, RF-43: leaving any field tries again, also the date field with a date that does not exist."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write(user, "Cliente", "Estudio Martín")

    _write(user, "Fecha de comienzo", "31/02/2027")

    assert _stored(data_dir) == ("Estudio Martín", "", None)
    assert _field(user, "Fecha de comienzo").error == INVALID_DATE


async def test_a_job_without_deliverables_says_so(user: User, data_dir: Path) -> None:
    """RF-9, RNF-10: what is missing and where it is added, with no type chosen; not once it has one."""
    _store(data_dir, Job(ContractNumber(2026, 31)))

    await user.open("/encargo/20260031")

    await user.should_see(NO_DELIVERABLES)
    assert _shown_deliverables(user) == []
    [button] = user.find(kind=ui.button, content="Añadir entregable").elements
    assert not button.enabled

    _add(user, INTERIOR)

    await user.should_not_see(NO_DELIVERABLES)


async def test_a_deliverable_of_the_catalog_is_added_and_saved(user: User, data_dir: Path) -> None:
    """RF-9, RNF-7: CA-1, it is shown and saved on pressing the button, without a note and saying nothing."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _add(user, INTERIOR)

    assert _shown_deliverables(user) == [INTERIOR]
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]
    assert not user.notify.messages


async def test_the_same_type_can_be_added_again(user: User, data_dir: Path) -> None:
    """RF-9: CA-2, the job has two deliverables of the same type, also when it is opened again."""
    _store(data_dir, Job(ContractNumber(2026, 31), deliverables=[Deliverable(INTERIOR, "...")]))
    await user.open("/encargo/20260031")

    _add(user, INTERIOR)

    assert _shown_deliverables(user) == [INTERIOR, INTERIOR]
    assert _stored_deliverables(data_dir) == [(INTERIOR, ""), (INTERIOR, "")]
    await user.open("/encargo/20260031")
    assert _shown_deliverables(user) == [INTERIOR, INTERIOR]


async def test_the_deliverables_are_shown_in_the_order_they_are_added(user: User, data_dir: Path) -> None:
    """RF-9: CA-8, not in the order of the catalog, nor in the alphabetical one; also when the job is opened again."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    order = [EXTERIOR, PLAN, INTERIOR]

    for short_name in order:
        _add(user, short_name)

    assert _shown_deliverables(user) == order
    assert _stored_deliverables(data_dir) == [(short_name, "") for short_name in order]
    await user.open("/encargo/20260031")
    assert _shown_deliverables(user) == order


async def test_the_8_types_can_be_chosen_each_with_its_description(user: User, data_dir: Path) -> None:
    """RF-9, RF-32, RNF-10: CA-7, with nothing configured, the 8 types of the sample catalog in its order; choosing
    them one after the other adds none."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    types = _sample_types()
    [select] = user.find(ui.select).elements

    assert len(types) == 8
    assert select.options == [each.short_name for each in types]
    for each in types:
        _choose(user, each.short_name)
        await user.should_see(each.description)

    assert _shown_deliverables(user) == []
    assert _stored_deliverables(data_dir) == []


async def test_the_designer_is_told_when_a_deliverable_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-9, RNF-7, RNF-10, ADR-0018: CA-10, the notice says so in Spanish and the deliverable is still shown."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")

    _add(user, INTERIOR)

    await user.should_see(CHANGE_NOT_SAVED)
    assert _shown_deliverables(user) == [INTERIOR]
    assert _stored_deliverables(data_dir) == []


async def test_leaving_a_datum_saves_the_pending_deliverable(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-9, RNF-7: once it can be written again, leaving the client without changing it saves the deliverable and
    takes the notice away."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _add(user, INTERIOR)
    await user.should_see(CHANGE_NOT_SAVED)

    _leave(user, "Cliente")

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]


async def test_adding_a_deliverable_saves_the_pending_datum(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-9, RNF-7: the other way round, a deliverable that is saved takes the pending client with it and takes the
    notice away."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write(user, "Cliente", "Estudio Martín")

    _add(user, INTERIOR)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored(data_dir) == ("Estudio Martín", "", None)
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]


async def test_deliverables_added_in_two_tabs_are_both_kept(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-9, RNF-7, ADR-0016: each tab adds one to the same job, and the one that adds last shows both, in
    order; adding another there does not repeat the rows it already had."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")

    _add(user, INTERIOR)
    _add(other, EXTERIOR)

    assert _stored_deliverables(data_dir) == [(INTERIOR, ""), (EXTERIOR, "")]
    assert _shown_deliverables(other) == [INTERIOR, EXTERIOR]

    _add(other, PLAN)

    assert _shown_deliverables(other) == [INTERIOR, EXTERIOR, PLAN]


async def test_each_deliverable_keeps_its_own_note(user: User, data_dir: Path) -> None:
    """RF-10, RNF-7: CA-3, the notes of two of the same type are saved on leaving each field, saying nothing, and are
    shown when the job is opened again."""
    _store(data_dir, _job_with_notes("", ""))
    await user.open("/encargo/20260031")

    _write_note(user, 0, BATHROOM)
    assert _stored_deliverables(data_dir) == [(INTERIOR, BATHROOM), (INTERIOR, "")]
    _write_note(user, 1, PRIVATE)

    assert _stored_deliverables(data_dir) == [(INTERIOR, BATHROOM), (INTERIOR, PRIVATE)]
    assert not user.notify.messages
    await user.open("/encargo/20260031")
    assert _shown_notes(user) == [BATHROOM, PRIVATE]


async def test_a_note_of_only_spaces_is_none(user: User, data_dir: Path) -> None:
    """RF-10: CA-4, one left without writing and another with only spaces have no note; the field is left empty."""
    _store(data_dir, _job_with_notes("", ""))
    await user.open("/encargo/20260031")

    _leave_note(user, 0)
    _write_note(user, 1, "   ")

    assert _shown_notes(user) == ["", ""]
    assert _stored_deliverables(data_dir) == [(INTERIOR, ""), (INTERIOR, "")]
    await user.open("/encargo/20260031")
    assert _shown_notes(user) == ["", ""]


async def test_a_note_of_140_characters_is_saved_whole_and_the_field_takes_no_more(user: User, data_dir: Path) -> None:
    """RF-10: CA-5, the browser is who does not let the character 141 be written, with the limit of the field."""
    _store(data_dir, _job_with_notes(""))
    await user.open("/encargo/20260031")
    note = "ñ" * 140

    _write_note(user, 0, note)

    assert _stored_deliverables(data_dir) == [(INTERIOR, note)]
    [field] = _note_fields(user)
    assert NOTE_MAX_LENGTH == 140
    assert int(field.props["maxlength"]) == NOTE_MAX_LENGTH


async def test_leaving_a_note_without_changing_it_saves_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-10, RNF-7: only a change is saved."""
    _store(data_dir, _job_with_notes(BATHROOM))
    saved = _count_saves(monkeypatch)
    await user.open("/encargo/20260031")

    _leave_note(user, 0)

    assert saved == []


async def test_the_designer_is_told_when_a_note_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-10, RNF-7, RNF-10, ADR-0018: the notice says so and the note stays in its field; leaving it again, once it can
    be written, saves it and takes the notice away."""
    _store(data_dir, _job_with_notes(""))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write_note(user, 0, BATHROOM)
        await user.should_see(CHANGE_NOT_SAVED)
        assert _shown_notes(user) == [BATHROOM]
        assert _stored_deliverables(data_dir) == [(INTERIOR, "")]

    _leave_note(user, 0)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored_deliverables(data_dir) == [(INTERIOR, BATHROOM)]


async def test_removing_a_deliverable_takes_only_that_one(user: User, data_dir: Path) -> None:
    """RF-11, RNF-7: CA-6, of two of the same type, the one removed goes and the other keeps its note, with no question
    and saying nothing; also when the job is opened again."""
    _store(data_dir, _job_with_notes(BATHROOM, PRIVATE))
    await user.open("/encargo/20260031")

    _remove(user, 0)

    assert _shown_deliverables(user) == [INTERIOR]
    assert _shown_notes(user) == [PRIVATE]
    assert _stored_deliverables(data_dir) == [(INTERIOR, PRIVATE)]
    assert not user.notify.messages
    await user.open("/encargo/20260031")
    assert _shown_notes(user) == [PRIVATE]


async def test_removing_one_in_the_middle_keeps_the_order_of_the_others(user: User, data_dir: Path) -> None:
    """RF-11, RF-9: the others stay as they were, and one added afterwards goes at the end."""
    _store(data_dir, _job_with_notes("1", "2", "3"))
    await user.open("/encargo/20260031")

    _remove(user, 1)
    _add(user, EXTERIOR)

    assert _shown_deliverables(user) == [INTERIOR, INTERIOR, EXTERIOR]
    assert _shown_notes(user) == ["1", "3", ""]
    assert _stored_deliverables(data_dir) == [(INTERIOR, "1"), (INTERIOR, "3"), (EXTERIOR, "")]


async def test_removing_the_last_deliverable_says_there_are_none(user: User, data_dir: Path) -> None:
    """RF-11, RNF-10: the job without deliverables says so again."""
    _store(data_dir, _job_with_notes(BATHROOM))
    await user.open("/encargo/20260031")
    await user.should_not_see(NO_DELIVERABLES)

    _remove(user, 0)

    await user.should_see(NO_DELIVERABLES)
    assert _stored_deliverables(data_dir) == []


async def test_the_second_click_of_a_double_click_does_not_remove_the_next_one(user: User, data_dir: Path) -> None:
    """RF-11: the row below moves under the pointer, so the browser does not send that click: the filter is checked
    here, and what it does, by hand in the browser."""
    _store(data_dir, _job_with_notes(BATHROOM, PRIVATE))
    await user.open("/encargo/20260031")

    for button in user.find(kind=ui.button, content="Quitar").elements:
        [click] = [each for each in button._event_listeners.values() if each.type == "click"]
        assert click.js_handler == "(e) => { if (e.detail < 2) emit(); }"


@pytest.mark.parametrize("click_first", [True, False])
async def test_removing_a_deliverable_keeps_the_note_just_written_in_another(
    user: User, data_dir: Path, click_first: bool
) -> None:
    """RF-11, RF-10, RNF-7: the note is written and "Quitar" pressed without leaving its field before; the browser may
    send the click before or after the leaving of the field."""
    _store(data_dir, _job_with_notes(BATHROOM, ""))
    await user.open("/encargo/20260031")
    written = _note_fields(user)[1]
    written.value = PRIVATE
    leaving = UserInteraction(user, {written}, None)

    if click_first:
        _remove(user, 0)
        leaving.trigger("blur")
    else:
        leaving.trigger("blur")
        _remove(user, 0)

    assert _note_fields(user) == [written]
    assert _shown_notes(user) == [PRIVATE]
    assert _stored_deliverables(data_dir) == [(INTERIOR, PRIVATE)]


async def test_the_designer_is_told_when_a_removal_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-11, RNF-7, RNF-10, ADR-0018: the notice says so and the deliverable is not shown; once it can be written,
    leaving another field saves the removal."""
    _store(data_dir, _job_with_notes(BATHROOM, PRIVATE))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove(user, 0)
        await user.should_see(CHANGE_NOT_SAVED)
        assert _shown_notes(user) == [PRIVATE]
        assert _stored_deliverables(data_dir) == [(INTERIOR, BATHROOM), (INTERIOR, PRIVATE)]

    _leave_note(user, 0)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored_deliverables(data_dir) == [(INTERIOR, PRIVATE)]


@pytest.mark.parametrize("action", ["note", "removal"])
async def test_a_deliverable_removed_in_another_tab_goes_when_it_is_changed(
    user: User, create_user: Callable[[], User], data_dir: Path, action: str
) -> None:
    """RF-10, RF-11, RNF-7, ADR-0016: writing the note of one already removed in the other tab, or removing it, takes
    its row away and does not touch the one that is left, of the same type."""
    _store(data_dir, _job_with_notes(BATHROOM, PRIVATE))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    _remove(user, 0)
    assert _shown_notes(other) == [BATHROOM, PRIVATE]

    _change_first(other, action)

    assert _shown_notes(other) == [PRIVATE]
    assert _stored_deliverables(data_dir) == [(INTERIOR, PRIVATE)]


@pytest.mark.parametrize("action", ["note", "removal"])
async def test_a_removal_not_saved_in_another_tab_is_saved_or_told_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    """RF-10, RF-11, RNF-7: the row goes, so this tab has to say it too if it still cannot be saved; once it can, it is
    saved."""
    _store(data_dir, _job_with_notes(BATHROOM, PRIVATE))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove(user, 0)
        await other.should_not_see(CHANGE_NOT_SAVED)

        _change_first(other, action)

        await other.should_see(CHANGE_NOT_SAVED)
        assert len(_stored_deliverables(data_dir)) == 2

    _leave_note(other, 0)

    await other.should_not_see(CHANGE_NOT_SAVED)
    assert _shown_notes(other) == [PRIVATE]
    assert _stored_deliverables(data_dir) == [(INTERIOR, PRIVATE)]


def _sample_documents() -> tuple[RequiredDocumentType, ...]:
    """The kinds of documentation of the catalog that comes with the tool: the plan, the elevation, the materials, the
    plumbing, the furniture and the doors and windows."""
    return load_configuration(None, SAMPLE_DIR).catalog.required_document_types


def _job_asking_for(*positions: int) -> Job:
    """The job 20260031 asking for the sample kinds in those positions, counted from 1."""
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    for position in positions:
        job.add_required_document(_sample_documents()[position - 1])
    return job


def _stored_documents(data_dir: Path) -> list[int]:
    """The positions of the documents of the job 20260031 as they are on disk, in order."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return [each.catalog_position for each in job.required_documents]


def _checkboxes(user: User) -> list[ui.checkbox]:
    [shown] = user.find(RequiredDocumentList).elements
    return [each for each in shown.descendants() if isinstance(each, ui.checkbox)]


def _checked(user: User) -> list[int]:
    """The positions of the boxes that are checked, counted from 1."""
    return [position for position, box in enumerate(_checkboxes(user), start=1) if box.value]


def _press(user: User, position: int) -> None:
    """Press the checkbox in that position, counted from 1."""
    UserInteraction(user, {_checkboxes(user)[position - 1]}, None).click()


async def test_the_6_kinds_of_documentation_are_offered_with_their_whole_descriptions(
    user: User, data_dir: Path
) -> None:
    """RF-12, RF-32, RNF-10: CA-6 and CA-7, with nothing configured, the 6 kinds of the sample catalog in its order, none
    checked, each with its whole description; the longest has 248 characters."""
    _store(data_dir, Job(ContractNumber(2026, 31)))

    await user.open("/encargo/20260031")

    documents = _sample_documents()
    assert [box.text for box in _checkboxes(user)] == [each.description for each in documents]
    assert len(documents) == 6
    assert max(len(box.text) for box in _checkboxes(user)) == 248
    assert _checked(user) == []
    await user.should_see(NO_REQUIRED_DOCUMENTS)


async def test_a_checked_document_is_saved_and_is_there_when_the_job_is_opened_again(
    user: User, data_dir: Path
) -> None:
    """RF-12, RNF-7: CA-1 and CA-2, checking a kind saves it, saying nothing; on opening again it is checked, once."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _press(user, 1)

    assert _stored_documents(data_dir) == [1]
    assert not user.notify.messages
    await user.should_not_see(NO_REQUIRED_DOCUMENTS)
    await user.open("/encargo/20260031")
    assert _checked(user) == [1]
    assert [box.text for box in _checkboxes(user)].count(_sample_documents()[0].description) == 1
    assert len(_checkboxes(user)) == 6


async def test_an_unchecked_document_is_removed_and_can_be_checked_again(user: User, data_dir: Path) -> None:
    """RF-12, RNF-7: CA-3 and CA-4, of the plan and the elevation, unchecking the plan leaves the elevation; checking it
    again asks for it once; also when the job is opened again."""
    _store(data_dir, _job_asking_for(1, 2))
    await user.open("/encargo/20260031")

    _press(user, 1)

    assert _stored_documents(data_dir) == [2]
    await user.open("/encargo/20260031")
    assert _checked(user) == [2]

    _press(user, 1)

    assert _stored_documents(data_dir) == [1, 2]
    await user.open("/encargo/20260031")
    assert _checked(user) == [1, 2]


async def test_the_documentation_is_kept_in_the_order_of_the_catalog(user: User, data_dir: Path) -> None:
    """RF-12: CA-5, checking the doors and windows, then the elevation and then the plan, the job asks for the plan, the
    elevation and the doors and windows."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    for position in (6, 2, 1):
        _press(user, position)

    assert _stored_documents(data_dir) == [1, 2, 6]
    await user.open("/encargo/20260031")
    assert _checked(user) == [1, 2, 6]


async def test_a_document_that_is_no_longer_in_the_catalog_can_be_removed_from_the_page(
    user: User, data_dir: Path
) -> None:
    """RF-12, RF-39: it is shown checked among the 6 of the catalog, and unchecking it takes it away from the job."""
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(RequiredDocumentType("Fotografías del estado actual.", 2))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    assert [box.text for box in _checkboxes(user)][1] == "Fotografías del estado actual."
    assert (_checked(user), len(_checkboxes(user))) == ([2], 7)

    _press(user, 2)

    assert (_checked(user), len(_checkboxes(user))) == ([], 6)
    assert _stored_documents(data_dir) == []


async def test_the_designer_is_told_when_a_document_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-12, RNF-7, RNF-10, ADR-0018: CA-9, the notice says so in Spanish and the box stays checked."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")

    _press(user, 1)

    await user.should_see(CHANGE_NOT_SAVED)
    assert _checked(user) == [1]
    assert _stored_documents(data_dir) == []


async def test_checking_a_document_saves_the_pending_datum(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-12, RNF-7: a document that is saved takes the pending client with it and takes the notice away."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write(user, "Cliente", "Estudio Martín")
    await user.should_see(CHANGE_NOT_SAVED)

    _press(user, 1)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored(data_dir) == ("Estudio Martín", "", None)
    assert _stored_documents(data_dir) == [1]


async def _open_twice(user: User, create_user: Callable[[], User]) -> User:
    """The page of the job 20260031 in two tabs. Returns the second one."""
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    return other


async def test_documents_checked_in_two_tabs_are_both_kept(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-12, RNF-7, ADR-0016: each tab checks a different one, and the one that checks last shows both."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    other = await _open_twice(user, create_user)

    _press(user, 1)
    _press(other, 2)

    assert _stored_documents(data_dir) == [1, 2]
    assert _checked(other) == [1, 2]


async def test_checking_a_document_already_checked_in_another_tab_asks_for_it_once(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-12, RNF-7, ADR-0016: the second tab still shows it unchecked; after checking it there, it stays checked."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    other = await _open_twice(user, create_user)
    _press(user, 1)
    assert _checked(other) == []

    _press(other, 1)

    assert _checked(other) == [1]
    assert _stored_documents(data_dir) == [1]


async def test_unchecking_a_document_already_unchecked_in_another_tab_leaves_the_others(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-12, RNF-7, ADR-0016: the second tab still shows it checked; unchecking it there changes nothing else."""
    _store(data_dir, _job_asking_for(1, 2))
    other = await _open_twice(user, create_user)
    _press(user, 1)
    assert _checked(other) == [1, 2]

    _press(other, 1)

    assert _checked(other) == [2]
    assert _stored_documents(data_dir) == [2]


@pytest.mark.parametrize("position", [1, 2], ids=["the same one", "another one"])
async def test_a_document_not_saved_in_another_tab_is_saved_or_told_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch, position: int
) -> None:
    """RF-12, RNF-7: if what the other tab checked still cannot be saved, this one says so too, also when pressing the
    same box there changes nothing in the job."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    other = await _open_twice(user, create_user)
    _refuse_to_save(monkeypatch)
    _press(user, 1)
    await other.should_not_see(CHANGE_NOT_SAVED)

    _press(other, position)

    await other.should_see(CHANGE_NOT_SAVED)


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


def _hours_fields(user: User, deliverable: int) -> dict[str, ui.input]:
    """The fields of the hours of the deliverable in that position, counting from 0, by the code of their work order."""
    [shown] = user.find(DeliverableList).elements
    estimate = [each for each in shown.descendants() if isinstance(each, DeliverableEstimate)][deliverable]
    return {
        texts(row)[0]: field_of(row, HoursField) for row in estimate.descendants() if isinstance(row, EstimateLineRow)
    }


def _shown_estimates(user: User) -> list[list[list[str]]]:
    """For each deliverable, from top to bottom, its work orders: code, description, hours, rate and amount."""
    [shown] = user.find(DeliverableList).elements
    estimates = []
    for estimate in shown.descendants():
        if isinstance(estimate, DeliverableEstimate):
            rows = []
            for row in estimate.descendants():
                if isinstance(row, EstimateLineRow):
                    code, description, amount = texts(row)
                    hours = field_of(row, HoursField).value or ""
                    rate = f"{field_of(row, RateField).value} €/h"
                    rows.append([code, description, hours, rate, amount])
            estimates.append(rows)
    return estimates


def _stored_lines(data_dir: Path) -> list[list[tuple[str, Decimal]]]:
    """The work orders of each deliverable of the job 20260031 as they are on disk, with their hours."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return [[(line.work_order.code, line.hours) for line in each.estimate_lines] for each in job.deliverables]


def _stored_rate(data_dir: Path, code: str) -> Decimal:
    """The rate on disk of the work order with that code in the first deliverable of the job 20260031."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return next(line.work_order.rate for line in job.deliverables[0].estimate_lines if line.work_order.code == code)


def _deliverable_with_hours(hours: dict[str, str]) -> Job:
    """The job 20260031 with an interior perspective of the example catalog, with those hours."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(next(each for each in _sample_types() if each.short_name == INTERIOR))
    for code, text in hours.items():
        job.set_hours(deliverable, code, Decimal(text))
    return job


async def test_a_new_deliverable_brings_the_default_work_orders_of_its_type_without_hours(
    user: User, data_dir: Path
) -> None:
    """RF-41, RF-21, RF-35, RNF-7: CA-1, the 140-100 to the 140-111 in the order of the catalog, each at 0,00 € and the
    deliverable too, also saved and when the job is opened again."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _add(user, INTERIOR)

    codes = [f"140-{number}" for number in range(100, 112)]
    [rows] = _shown_estimates(user)
    assert [row[0] for row in rows] == codes
    assert rows[0][:2] == ["140-100", "Render - Dirección creativa"]
    assert rows[-1][:2] == ["140-111", "Render – Postproducción y generación de entregables"]
    assert all(row[2] == "" and row[4] == "0,00 €" for row in rows)
    assert _stored_lines(data_dir) == [[(code, Decimal(0)) for code in codes]]
    await user.open("/encargo/20260031")
    [reopened] = _shown_estimates(user)
    assert reopened == rows


@pytest.fixture
def own_catalog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer, where the plan with a top cut lists the 140-110 before the 140-100."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    start = text.index(f'nombre_corto = "{PLAN}"')
    habituales = text.index("ordenes_habituales = [", start)
    end = text.index("]\n", habituales) + 2
    own_dir = tmp_path / "config"
    own_dir.mkdir()
    (own_dir / "catalogos.toml").write_text(
        text[:habituales] + 'ordenes_habituales = ["140-110", "140-100"]\n' + text[end:], encoding="utf-8"
    )
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))


async def test_the_work_orders_are_those_of_the_catalog_file_in_the_order_of_the_catalog(
    own_catalog: None, user: User, data_dir: Path
) -> None:
    """RF-41, RF-21: CA-2, a plan with a top cut that lists only the 140-110 and the 140-100 brings those two, with
    the 140-100 first because it comes first in the catalog."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _add(user, PLAN)

    [rows] = _shown_estimates(user)
    assert [row[0] for row in rows] == ["140-100", "140-110"]
    assert all(row[2] == "" for row in rows)
    assert _stored_lines(data_dir) == [[("140-100", Decimal(0)), ("140-110", Decimal(0))]]


async def test_the_breakdown_of_a_deliverable_is_seen_in_the_job(user: User, data_dir: Path) -> None:
    """RF-21, RF-35: CA-7, with the hours of the 4K bathroom, the 140-110 "Render – Renderizado" shows 8 hours, 7,00 €/h and
    56,00 € and the deliverable, 117,60 €."""
    _store(data_dir, _deliverable_with_hours(BATHROOM_4K))

    await user.open("/encargo/20260031")

    [rows] = _shown_estimates(user)
    assert {row[0]: row for row in rows}["140-110"] == ["140-110", "Render – Renderizado", "8", "7,00 €/h", "56,00 €"]
    await user.should_see("117,60 €")


async def test_the_amounts_of_a_deliverable_cannot_be_written(user: User, data_dir: Path) -> None:
    """RF-14, RF-35: CA-10, the only fields of a deliverable are its note and the hours of its work orders: there is none
    for an amount or a rate."""
    _store(data_dir, _deliverable_with_hours(BATHROOM_4K))

    await user.open("/encargo/20260031")

    [shown] = user.find(DeliverableList).elements
    fields = [each for each in shown.descendants() if isinstance(each, ui.input | ui.number | ui.textarea)]
    assert [field.props.get("label") for field in fields] == ["Nota"] + ["Horas", "Tarifa"] * 12


async def test_a_deliverable_saved_before_the_work_orders_says_it_has_none(user: User, data_dir: Path) -> None:
    """RF-21, RF-35, RNF-10: a deliverable that has no work orders says so and is at 0,00 €."""
    _store(data_dir, Job(ContractNumber(2026, 31), deliverables=[Deliverable(INTERIOR, "...")]))

    await user.open("/encargo/20260031")

    await user.should_see(NO_WORK_ORDERS)
    assert _shown_estimates(user) == [[]]
    await user.should_see("0,00 €")


@pytest.fixture
def swapped_catalog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer, where the 140-102 is before the 140-101."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    block = '[[categoria.orden]]\ncodigo = "{code}"\n'
    first, second = block.format(code="140-101"), block.format(code="140-102")
    start = text.index(first)
    middle = text.index(second)
    end = text.index("[[categoria.orden]]", middle + 1)
    swapped = text[:start] + text[middle:end] + text[start:middle] + text[end:]
    own_dir = tmp_path / "config"
    own_dir.mkdir()
    (own_dir / "catalogos.toml").write_text(swapped, encoding="utf-8")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))


def _codes(rows: list[list[str]]) -> list[str]:
    return [row[0] for row in rows]


async def test_the_work_orders_follow_the_order_of_the_catalog_even_if_it_is_not_that_of_the_codes(
    swapped_catalog: None, user: User, data_dir: Path
) -> None:
    """RF-41, RF-21: the 140-102 before the 140-101 in the catalog file is the order the deliverable shows."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    _add(user, INTERIOR)

    [rows] = _shown_estimates(user)
    assert _codes(rows)[:4] == ["140-100", "140-102", "140-101", "140-103"]
    assert _codes(rows)[4:] == [f"140-{number}" for number in range(104, 112)]


async def test_the_deliverable_that_was_already_there_follows_the_new_place_of_the_work_orders(
    swapped_catalog: None, user: User, data_dir: Path
) -> None:
    """RF-39, RF-41, RF-21: a job saved with the old order, with 8 hours in the 140-110, is opened after the catalog has
    changed and another deliverable is added: both are shown in the new order, and the first keeps its hours."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    [before] = _shown_estimates(user)
    assert _codes(before)[:4] == ["140-100", "140-101", "140-102", "140-103"]

    _add(user, INTERIOR)

    first, second = _shown_estimates(user)
    assert _codes(first) == _codes(second)
    assert _codes(second)[:4] == ["140-100", "140-102", "140-101", "140-103"]
    assert {row[0]: row for row in first}["140-110"][2:] == ["8", "7,00 €/h", "56,00 €"]
    assert all(row[2] == "" for row in second)
    await user.open("/encargo/20260031")
    assert _shown_estimates(user) == [first, second]


async def test_adding_a_deliverable_moves_the_rows_of_the_others_keeping_what_is_being_written(
    swapped_catalog: None, user: User, data_dir: Path
) -> None:
    """RF-41, RNF-7, ADR-0016: the rows of the deliverable that was there move to the place of the catalog of now, and
    what was written in one of them, without leaving its field, is still there."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")
    field = _hours_fields(user, 0)["140-101"]
    field.value = "3"

    _add(user, INTERIOR)

    first, _ = _shown_estimates(user)
    assert _codes(first)[:4] == ["140-100", "140-102", "140-101", "140-103"]
    assert _hours_fields(user, 0)["140-101"] is field
    assert field.value == "3"


def _total(user: User, deliverable: int) -> str:
    """The amount of the deliverable in that position, counting from 0, as it is shown."""
    [shown] = user.find(DeliverableList).elements
    estimate = [each for each in shown.descendants() if isinstance(each, DeliverableEstimate)][deliverable]
    return texts(estimate)[-1]


def _leave_hours(user: User, deliverable: int, code: str) -> None:
    field = _hours_fields(user, deliverable)[code]
    UserInteraction(user, {field}, None).trigger("blur")


def _write_hours(user: User, deliverable: int, code: str, text: str) -> None:
    """Write the hours of that work order of the deliverable in that position, counting from 0, and leave the field."""
    _hours_fields(user, deliverable)[code].value = text
    _leave_hours(user, deliverable, code)


def _row(user: User, deliverable: int, code: str) -> list[str]:
    return {row[0]: row for row in _shown_estimates(user)[deliverable]}[code]


@pytest.fixture
def rates_at_22_50(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer, where the 140-100 and the 140-102 are charged at 22,50 €/h."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    for code in ("140-100", "140-102"):
        start = text.index(f'codigo = "{code}"')
        rate = text.index("tarifa = 22.00", start)
        text = text[:rate] + "tarifa = 22.50" + text[rate + len("tarifa = 22.00") :]
    own_dir = tmp_path / "config"
    own_dir.mkdir()
    (own_dir / "catalogos.toml").write_text(text, encoding="utf-8")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))


async def test_the_hours_give_the_amount_of_each_work_order_and_of_the_deliverable(user: User, data_dir: Path) -> None:
    """RF-14, RF-15, RF-17, RNF-7: CA-3, 0,7 hours in the 140-108 and 8 in the 140-110 give 15,40 €, 56,00 € and 71,40 €,
    both are kept one after the other, and they are on disk and when the job is opened again."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    _add(user, INTERIOR)

    _write_hours(user, 0, "140-108", "0,7")
    _write_hours(user, 0, "140-110", "8")

    assert _row(user, 0, "140-108")[2:] == ["0,7", "22,00 €/h", "15,40 €"]
    assert _row(user, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]
    assert _total(user, 0) == "71,40 €"
    stored = dict(_stored_lines(data_dir)[0])
    assert (stored["140-108"], stored["140-110"]) == (Decimal("0.7"), Decimal(8))
    await user.open("/encargo/20260031")
    assert _row(user, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]
    assert _total(user, 0) == "71,40 €"


async def test_the_hours_can_be_changed(user: User, data_dir: Path) -> None:
    """RF-14, RF-17: CA-4, from 8 to 7 hours the 140-110 goes from 56,00 € to 49,00 € and the deliverable from 71,40 € to
    64,40 €."""
    _store(data_dir, _deliverable_with_hours({"140-108": "0.7", "140-110": "8"}))
    await user.open("/encargo/20260031")
    assert _total(user, 0) == "71,40 €"

    _write_hours(user, 0, "140-110", "7")

    assert _row(user, 0, "140-110")[4] == "49,00 €"
    assert _total(user, 0) == "64,40 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(7)


async def test_the_amount_of_a_work_order_is_rounded_to_the_cent_with_the_half_going_up(
    rates_at_22_50: None, user: User, data_dir: Path
) -> None:
    """RF-15, ADR-0012: CA-5, 0,33 hours at 22,50 €/h are 7,425 €, shown as 7,43 €."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    _add(user, INTERIOR)

    _write_hours(user, 0, "140-100", "0,33")

    assert _row(user, 0, "140-100")[2:] == ["0,33", "22,50 €/h", "7,43 €"]


async def test_the_amount_of_a_deliverable_adds_the_amounts_already_rounded(
    rates_at_22_50: None, user: User, data_dir: Path
) -> None:
    """RF-17, ADR-0012: CA-6, two orders of 7,43 € make 14,86 € and not the 14,85 € of rounding 14,85 at the end."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    _add(user, INTERIOR)

    _write_hours(user, 0, "140-100", "0,33")
    _write_hours(user, 0, "140-102", "0,33")

    assert _total(user, 0) == "14,86 €"


async def test_each_deliverable_has_its_own_hours(user: User, data_dir: Path) -> None:
    """RF-14, RF-17: CA-11, 8 hours in the 140-110 of the first of two of the same type leave the second as it was."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")
    _add(user, INTERIOR)
    _add(user, INTERIOR)

    _write_hours(user, 0, "140-110", "8")

    assert _row(user, 1, "140-110")[2:] == ["", "7,00 €/h", "0,00 €"]
    assert _total(user, 1) == "0,00 €"
    first, second = _stored_lines(data_dir)
    assert (dict(first)["140-110"], dict(second)["140-110"]) == (Decimal(8), Decimal(0))
    await user.open("/encargo/20260031")
    assert _total(user, 0) == "56,00 €"
    assert _total(user, 1) == "0,00 €"


@pytest.mark.parametrize("text", ["0,333", "-1", "abc", "0.5"])
async def test_hours_that_are_not_valid_show_an_error_and_change_nothing(user: User, data_dir: Path, text: str) -> None:
    """RF-14, RNF-10: CA-8, the error is below the field, in Spanish, with what was written; the work order keeps its
    8 hours and its 56,00 €, on screen and on disk."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-110", text)

    field = _hours_fields(user, 0)["140-110"]
    assert field.props["error"] is True
    assert field.props["error-message"] == "Escribe las horas con coma y como mucho 2 decimales, por ejemplo 0,5"
    assert field.value == text
    assert _row(user, 0, "140-110")[4] == "56,00 €"
    assert _total(user, 0) == "56,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


async def test_valid_hours_take_the_error_away(user: User, data_dir: Path) -> None:
    """RF-14, RNF-10: CA-8, after an error for `0.5`, `0,5` is taken, the error goes and the order shows 3,50 €."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    _write_hours(user, 0, "140-110", "0.5")

    _write_hours(user, 0, "140-110", "0,5")

    assert not _hours_fields(user, 0)["140-110"].props["error"]
    assert _row(user, 0, "140-110")[4] == "3,50 €"


async def test_going_back_to_the_hours_it_had_takes_the_error_away(user: User, data_dir: Path) -> None:
    """RF-14, RNF-10: after an error, writing again the hours the work order has leaves the field without it."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    _write_hours(user, 0, "140-110", "abc")

    _write_hours(user, 0, "140-110", "8")

    assert not _hours_fields(user, 0)["140-110"].props["error"]
    assert _row(user, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]


async def test_hours_whose_amount_cannot_be_calculated_show_an_error_and_change_nothing(
    user: User, data_dir: Path
) -> None:
    """RF-14, RNF-3, RNF-10: a 1 followed by 25 zeros is hours in form, but its amount at 22,00 €/h does not fit: an error
    in Spanish, and the work order keeps its 8 hours and its 176,00 €."""
    _store(data_dir, _deliverable_with_hours({"140-100": "8"}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-100", "1" + "0" * 25)

    field = _hours_fields(user, 0)["140-100"]
    assert field.props["error"] is True
    assert field.props["error-message"] == HOURS_TOO_BIG
    assert _row(user, 0, "140-100")[4] == "176,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-100"] == Decimal(8)


async def test_hours_whose_job_total_cannot_be_calculated_show_an_error_and_the_list_still_opens(
    user: User, data_dir: Path
) -> None:
    """RF-14, RF-17, RNF-3, RNF-10: a 4 followed by 24 zeros makes an amount at 22,00 €/h that fits, but not the total
    of the job with the VAT: an error in the field, the work order keeps its 8 hours, and the list shows the total."""
    _store(data_dir, _deliverable_with_hours({"140-100": "8"}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-100", "4" + "0" * 24)

    field = _hours_fields(user, 0)["140-100"]
    assert (field.props["error"], field.props["error-message"]) == (True, HOURS_TOO_BIG)
    assert _row(user, 0, "140-100")[4] == "176,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-100"] == Decimal(8)
    await user.open("/")
    [job_list] = user.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    assert [row["total"] for row in table.rows] == ["212,96 €"]


async def test_hours_with_which_two_deliverables_do_not_fit_together_show_an_error_and_change_nothing(
    user: User, data_dir: Path
) -> None:
    """RF-14, RF-17, RNF-3, RNF-10: each deliverable of 54,6·10^24 € fits, but the subtotal of both would not: an error in
    the field of the second, which stays without hours, also when the job is opened again."""
    job = _deliverable_with_hours({"140-110": "78" + "0" * 23})
    job.add_deliverable(next(each for each in _sample_types() if each.short_name == INTERIOR))
    _store(data_dir, job)
    await user.open("/encargo/20260031")

    _write_hours(user, 1, "140-110", "78" + "0" * 23)

    field = _hours_fields(user, 1)["140-110"]
    assert (field.props["error"], field.props["error-message"]) == (True, HOURS_TOO_BIG)
    assert _row(user, 1, "140-110")[4] == "0,00 €"
    assert dict(_stored_lines(data_dir)[1])["140-110"] == Decimal(0)


async def test_hours_that_only_fit_while_the_job_is_not_rush_show_an_error_and_change_nothing(
    user: User, data_dir: Path
) -> None:
    """RF-14, RF-37, RNF-3, RNF-10: a 1 followed by 25 zeros at 7,00 €/h gives a total that fits without the rush
    surcharge but not with it: an error in the field, and the work order keeps its 8 hours and its 56,00 €."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-110", "1" + "0" * 25)

    field = _hours_fields(user, 0)["140-110"]
    assert (field.props["error"], field.props["error-message"]) == (True, HOURS_TOO_BIG)
    assert _row(user, 0, "140-110")[4] == "56,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


@pytest.mark.parametrize("text", ["", "   ", "0", "0,00"])
async def test_clearing_the_hours_or_writing_zero_leaves_the_work_order_without_hours(
    user: User, data_dir: Path, text: str
) -> None:
    """RF-14, RF-41: CA-9, the order shows 0,00 €, its field is empty and the deliverable goes down 56,00 €."""
    _store(data_dir, _deliverable_with_hours({"140-108": "0.7", "140-110": "8"}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-110", text)

    assert _row(user, 0, "140-110")[2:] == ["", "7,00 €/h", "0,00 €"]
    assert _hours_fields(user, 0)["140-110"].value == ""
    assert _total(user, 0) == "15,40 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(0)


async def test_leaving_the_hours_without_changing_them_saves_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, ADR-0016: with 8 hours, entering the field and leaving it, or writing them as `8,00`, does not save the
    job; the field shows the hours as the job has them."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    saves = _count_saves(monkeypatch)

    _leave_hours(user, 0, "140-110")
    _write_hours(user, 0, "140-110", "8,00")

    assert saves == []
    assert _hours_fields(user, 0)["140-110"].value == "8"


async def test_changing_the_hours_saves_the_job_once(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, ADR-0016: the hours are saved on leaving the field, and only then."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    saves = _count_saves(monkeypatch)

    _hours_fields(user, 0)["140-110"].value = "7"
    assert saves == []
    _leave_hours(user, 0, "140-110")

    assert len(saves) == 1


def _job_with_deliverables(count: int) -> Job:
    """The job 20260031 with that many interior perspectives of the example catalog, without hours."""
    job = Job(ContractNumber(2026, 31))
    for _ in range(count):
        job.add_deliverable(next(each for each in _sample_types() if each.short_name == INTERIOR))
    return job


async def test_the_designer_is_told_when_the_hours_are_not_saved_and_they_stay_on_screen(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, RNF-10: CA-13, the notice says so in Spanish and the work order keeps showing its hours, its amount and the
    amount of the deliverable, which are not on disk."""
    _store(data_dir, _job_with_deliverables(1))
    _refuse_to_save(monkeypatch)
    await user.open("/encargo/20260031")
    await user.should_not_see(CHANGE_NOT_SAVED)

    _write_hours(user, 0, "140-110", "8")

    await user.should_see(CHANGE_NOT_SAVED)
    assert _row(user, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]
    assert _total(user, 0) == "56,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(0)


@pytest.mark.parametrize("text", ["abc", "1" + "0" * 25], ids=["not hours", "too many hours"])
async def test_a_change_not_saved_is_tried_again_on_leaving_hours_that_are_not_valid(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    """RNF-7: leaving any field tries again, also a field of hours that shows an error."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write_hours(user, 0, "140-110", "8")

    _write_hours(user, 0, "140-100", text)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)
    assert _hours_fields(user, 0)["140-100"].props["error"] is True


async def test_leaving_the_hours_of_any_work_order_saves_what_was_pending(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7: hours that could not be saved are saved on leaving the field of another work order without changing it;
    the notice goes, and on opening the job again they are there."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _write_hours(user, 0, "140-110", "8")
    await user.should_see(CHANGE_NOT_SAVED)

    _leave_hours(user, 0, "140-102")

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)
    await user.open("/encargo/20260031")
    assert _row(user, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]


async def test_hours_written_in_two_tabs_in_different_work_orders_are_both_kept(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016: each tab writes the hours of another work order, and the job keeps both."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)

    _write_hours(user, 0, "140-110", "8")
    _write_hours(other, 0, "140-100", "7")

    stored = dict(_stored_lines(data_dir)[0])
    assert (stored["140-100"], stored["140-110"]) == (Decimal(7), Decimal(8))


async def test_in_the_same_work_order_the_last_hours_written_are_the_ones_kept(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016: two tabs write the hours of the same work order, and the last one wins."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)

    _write_hours(user, 0, "140-110", "8")
    _write_hours(other, 0, "140-110", "7")

    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(7)
    assert _row(other, 0, "140-110")[2:] == ["7", "7,00 €/h", "49,00 €"]


async def test_leaving_old_hours_without_changing_them_does_not_bring_them_back(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016: the second tab still shows the work order without hours; leaving its field untouched does
    not undo the 8 hours written in the first."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _write_hours(user, 0, "140-110", "8")

    _leave_hours(other, 0, "140-110")

    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


async def test_writing_hours_in_a_deliverable_removed_in_another_tab_takes_it_off_the_page(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-11, RF-14, RNF-7, ADR-0016: the second tab writes hours in a deliverable the first has removed: its block goes,
    and the other deliverable and the job stay as they are."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    _remove(user, 0)

    _write_hours(other, 0, "140-110", "8")

    assert len(_shown_estimates(other)) == 1
    assert _row(other, 0, "140-110")[2:] == ["", "7,00 €/h", "0,00 €"]
    assert [dict(lines)["140-110"] for lines in _stored_lines(data_dir)] == [Decimal(0)]


async def test_writing_hours_does_not_draw_the_rows_again(user: User, data_dir: Path) -> None:
    """RF-14, RNF-5, E2-H1 AR-1: after the hours of two work orders written one after the other, the rows and the
    fields are the same elements, so that nothing the designer is writing in another one is lost."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    [shown] = user.find(DeliverableList).elements
    rows = [each for each in shown.descendants() if isinstance(each, EstimateLineRow)]
    fields = _hours_fields(user, 0)

    _write_hours(user, 0, "140-110", "8")
    _write_hours(user, 0, "140-111", "2")

    assert [each for each in shown.descendants() if isinstance(each, EstimateLineRow)] == rows
    assert _hours_fields(user, 0) == fields


async def test_leaving_the_hours_just_written_does_not_save_again(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RNF-7, ADR-0016, E2-H1 AR-2: once 8 hours are written and saved, the field knows them: leaving it again, or writing
    8 again, saves nothing."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    saves = _count_saves(monkeypatch)
    _write_hours(user, 0, "140-110", "8")
    assert len(saves) == 1

    _leave_hours(user, 0, "140-110")
    _write_hours(user, 0, "140-110", "8")

    assert len(saves) == 1


async def test_leaving_the_hours_this_tab_wrote_does_not_undo_what_another_tab_wrote_later(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016, E2-H1 AR-2: this tab writes 8, the other writes 7 in the same work order, and leaving the
    field here without changing it leaves the 7."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _write_hours(user, 0, "140-110", "8")
    _write_hours(other, 0, "140-110", "7")

    _leave_hours(user, 0, "140-110")

    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(7)


async def test_hours_that_are_taken_take_away_an_error_that_is_still_in_the_field(user: User, data_dir: Path) -> None:
    """RF-14, RNF-10, E2-H1 AR-3: an error left in the field, with the text changed, goes when the hours are taken."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    field = _hours_fields(user, 0)["140-110"]

    field.value = "7"
    field.error = "Un error que se quedó"
    _leave_hours(user, 0, "140-110")

    assert not field.props["error"]
    assert _row(user, 0, "140-110")[4] == "49,00 €"


REMOVAL_ASKED = REMOVAL_QUESTION.format(name=INTERIOR)


def _answer(user: User, button: str) -> None:
    """Press "Cancelar" or "Quitar" in the confirmation dialog, not the "Quitar" of a row."""
    [dialog] = user.find(ConfirmDialog).elements
    [pressed] = [each for each in dialog._dialog.descendants() if isinstance(each, ui.button) and each.text == button]
    UserInteraction(user, {pressed}, None).click()


def _job_with_hours_in_the_first_of_two() -> Job:
    """The job 20260031 with two interior perspectives, 8 hours in the 140-110 of the first and none in the second."""
    job = _deliverable_with_hours({"140-110": "8"})
    job.add_deliverable(next(each for each in _sample_types() if each.short_name == INTERIOR))
    return job


async def test_removing_a_deliverable_with_hours_asks_first_and_cancelling_keeps_it_with_its_hours(
    user: User, data_dir: Path
) -> None:
    """RF-11, RNF-7: CA-14, the question names the deliverable; "Cancelar" leaves it with its 8 hours, also saved and
    when the job is opened again."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")

    _remove(user, 0)
    await user.should_see(REMOVAL_ASKED)
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]

    _answer(user, "Cancelar")

    await user.should_not_see(REMOVAL_ASKED)
    assert _row(user, 0, "140-110")[2] == "8"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)
    await user.open("/encargo/20260031")
    assert _row(user, 0, "140-110")[2] == "8"


async def test_removing_a_deliverable_with_hours_and_confirming_removes_it(user: User, data_dir: Path) -> None:
    """RF-11, RNF-7: CA-14, "Quitar" in the dialog removes it, also saved and when the job is opened again."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")

    _remove(user, 0)
    await user.should_see(REMOVAL_ASKED)
    _answer(user, "Quitar")

    await user.should_see(NO_DELIVERABLES)
    await user.should_not_see(REMOVAL_ASKED)
    assert _stored_deliverables(data_dir) == []
    await user.open("/encargo/20260031")
    await user.should_see(NO_DELIVERABLES)


async def test_removing_a_deliverable_with_hours_just_written_and_not_taken_yet_asks_first(
    user: User, data_dir: Path
) -> None:
    """RF-11, RNF-7, E2-H1.T5 AR-1: the field has already sent its text but not its leaving, which the browser sends
    after the click: the job has no hours yet and the question is asked all the same."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")
    _hours_fields(user, 0)["140-110"].value = "8"

    _remove(user, 0)

    await user.should_see(REMOVAL_ASKED)
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]


@pytest.mark.parametrize("text", ["", "0", "  ", "0,0", "abc", "0.5", "-1"])
async def test_removing_a_deliverable_whose_fields_have_no_hours_written_does_not_ask(
    user: User, data_dir: Path, text: str
) -> None:
    """RF-11: an empty field, a zero or a text that is not hours is not worth asking for."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")
    _hours_fields(user, 0)["140-110"].value = text

    _remove(user, 0)

    await user.should_see(NO_DELIVERABLES)
    await user.should_not_see(kind=ConfirmDialog)
    assert _stored_deliverables(data_dir) == []


async def test_removing_a_deliverable_with_hours_too_big_to_take_written_asks_first(user: User, data_dir: Path) -> None:
    """RF-11, RNF-7: hours that do not fit are not taken, but they are written: the question is asked."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")
    _hours_fields(user, 0)["140-110"].value = "1" + "0" * 25

    _remove(user, 0)

    await user.should_see(REMOVAL_ASKED)


async def test_closing_the_confirmation_without_answering_keeps_the_deliverable(user: User, data_dir: Path) -> None:
    """RF-11: Escape or a click outside the dialog is not confirming."""
    _store(data_dir, _deliverable_with_hours({"140-110": "8"}))
    await user.open("/encargo/20260031")
    _remove(user, 0)
    await user.should_see(REMOVAL_ASKED)

    [dialog] = user.find(ConfirmDialog).elements
    # What Escape does in the browser; the test has no one to press it.
    dialog._dialog.close()

    await user.should_not_see(REMOVAL_ASKED)
    assert _row(user, 0, "140-110")[2] == "8"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


async def test_removing_a_deliverable_without_hours_does_not_ask(user: User, data_dir: Path) -> None:
    """RF-11: CA-14, with its default work orders and no hours it goes at once, also saved, and nothing is asked."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")

    _remove(user, 0)

    await user.should_not_see(kind=ConfirmDialog)
    await user.should_see(NO_DELIVERABLES)
    assert _stored_deliverables(data_dir) == []


async def test_a_deliverable_with_hours_removed_in_another_tab_while_asking_does_not_remove_another(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-11, RNF-7, ADR-0016: this tab asks, the other removes the same deliverable, and confirming here neither fails
    nor removes the second, of the same type."""
    _store(data_dir, _job_with_hours_in_the_first_of_two())
    other = await _open_twice(user, create_user)
    _remove(user, 0)
    await user.should_see(REMOVAL_ASKED)
    _remove(other, 0)
    await other.should_see(REMOVAL_ASKED)
    _answer(other, "Quitar")
    await other.should_not_see(REMOVAL_ASKED)
    assert len(_stored_lines(data_dir)) == 1
    # This tab learns it while the dialog is open: writing in the removed deliverable takes its row away.
    _write_hours(user, 0, "140-110", "5")
    assert len(_shown_estimates(user)) == 1
    await user.should_see(REMOVAL_ASKED)

    _answer(user, "Quitar")

    await user.should_not_see(REMOVAL_ASKED)
    assert len(_shown_estimates(user)) == 1
    [stored] = _stored_lines(data_dir)
    assert not any(hours for _, hours in stored)


def _work_order_pickers(user: User) -> list[WorkOrderPicker]:
    """The picker of each deliverable, from top to bottom."""
    [shown] = user.find(DeliverableList).elements
    return [each for each in shown.descendants() if isinstance(each, WorkOrderPicker)]


def _add_work_order(user: User, deliverable: int, code: str) -> None:
    """Choose the work order in the picker of the deliverable in that position, counting from 0, and press its button."""
    picker = _work_order_pickers(user)[deliverable]
    picker.choose(code)
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()


def _can_add(user: User, deliverable: int, code: str) -> bool:
    """Whether choosing that work order in the deliverable in that position lets it be added."""
    picker = _work_order_pickers(user)[deliverable]
    picker.choose(code)
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    return button.enabled


# The hours of the deliverable of CA-1 of E2-H2, which amounts to 137,40 €.
INTERIOR_137 = {
    "140-100": "1",
    "140-102": "0.3",
    "140-103": "0.3",
    "140-104": "0.2",
    "140-105": "0.5",
    "140-108": "0.7",
    "140-109": "0.2",
    "140-110": "8",
    "140-111": "0.5",
}


async def test_work_orders_of_other_categories_are_added_to_a_deliverable(user: User, data_dir: Path) -> None:
    """RF-14, RF-21, RNF-7: CA-1 of E2-H2, the 130-100, the 130-102 and the 150-102 with their hours give 2,20, 4,40 and
    15,40 €, and the deliverable goes from 137,40 to 159,40 €, also on disk."""
    _store(data_dir, _deliverable_with_hours(INTERIOR_137))
    await user.open("/encargo/20260031")
    assert _total(user, 0) == "137,40 €"

    for code, hours in (("130-100", "0,1"), ("130-102", "0,2"), ("150-102", "0,7")):
        _add_work_order(user, 0, code)
        _write_hours(user, 0, code, hours)

    assert [_row(user, 0, code)[4] for code in ("130-100", "130-102", "150-102")] == ["2,20 €", "4,40 €", "15,40 €"]
    assert _total(user, 0) == "159,40 €"
    stored = dict(_stored_lines(data_dir)[0])
    assert (stored["130-100"], stored["130-102"], stored["150-102"]) == (Decimal("0.1"), Decimal("0.2"), Decimal("0.7"))


async def test_an_added_work_order_comes_without_hours_with_the_description_and_rate_of_the_catalog(
    user: User, data_dir: Path
) -> None:
    """RF-14, RF-39, RNF-7: CA-2 of E2-H2, the 150-102 is shown and saved."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")

    _add_work_order(user, 0, "150-102")

    assert _row(user, 0, "150-102")[1:] == ["Modelado mobiliario – Modelado ortogonal", "", "22,00 €/h", "0,00 €"]
    assert ("150-102", Decimal(0)) in _stored_lines(data_dir)[0]
    await user.open("/encargo/20260031")
    assert "150-102" in _codes(_shown_estimates(user)[0])


async def test_the_added_work_orders_are_shown_in_the_order_of_the_catalog(user: User, data_dir: Path) -> None:
    """RF-14, RF-41: CA-3 of E2-H2, the 130-102 comes first and the 150-102 last, though it was added before."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")

    _add_work_order(user, 0, "150-102")
    _add_work_order(user, 0, "130-102")

    codes = [f"140-{number}" for number in range(100, 112)]
    assert _codes(_shown_estimates(user)[0]) == ["130-102", *codes, "150-102"]
    assert [code for code, _ in _stored_lines(data_dir)[0]] == ["130-102", *codes, "150-102"]


async def test_the_work_orders_of_the_sample_catalog_can_be_chosen_in_every_deliverable(
    user: User, data_dir: Path
) -> None:
    """RF-14, RF-32: CA-4 of E2-H2, with nothing configured, each deliverable offers the 29 work orders under the 7
    categories."""
    _store(data_dir, _job_with_deliverables(2))

    await user.open("/encargo/20260031")

    for picker in _work_order_pickers(user):
        [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
        assert len(select.options) == 29 + 7


async def test_a_category_cannot_be_added(user: User, data_dir: Path) -> None:
    """RF-14: CA-5 of E2-H2, choosing the 140 "Imagen estática, render" leaves the button disabled."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")

    assert not _can_add(user, 0, "140")


async def test_a_work_order_is_only_once_in_a_deliverable_but_may_be_in_another(user: User, data_dir: Path) -> None:
    """RF-14, RNF-7: CA-6 of E2-H2, the first has the 140-110 and cannot take it again; the second, without it, can."""
    job = _job_with_deliverables(2)
    job.remove_work_order(job.deliverables[1], "140-110")
    _store(data_dir, job)
    await user.open("/encargo/20260031")

    assert not _can_add(user, 0, "140-110")
    _add_work_order(user, 1, "140-110")

    assert [code for code, _ in _stored_lines(data_dir)[1]].count("140-110") == 1
    assert not _can_add(user, 1, "140-110")


async def test_adding_a_work_order_keeps_what_is_being_written_in_another_row(user: User, data_dir: Path) -> None:
    """RF-14, RNF-7: the hours written and not taken yet are still in their field after adding a work order above it."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    field = _hours_fields(user, 0)["140-110"]
    field.value = "8"

    _add_work_order(user, 0, "130-102")

    assert _hours_fields(user, 0)["140-110"] is field
    assert field.value == "8"


async def test_two_tabs_adding_the_same_work_order_leave_it_once(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016: the second tab, which does not show the 150-102 yet, adds it: it is shown once, with no
    error, and saved once."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _add_work_order(user, 0, "150-102")

    _add_work_order(other, 0, "150-102")

    assert _codes(_shown_estimates(other)[0]).count("150-102") == 1
    assert [code for code, _ in _stored_lines(data_dir)[0]].count("150-102") == 1


async def test_a_work_order_not_saved_in_another_tab_is_saved_or_told_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-14, RNF-7, ADR-0016: the first tab adds the 150-102 and it cannot be saved. The second, which does not show it
    yet, adds it too: it is shown there, so it has to be told as well; once it can be saved, adding again saves it."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _add_work_order(user, 0, "150-102")
        await other.should_not_see(CHANGE_NOT_SAVED)

        _add_work_order(other, 0, "150-102")

        await other.should_see(CHANGE_NOT_SAVED)
        assert "150-102" not in [code for code, _ in _stored_lines(data_dir)[0]]

    _leave_hours(other, 0, "150-102")

    await other.should_not_see(CHANGE_NOT_SAVED)
    assert "150-102" in [code for code, _ in _stored_lines(data_dir)[0]]


@pytest.mark.parametrize("action", ["adding a work order", "writing other hours"])
async def test_a_tab_shows_the_hours_written_in_another_keeping_what_is_being_written(
    user: User, create_user: Callable[[], User], data_dir: Path, action: str
) -> None:
    """RF-14, RF-21, RNF-7, ADR-0016: the second tab, which shows the 140-110 without hours, shows the 8 of the first once
    it changes something in the deliverable, so that its amount is the sum of its rows; what it has written in another
    field, without leaving it, stays."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _write_hours(user, 0, "140-110", "8")
    _hours_fields(other, 0)["140-100"].value = "3"

    if action == "adding a work order":
        _add_work_order(other, 0, "150-102")
        total = "56,00 €"
    else:
        _write_hours(other, 0, "140-111", "1")
        total = "78,00 €"

    assert _row(other, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]
    assert _total(other, 0) == total
    assert _hours_fields(other, 0)["140-100"].value == "3"


async def test_a_row_brought_up_to_date_does_not_bring_back_its_hours_later(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RNF-7, ADR-0016: the second tab shows the 8 hours of the first after adding a work order; the first changes
    them to 7, and leaving the field of the second untouched does not bring the 8 back."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _write_hours(user, 0, "140-110", "8")
    _add_work_order(other, 0, "150-102")
    _write_hours(user, 0, "140-110", "7")

    _leave_hours(other, 0, "140-110")

    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(7)


async def test_a_field_left_as_it_was_shows_the_hours_written_in_another_tab(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-14, RF-21, RNF-7, ADR-0016: the second tab writes 3 without leaving the field, so the 8 of the first are not
    shown when it adds a work order; once it empties the field and leaves it, the row shows them, as the amount of the
    deliverable counts them, and nothing is saved over them."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    _hours_fields(other, 0)["140-110"].value = "3"
    _write_hours(user, 0, "140-110", "8")
    _add_work_order(other, 0, "150-102")

    _write_hours(other, 0, "140-110", "")

    assert _row(other, 0, "140-110")[2:] == ["8", "7,00 €/h", "56,00 €"]
    assert _total(other, 0) == "56,00 €"
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


@pytest.mark.parametrize("action", ["adding a work order", "removing a work order", "writing hours"])
async def test_a_deliverable_removal_not_saved_in_another_tab_is_told_when_it_is_changed_here(
    user: User,
    create_user: Callable[[], User],
    data_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    action: str,
) -> None:
    """RF-11, RF-14, RNF-7, ADR-0016: the first tab removes a deliverable and it cannot be saved. The second changes it:
    its block goes there too, so it has to be told as well, and no deleted element is used."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove(user, 0)

        if action == "adding a work order":
            _add_work_order(other, 0, "150-102")
        elif action == "removing a work order":
            _remove_work_order(other, 0, "140-109")
        else:
            _write_hours(other, 0, "140-110", "8")

        await other.should_see(CHANGE_NOT_SAVED)
    assert len(_shown_estimates(other)) == 1
    assert "has been deleted" not in caplog.text


async def test_adding_a_work_order_to_a_deliverable_removed_in_another_tab_takes_it_off_the_page(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-11, RF-14, RNF-7, ADR-0016: its block goes, and the other deliverable stays without the work order."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    _remove(user, 0)

    _add_work_order(other, 0, "150-102")

    assert len(_shown_estimates(other)) == 1
    assert "150-102" not in [code for code, _ in _stored_lines(data_dir)[0]]


def _remove_work_order(user: User, deliverable: int, code: str) -> None:
    """Press the "Quitar" of that work order of the deliverable in that position, counting from 0."""
    [shown] = user.find(DeliverableList).elements
    estimate = [each for each in shown.descendants() if isinstance(each, DeliverableEstimate)][deliverable]
    [row] = [each for each in estimate.descendants() if isinstance(each, EstimateLineRow) and texts(each)[0] == code]
    [button] = [each for each in row.descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()


DEFAULT_CODES = [f"140-{number}" for number in range(100, 112)]


async def test_removing_a_work_order_takes_its_hours_and_amount_without_asking(user: User, data_dir: Path) -> None:
    """RF-42, RF-21, RNF-7: CA-7 of E2-H2, the 140-109 with 0,2 hours goes at once and the deliverable goes down
    4,40 €, also on disk and when the job is opened again."""
    _store(data_dir, _deliverable_with_hours(INTERIOR_137))
    await user.open("/encargo/20260031")

    _remove_work_order(user, 0, "140-109")

    await user.should_not_see(kind=ConfirmDialog)
    assert "140-109" not in _codes(_shown_estimates(user)[0])
    assert _total(user, 0) == "133,00 €"
    assert "140-109" not in dict(_stored_lines(data_dir)[0])
    await user.open("/encargo/20260031")
    assert "140-109" not in _codes(_shown_estimates(user)[0])
    assert _total(user, 0) == "133,00 €"


async def test_a_removed_work_order_can_be_added_again_without_hours_and_in_its_place(
    user: User, data_dir: Path
) -> None:
    """RF-42, RF-41, RNF-7: CA-8 of E2-H2, the 140-109 comes back between the 140-108 and the 140-110 at 0,00 €."""
    _store(data_dir, _deliverable_with_hours(INTERIOR_137))
    await user.open("/encargo/20260031")
    _remove_work_order(user, 0, "140-109")

    _add_work_order(user, 0, "140-109")

    assert _codes(_shown_estimates(user)[0]) == DEFAULT_CODES
    assert _row(user, 0, "140-109")[2:] == ["", "22,00 €/h", "0,00 €"]
    assert dict(_stored_lines(data_dir)[0])["140-109"] == Decimal(0)


async def test_a_deliverable_can_be_left_without_work_orders_and_takes_new_ones(user: User, data_dir: Path) -> None:
    """RF-42, RNF-7: CA-9 of E2-H2, with all its work orders removed the deliverable stays, says it has none, amounts
    to 0,00 € and one can be added again."""
    _store(data_dir, _deliverable_with_hours(INTERIOR_137))
    await user.open("/encargo/20260031")

    for code in DEFAULT_CODES:
        _remove_work_order(user, 0, code)

    await user.should_see(NO_WORK_ORDERS)
    assert _shown_estimates(user) == [[]]
    assert _total(user, 0) == "0,00 €"
    assert _stored_deliverables(data_dir) == [(INTERIOR, "")]
    assert _stored_lines(data_dir) == [[]]

    _add_work_order(user, 0, "140-110")

    await user.should_not_see(NO_WORK_ORDERS)
    assert _stored_lines(data_dir) == [[("140-110", Decimal(0))]]


@pytest.fixture
def rate_of_the_140_109_at_25(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer, changed after the job was saved: the 140-109 is charged at 25,00 €/h."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    start = text.index('codigo = "140-109"')
    rate = text.index("tarifa = 22.00", start)
    text = text[:rate] + "tarifa = 25.00" + text[rate + len("tarifa = 22.00") :]
    own_dir = tmp_path / "config"
    own_dir.mkdir()
    (own_dir / "catalogos.toml").write_text(text, encoding="utf-8")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))


@pytest.mark.parametrize(
    ("removed_from", "rate"), [((0,), "22,00 €/h"), ((0, 1), "25,00 €/h")], ids=["the other keeps it", "none has it"]
)
async def test_a_work_order_added_again_takes_the_rate_another_deliverable_keeps_or_that_of_the_catalog(
    rate_of_the_140_109_at_25: None, user: User, data_dir: Path, removed_from: tuple[int, ...], rate: str
) -> None:
    """RF-39, RF-42: CA-11 of E2-H2, with the catalog at 25,00 €/h and the job saved at 22,00 €/h, the 140-109 comes
    back at 22,00 €/h while the second deliverable has it, and at 25,00 €/h once no deliverable does."""
    _store(data_dir, _job_with_deliverables(2))
    await user.open("/encargo/20260031")
    for deliverable in removed_from:
        _remove_work_order(user, deliverable, "140-109")

    _add_work_order(user, 0, "140-109")

    assert _row(user, 0, "140-109")[3] == rate
    # From disk: opening the page again would show the job that is already in memory.
    assert format_rate(_stored_rate(data_dir, "140-109")) == rate


async def test_removing_a_work_order_keeps_what_is_being_written_in_another_row(user: User, data_dir: Path) -> None:
    """RF-42, RNF-7: the hours written and not taken yet are still in their field after removing a work order above."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    field = _hours_fields(user, 0)["140-110"]
    field.value = "8"

    _remove_work_order(user, 0, "140-100")

    assert _hours_fields(user, 0)["140-110"] is field
    assert field.value == "8"


async def test_two_tabs_removing_the_same_work_order_leave_the_others(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-42, RNF-7, ADR-0016: the second tab, which still shows the 140-109, removes it: it goes there too, with no
    error, and the others keep their hours."""
    _store(data_dir, _deliverable_with_hours(INTERIOR_137))
    other = await _open_twice(user, create_user)
    _remove_work_order(user, 0, "140-109")

    _remove_work_order(other, 0, "140-109")

    assert "140-109" not in _codes(_shown_estimates(other)[0])
    stored = _stored_lines(data_dir)[0]
    assert stored == [(code, Decimal(INTERIOR_137.get(code, "0"))) for code in DEFAULT_CODES if code != "140-109"]


async def test_a_work_order_removal_not_saved_in_another_tab_is_saved_or_told_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-42, RNF-7, ADR-0016: the first tab removes the 140-109 and it cannot be saved. The second removes it too: it
    goes there, so it has to be told as well, and once it can be saved, leaving a field saves it."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove_work_order(user, 0, "140-109")
        await other.should_not_see(CHANGE_NOT_SAVED)

        _remove_work_order(other, 0, "140-109")

        await other.should_see(CHANGE_NOT_SAVED)
        assert "140-109" in dict(_stored_lines(data_dir)[0])

    _leave_hours(other, 0, "140-110")

    await other.should_not_see(CHANGE_NOT_SAVED)
    assert "140-109" not in dict(_stored_lines(data_dir)[0])


async def test_writing_hours_in_a_work_order_removed_in_another_tab_takes_its_row_off_the_page(
    user: User, create_user: Callable[[], User], data_dir: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """RF-42, RF-14, RNF-7, ADR-0016: the second tab writes hours in the 140-109, which the first has removed: its row
    goes with no error, and the other work orders keep their hours, also on disk."""
    _store(data_dir, _deliverable_with_hours({"140-111": "0.5"}))
    other = await _open_twice(user, create_user)
    _remove_work_order(user, 0, "140-109")

    _write_hours(other, 0, "140-109", "0,2")

    assert "140-109" not in _codes(_shown_estimates(other)[0])
    assert _row(other, 0, "140-111")[2] == "0,5"
    stored = dict(_stored_lines(data_dir)[0])
    assert "140-109" not in stored
    assert stored["140-111"] == Decimal("0.5")
    assert "Traceback" not in caplog.text
    assert "has been deleted" not in caplog.text


async def test_a_removal_not_saved_in_another_tab_is_told_when_its_hours_are_written_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-42, RNF-7, ADR-0016: the first tab removes the 140-109 and it cannot be saved. The second writes hours in it:
    its row goes there too, so it has to be told as well."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove_work_order(user, 0, "140-109")

        _write_hours(other, 0, "140-109", "0,2")

        await other.should_see(CHANGE_NOT_SAVED)
    assert "140-109" not in _codes(_shown_estimates(other)[0])


@pytest.fixture
def furniture_first_catalog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The catalog of the designer, where the category 150 is before the 140."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    header = '[[categoria]]\ncodigo = "{code}"'
    start_140, start_150, start_160 = (text.index(header.format(code=code)) for code in ("140", "150", "160"))
    moved = text[:start_140] + text[start_150:start_160] + text[start_140:start_150] + text[start_160:]
    own_dir = tmp_path / "config"
    own_dir.mkdir()
    (own_dir / "catalogos.toml").write_text(moved, encoding="utf-8")
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(own_dir))


async def test_adding_a_work_order_moves_it_in_the_other_deliverables_that_have_it(
    furniture_first_catalog: None, user: User, data_dir: Path
) -> None:
    """RF-39, RF-41, RNF-7: the first has the 150-102, with 0,7 hours, after the 140; with the 150 now before the 140,
    adding it to the second shows it in both between the 140-102 and the 140-103, the place the catalog gives it now,
    and the first keeps its hours."""
    job = _job_with_deliverables(2)
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories
    furniture = next(order for each in categories for order in each.work_orders if order.code == "150-102")
    job.add_work_order(job.deliverables[0], furniture)
    job.set_hours(job.deliverables[0], "150-102", Decimal("0.7"))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    assert _codes(_shown_estimates(user)[0])[-1] == "150-102"

    _add_work_order(user, 1, "150-102")

    first, second = _shown_estimates(user)
    assert _codes(first) == _codes(second)
    assert _codes(first)[2:5] == ["140-102", "150-102", "140-103"]
    assert _row(user, 0, "150-102")[2] == "0,7"
    assert [code for code, _ in _stored_lines(data_dir)[0]] == _codes(first)


def _amounts(user: User) -> list[str]:
    """Subtotal, VAT, total, deposit and final payment of the job, as the page shows them."""
    [block] = user.find(JobAmounts).elements
    # The title, and then each label with its amount.
    return texts(block)[2::2]


AMOUNTS_20240024 = ["370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €"]
# With 7 hours instead of 8 in the 140-110 of the second deliverable.
AMOUNTS_WITH_AN_HOUR_LESS = ["363,40 €", "76,31 €", "439,71 €", "219,86 €", "219,85 €"]


def _deadlines(user: User) -> list[str]:
    """Total of hours, turnaround and time for revisions of the job, as the page shows them."""
    [block] = user.find(JobDeadlines).elements
    # The title, and then each label with its value.
    return texts(block)[2::2]


DEADLINES_20240024 = ["33,2 horas", "5 días laborables", "10 días laborables"]


async def test_changing_some_hours_brings_the_amounts_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-17, RNF-5, RNF-7: CA-5 of E2-H3, without loading the page again."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    assert _amounts(user) == AMOUNTS_20240024

    _write_hours(user, 1, "140-110", "7")

    assert _amounts(user) == AMOUNTS_WITH_AN_HOUR_LESS


async def test_removing_a_deliverable_brings_the_amounts_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-17, RF-11, RNF-7: CA-4 of E2-H3, once the removal is confirmed."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")

    _remove(user, 2)
    await user.should_see(kind=ConfirmDialog)
    _answer(user, "Quitar")

    await user.should_see("335,17 €")
    assert _amounts(user) == ["277,00 €", "58,17 €", "335,17 €", "167,59 €", "167,58 €"]


async def test_the_amounts_of_the_job_show_a_change_that_could_not_be_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-17, RNF-7: the hours are in the job although they are not on disk, and the amounts of the job count them."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    refused = _refuse_to_save(monkeypatch)

    _write_hours(user, 1, "140-110", "7")

    assert refused
    await user.should_see(CHANGE_NOT_SAVED)
    assert _amounts(user) == AMOUNTS_WITH_AN_HOUR_LESS


async def test_bringing_the_amounts_up_to_date_keeps_what_is_being_written(user: User, data_dir: Path) -> None:
    """RF-17, RNF-7: the hours written and not taken yet are still in their field after removing a deliverable."""
    job = job_20240024()
    job.add_deliverable(next(each for each in _sample_types() if each.short_name == INTERIOR))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    field = _hours_fields(user, 0)["140-100"]
    field.value = "3"

    _remove(user, 3)

    assert _hours_fields(user, 0)["140-100"] is field
    assert field.value == "3"
    assert _amounts(user) == AMOUNTS_20240024
    assert _deadlines(user) == DEADLINES_20240024


async def test_removing_a_work_order_brings_the_amounts_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-17, RF-42, RNF-7: CA-10 of E2-H3, the 140-109 with 0,2 hours of the second deliverable."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")

    _remove_work_order(user, 1, "140-109")

    assert _amounts(user) == ["366,00 €", "76,86 €", "442,86 €", "221,43 €", "221,43 €"]


async def test_the_amounts_brought_up_to_date_count_what_another_tab_confirmed(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-17, RNF-7, ADR-0016: the second tab removes a work order after the first has changed some hours."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _write_hours(user, 1, "140-110", "7")

    _remove_work_order(other, 1, "140-109")

    assert _amounts(other) == ["359,00 €", "75,39 €", "434,39 €", "217,20 €", "217,19 €"]


async def test_leaving_a_field_unchanged_shows_the_amounts_with_what_another_tab_confirmed(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-17, RNF-7, ADR-0016: the second tab shows the new hours and amount of the deliverable, and the amounts of the
    job agree with them."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _write_hours(user, 1, "140-110", "7")
    assert _amounts(other) == AMOUNTS_20240024

    _leave_hours(other, 1, "140-100")

    assert _total(other, 1) == "110,60 €"
    assert _amounts(other) == AMOUNTS_WITH_AN_HOUR_LESS


@pytest.mark.parametrize("label", ["Cliente", "Fecha de comienzo"])
async def test_leaving_a_datum_of_the_job_unchanged_shows_the_amounts_with_what_another_tab_confirmed(
    user: User, create_user: Callable[[], User], data_dir: Path, label: str
) -> None:
    """RF-17, RNF-7, ADR-0016, E2-H3.T3 AR-2: any field left unchanged brings the amounts up to date, not only that of
    some hours."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _write_hours(user, 1, "140-110", "7")

    _leave(other, label)

    assert _amounts(other) == AMOUNTS_WITH_AN_HOUR_LESS


async def test_the_amounts_of_a_large_job_are_brought_up_to_date(user: User, data_dir: Path) -> None:
    """RF-17, RNF-5: CA-9 of E2-H3, with 10 deliverables of 12 work orders with 1,50 hours each. The time is measured
    by hand (docs/prd/mediciones-rnf.md)."""
    job = _job_with_deliverables(10)
    for deliverable in job.deliverables:
        for line in deliverable.estimate_lines:
            job.set_hours(deliverable, line.work_order.code, Decimal("1.5"))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    assert _amounts(user)[2] == "4.120,05 €"

    _write_hours(user, 9, "140-100", "2,5")

    assert _amounts(user) == ["3.427,00 €", "719,67 €", "4.146,67 €", "2.073,34 €", "2.073,33 €"]


async def test_the_turnaround_is_rounded_up_and_the_time_for_revisions_is_twice_it(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RF-21, RNF-3: CA-3 of E2-H4, 8, 8,01 and 32 hours, without loading the page again."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-110", "8")
    assert _deadlines(user) == ["8 horas", "1 día laborable", "2 días laborables"]

    _write_hours(user, 0, "140-110", "8,01")
    assert _deadlines(user) == ["8,01 horas", "2 días laborables", "4 días laborables"]

    _write_hours(user, 0, "140-110", "32")
    assert _deadlines(user) == ["32 horas", "4 días laborables", "8 días laborables"]


async def test_the_hours_of_a_work_order_at_no_charge_count_for_the_turnaround(user: User, data_dir: Path) -> None:
    """RF-18, RF-19: CA-5 of E2-H4, one hour in the 140-107, at 0,00 €/h."""
    _store(data_dir, _deliverable_with_hours({}))
    await user.open("/encargo/20260031")

    _write_hours(user, 0, "140-107", "1")

    assert _amounts(user)[2] == "0,00 €"
    assert _deadlines(user) == ["1 hora", "1 día laborable", "2 días laborables"]


async def test_changing_some_hours_brings_the_deadlines_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RNF-5, RNF-7: CA-7 of E2-H4, from 8 to 6,8 hours, without loading the page again."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    assert _deadlines(user) == DEADLINES_20240024

    _write_hours(user, 1, "140-110", "6,8")

    assert _deadlines(user) == ["32 horas", "4 días laborables", "8 días laborables"]


async def test_removing_a_deliverable_brings_the_deadlines_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RF-11: E2-H4, the third deliverable has 9,7 hours, once the removal is confirmed."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")

    _remove(user, 2)
    await user.should_see(kind=ConfirmDialog)
    _answer(user, "Quitar")

    await user.should_see("23,5 horas")
    assert _deadlines(user) == ["23,5 horas", "3 días laborables", "6 días laborables"]


async def test_removing_a_work_order_brings_the_deadlines_of_the_job_up_to_date(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RF-42: CA-6 of E2-H4, the 140-109 with 0,2 hours of the second deliverable."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")

    _remove_work_order(user, 1, "140-109")

    assert _deadlines(user) == ["33 horas", "5 días laborables", "10 días laborables"]


async def test_the_deadlines_brought_up_to_date_count_what_another_tab_confirmed(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-18, RF-19, RNF-7, ADR-0016: E2-H4, the second tab removes a work order after the first has changed some
    hours."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _write_hours(user, 1, "140-110", "6,8")

    _remove_work_order(other, 1, "140-109")

    assert _deadlines(other) == ["31,8 horas", "4 días laborables", "8 días laborables"]


async def test_the_deadlines_of_a_large_job_are_brought_up_to_date(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RNF-5: CA-9 of E2-H4, with 10 deliverables of 12 work orders with 1,50 hours each. The time is
    measured by hand (docs/prd/mediciones-rnf.md)."""
    job = _job_with_deliverables(10)
    for deliverable in job.deliverables:
        for line in deliverable.estimate_lines:
            job.set_hours(deliverable, line.work_order.code, Decimal("1.5"))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    assert _deadlines(user) == ["180 horas", "23 días laborables", "46 días laborables"]

    _write_hours(user, 9, "140-100", "10")

    assert _deadlines(user) == ["188,5 horas", "24 días laborables", "48 días laborables"]


def _rush_box(user: User) -> ui.checkbox:
    [mark] = user.find(RushMark).elements
    [box] = [each for each in mark.descendants() if isinstance(each, ui.checkbox)]
    return box


def _press_rush(user: User) -> None:
    UserInteraction(user, {_rush_box(user)}, None).click()


def _stored_job(data_dir: Path) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return job


async def test_the_designer_is_told_when_the_rush_mark_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-13, RNF-7, RNF-10: CA-12 of E4-H1, the box stays checked and the amounts have the surcharge."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    refused = _refuse_to_save(monkeypatch)

    _press_rush(user)

    assert refused
    await user.should_see(CHANGE_NOT_SAVED)
    [mark] = user.find(RushMark).elements
    assert [each.value for each in mark.descendants() if isinstance(each, ui.checkbox)] == [True]
    assert _amounts(user)[1:4] == ["185,20 €", "116,68 €", "672,28 €"]


async def test_marking_a_job_as_rush_saves_the_pending_datum(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-13, RNF-7: the notice goes, and both the client that could not be saved and the mark are on disk."""
    _store(data_dir, job_20240024())
    await user.open("/encargo/20260031")
    with monkeypatch.context() as refusing:
        _refuse_to_save(refusing)
        _write(user, "Cliente", "Otro cliente")
        await user.should_see(CHANGE_NOT_SAVED)

    _press_rush(user)

    await user.should_not_see(CHANGE_NOT_SAVED)
    job = _stored_job(data_dir)
    assert (job.client_name, job.is_rush) == ("Otro cliente", True)


async def test_the_rush_mark_of_a_large_job_brings_everything_up_to_date(user: User, data_dir: Path) -> None:
    """RF-13, RF-37, RNF-5: CA-9 of E4-H1, with 10 deliverables of 12 work orders with 1,50 hours each, marking and
    unmarking. The time is measured by hand (docs/prd/mediciones-rnf.md)."""
    job = _job_with_deliverables(10)
    for deliverable in job.deliverables:
        for line in deliverable.estimate_lines:
            job.set_hours(deliverable, line.work_order.code, Decimal("1.5"))
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    amounts, deadlines = _amounts(user), _deadlines(user)

    _press_rush(user)

    assert _amounts(user) == ["3.405,00 €", "1.702,50 €", "1.072,58 €", "6.180,08 €", "3.090,04 €", "3.090,04 €"]
    assert _deadlines(user) == ["180 horas", "23 días laborables", "0 días laborables"]

    _press_rush(user)

    assert (_amounts(user), _deadlines(user)) == (amounts, deadlines)


def _rush_reference_job_with_a_pdf() -> Job:
    job = reference_job()
    job.set_rush(True)
    job.mark_pdf_generated(SOME_PDF)
    return job


def _is_rush_box_read_only(window: User) -> bool:
    box = _rush_box(window)
    return READ_ONLY_CLASS in box.classes and box.props.get("tabindex") == -1


async def test_the_rush_mark_of_a_job_with_a_pdf_is_seen_in_read_only(user: User, data_dir: Path) -> None:
    """RF-13, RF-40: CA-14 of E4-H1, checked and with the surcharge. That neither the pointer nor the keyboard changes
    it is checked in a real browser."""
    _store(data_dir, _rush_reference_job_with_a_pdf())

    await user.open("/encargo/20260031")

    assert (_rush_box(user).value, _is_rush_box_read_only(user)) == (True, True)
    assert _amounts(user)[1] == "185,20 €"


async def test_a_change_of_hours_in_a_tab_left_behind_keeps_the_rush_mark_and_shows_it(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-13, RNF-7, ADR-0016: CA-13 of E4-H1, the first tab marks the job and the second, which still shows it
    unmarked, changes some hours."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _press_rush(user)
    assert not _rush_box(other).value

    _write_hours(other, 1, "140-110", "7")

    assert _rush_box(other).value
    assert _amounts(other)[3] == "659,57 €"
    job = _stored_job(data_dir)
    assert (job.is_rush, dict(_stored_lines(data_dir)[1])["140-110"]) == (True, Decimal(7))


async def test_marking_what_another_tab_already_marked_leaves_it_marked(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-13, RNF-7, ADR-0016: the second tab still shows it unmarked, and marking it there is no error."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _press_rush(user)

    _press_rush(other)

    assert _rush_box(other).value
    assert _amounts(other)[3] == "672,28 €"
    assert _stored_job(data_dir).is_rush
    await other.should_not_see(CHANGE_NOT_SAVED)


async def test_leaving_a_field_unchanged_shows_the_rush_mark_of_another_tab_without_saving_again(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-13, RF-37, RF-19, RNF-7, ADR-0016: the second tab comes up to date, and giving its box the mark is not taken
    as pressing it."""
    _store(data_dir, job_20240024())
    other = await _open_twice(user, create_user)
    _press_rush(user)
    saves = _count_saves(monkeypatch)

    _leave(other, "Cliente")

    assert _rush_box(other).value
    assert _amounts(other)[1:4] == ["185,20 €", "116,68 €", "672,28 €"]
    assert _deadlines(other)[2] == "0 días laborables"
    assert saves == []


async def test_leaving_a_field_unchanged_shows_that_another_tab_unmarked_the_job(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-13, RF-37, RF-19, RNF-7, ADR-0016: the second tab, which still shows the job as rush, comes up to date."""
    job = job_20240024()
    job.set_rush(True)
    _store(data_dir, job)
    other = await _open_twice(user, create_user)
    _press_rush(user)
    assert _rush_box(other).value

    _leave(other, "Cliente")

    assert not _rush_box(other).value
    assert _amounts(other)[2] == "448,18 €"
    assert _deadlines(other)[2] == "10 días laborables"
    assert not _stored_job(data_dir).is_rush


def _page_fields_of(user: User) -> PageFields:
    """The register of the fields of the job page, which its JobSaver keeps. Looked up from the page, as a JobSaver
    with nothing to say is hidden and find() does not see it."""
    [page] = user.find(JobPage).elements
    [saver] = [each for each in page.descendants() if isinstance(each, JobSaver)]
    return saver.fields


async def test_what_is_written_in_any_field_is_taken_without_leaving_it(user: User, data_dir: Path) -> None:
    """RF-22, RNF-7: the client, the project, the start date, a note and some hours, written and not left, are all taken
    to the job and saved."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    for label, text in zip(FIELDS, ("Interiorismos García", "Reforma", "05/02/2027"), strict=True):
        _field(user, label).value = text
    _note_fields(user)[0].value = BATHROOM
    _hours_fields(user, 0)["140-110"].value = "8"

    assert _page_fields_of(user).take_pending()

    assert _stored(data_dir) == ("Interiorismos García", "Reforma", date(2027, 2, 5))
    assert _stored_deliverables(data_dir) == [(INTERIOR, BATHROOM)]
    assert dict(_stored_lines(data_dir)[0])["140-110"] == Decimal(8)


@pytest.mark.parametrize(("field", "text"), [("date", "31/02/2027"), ("hours", "1,234")])
async def test_what_is_not_valid_stays_pending_and_shows_its_error(
    user: User, data_dir: Path, field: str, text: str
) -> None:
    """RF-22, RF-43, RF-14: a date that does not exist or hours that are not valid are not taken, and their field says
    what is wrong, as on leaving it."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    written = _field(user, "Fecha de comienzo") if field == "date" else _hours_fields(user, 0)["140-110"]
    written.value = text

    assert not _page_fields_of(user).take_pending()

    assert written.error is not None
    assert _stored(data_dir)[2] is None


async def test_the_fields_of_a_removed_row_no_longer_count(user: User, data_dir: Path) -> None:
    """RF-22: hours that are not valid stop counting when their work order is removed, and so does the note of a removed
    deliverable."""
    _store(data_dir, _job_with_deliverables(1))
    await user.open("/encargo/20260031")
    _hours_fields(user, 0)["140-110"].value = "1,234"
    _note_fields(user)[0].value = BATHROOM

    _remove(user, 0)

    assert _page_fields_of(user).take_pending()


def _locked_job() -> Job:
    """The reference job of E3-H1 with its PDF generated, and a note in its second deliverable."""
    job = reference_job()
    job.set_deliverable_note(job.deliverables[1], BATHROOM)
    job.mark_pdf_generated(SOME_PDF)
    return job


async def _open_locked(user: User, data_dir: Path) -> None:
    _store(data_dir, _locked_job())
    await user.open("/encargo/20260031")


def _button_texts(user: User) -> list[str]:
    [page] = user.find(JobPage).elements
    return [each.text for each in page.descendants() if isinstance(each, ui.button)]


def _status(window: User) -> str:
    """The status the page shows. Not looked for as a text: the notice of a job with a PDF says "en preparación" too."""
    [badge] = window.find(ui.badge).elements
    return badge.text


def _inputs(user: User) -> list[ui.input]:
    return sorted(user.find(ui.input).elements, key=lambda each: each.id)


def _is_read_only(element: ui.element) -> bool:
    return "readonly" in element.props and element.props["readonly"] is not False


async def test_a_job_with_a_pdf_shows_its_data_in_read_only_fields(user: User, data_dir: Path) -> None:
    """RF-7, RF-40: the client, the project, the start date, the notes and the hours are shown in read only fields, not
    disabled ones, and there is no calendar."""
    await _open_locked(user, data_dir)

    values = [field.value for field in _inputs(user)]
    for value in ("Interiorismos García", "Reforma para baño estrecho", "05/02/2027", BATHROOM):
        assert value in values
    hours = [field.value for field in _inputs(user) if field.props["label"] == "Horas" and field.value]
    assert len(hours) > 1
    assert all(_is_read_only(field) and field.enabled for field in _inputs(user))
    await user.should_not_see(kind=ui.date)
    await user.should_not_see(kind=ui.menu)


def _reference_line(code: str, hours: str, amount: str) -> list[str]:
    """A work order as the page shows it: the 140-110 is charged at 7 €/h and the others at 22 €/h."""
    rate = "7,00 €/h" if code == "140-110" else "22,00 €/h"
    return [code, f"Orden {code}", hours, rate, f"{amount} €"]


# What the reference job shows, written by hand: 159,40 €, 117,60 € and 93,40 € in its three deliverables.
REFERENCE_ESTIMATES = [
    [
        _reference_line("130-100", "0,1", "2,20"),
        _reference_line("130-102", "0,2", "4,40"),
        _reference_line("140-100", "1", "22,00"),
        _reference_line("140-102", "0,3", "6,60"),
        _reference_line("140-103", "0,3", "6,60"),
        _reference_line("140-104", "0,2", "4,40"),
        _reference_line("140-105", "0,5", "11,00"),
        _reference_line("140-108", "0,7", "15,40"),
        _reference_line("140-109", "0,2", "4,40"),
        _reference_line("140-110", "8", "56,00"),
        _reference_line("140-111", "0,5", "11,00"),
        _reference_line("150-102", "0,7", "15,40"),
    ],
    [
        _reference_line("140-100", "0,5", "11,00"),
        _reference_line("140-102", "0,3", "6,60"),
        _reference_line("140-103", "0,2", "4,40"),
        _reference_line("140-104", "0,5", "11,00"),
        _reference_line("140-105", "0,4", "8,80"),
        _reference_line("140-108", "0,2", "4,40"),
        _reference_line("140-109", "0,2", "4,40"),
        _reference_line("140-110", "8", "56,00"),
        _reference_line("140-111", "0,5", "11,00"),
    ],
    [
        _reference_line("140-100", "0,2", "4,40"),
        _reference_line("140-102", "0,3", "6,60"),
        _reference_line("140-103", "0,2", "4,40"),
        _reference_line("140-104", "0,2", "4,40"),
        _reference_line("140-108", "0,1", "2,20"),
        _reference_line("140-109", "0,2", "4,40"),
        _reference_line("140-110", "8", "56,00"),
        _reference_line("140-111", "0,5", "11,00"),
    ],
]


def _reference_hours() -> list[str]:
    return [row[2] for rows in REFERENCE_ESTIMATES for row in rows]


async def test_a_job_with_a_pdf_shows_its_work_orders_amounts_and_deadlines(user: User, data_dir: Path) -> None:
    """RF-18, RF-19, RF-35, RF-40: CA-17, each work order with its code, description, hours, rate and amount, and the
    totals and deadlines of the job."""
    await _open_locked(user, data_dir)

    assert _shown_estimates(user) == REFERENCE_ESTIMATES
    [amounts] = user.find(JobAmounts).elements
    assert texts(amounts)[1:] == [
        "Subtotal",
        "370,40 €",
        "IVA (21 %)",
        "77,78 €",
        "Total",
        "448,18 €",
        "Anticipo (50 %)",
        "224,09 €",
        "Último pago",
        "224,09 €",
    ]
    [deadlines] = user.find(JobDeadlines).elements
    assert texts(deadlines)[1:] == [
        "Total de horas",
        "33,2 horas",
        "Plazo de realización",
        "5 días laborables",
        "Plazo de cambios",
        "10 días laborables",
    ]


async def test_a_job_with_a_pdf_has_nothing_to_add_or_remove_and_no_lists_to_choose_from(
    user: User, data_dir: Path
) -> None:
    """RF-40: its deliverables and work orders are shown with their amounts, without anything to add or remove."""
    await _open_locked(user, data_dir)

    await user.should_see(DeliverableList)
    for short_name in (each.short_name for each in _locked_job().deliverables):
        await user.should_see(short_name)
    await user.should_see("448,18 €")
    assert _button_texts(user) == [REOPEN]
    await user.should_not_see(kind=ui.select)
    await user.should_not_see(kind=DeliverablePicker)
    await user.should_not_see(kind=WorkOrderPicker)


async def test_the_documentation_of_a_job_with_a_pdf_cannot_be_checked_or_unchecked(user: User, data_dir: Path) -> None:
    """RF-12, RF-40: every kind of documentation is shown, checked or not, out of the reach of the keyboard and of the
    pointer, and without being disabled."""
    await _open_locked(user, data_dir)

    boxes = _checkboxes(user)
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    offered = {each.description for each in catalog.required_document_types}
    asked = {each.description for each in _locked_job().required_documents}
    assert len(boxes) == len(offered | asked)
    assert {box.text for box in boxes if box.value} == asked
    for box in boxes:
        assert box.enabled
        assert box.props["tabindex"] == -1
        assert READ_ONLY_CLASS in box.classes


async def test_leaving_a_field_of_a_job_with_a_pdf_saves_nothing(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-40, RNF-7: leaving a read only field, even with another text in it, does not try to save."""
    await _open_locked(user, data_dir)
    saved: list[Job] = []
    monkeypatch.setattr(SqliteJobRepository, "save", lambda _, job: saved.append(job))

    for field in _inputs(user):
        field.value = "1"
        UserInteraction(user, {field}, None).trigger("blur")

    assert saved == []
    await user.should_not_see(CHANGE_NOT_SAVED)


async def test_a_job_with_a_pdf_says_the_day_it_was_generated(user: User, data_dir: Path) -> None:
    """RF-5, RF-40, RNF-10: CA-17, a warning notice says "PDF generado el 01/02/2027." and what to do to change
    something, and stays in sight when the page scrolls."""
    await _open_locked(user, data_dir)

    [notice] = user.find(Notice).elements
    assert [each.text for each in notice.descendants() if isinstance(each, ui.label)] == [GENERATED_ON]
    assert "bg-warning" in notice.classes
    assert [each.text for each in notice.descendants() if isinstance(each, ui.button)] == [REOPEN]
    holder = notice.parent_slot.parent
    assert "sticky" in holder.classes
    assert isinstance(holder.parent_slot.parent, JobPage)


async def test_a_job_without_a_pdf_has_no_such_notice(user: User, data_dir: Path) -> None:
    """RF-40: a job that can be changed says nothing about a PDF."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")

    await user.should_not_see(Notice)


async def test_a_job_with_a_pdf_offers_no_element_that_changes_it(user: User, data_dir: Path) -> None:
    """RF-40: CA-17, of all the elements of the page, none that takes a value or an action can be used, but for the
    button that puts the job back "en preparación"."""
    await _open_locked(user, data_dir)

    [page] = user.find(JobPage).elements
    elements = list(page.descendants())
    assert [each.text for each in elements if isinstance(each, ui.button)] == [REOPEN]
    values = [each for each in elements if isinstance(each, ValueElement)]
    assert values
    for element in values:
        if isinstance(element, ui.input):
            assert _is_read_only(element), element.props.get("label")
        else:
            assert isinstance(element, ui.checkbox), element
            assert READ_ONLY_CLASS in element.classes
            assert element.props["tabindex"] == -1


async def test_the_page_of_a_job_just_generated_says_so_and_cannot_change_it(user: User, data_dir: Path) -> None:
    """RF-5, RF-40: CA-17, the same page passes to read only, with the day of the PDF, without being loaded again."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    [page] = user.find(JobPage).elements

    user.find(kind=ui.button, content="Generar contrato").click()

    today = format_date(contract_date(datetime.now(UTC)))
    await user.should_see(f"PDF generado el {today}.")
    assert list(user.find(JobPage).elements) == [page]
    assert _button_texts(user) == [REOPEN]
    assert all(_is_read_only(field) for field in _inputs(user))


async def test_the_list_keeps_the_job_generated_after_closing_the_tool(user: User, data_dir: Path) -> None:
    """RF-4, RF-5: CA-16, a new repository on the same data lists the job with "PDF generado" and the date."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    user.find(kind=ui.button, content="Generar contrato").click()
    await user.should_see("PDF generado")

    repository = SqliteJobRepository(data_dir)
    [job] = repository.list_jobs()
    repository.close()

    assert (job.status, job.last_pdf_date) == (JobStatus.PDF_GENERATED, contract_date(datetime.now(UTC)))


def _everything_of(data_dir: Path) -> tuple[object, ...]:
    """Everything of the job 20260031 that a page can change, as it is on disk."""
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    return (
        job.client_name,
        job.project_name,
        job.start_date,
        [
            (
                each.short_name,
                each.note,
                [(line.work_order.code, line.hours, line.work_order.rate) for line in each.estimate_lines],
            )
            for each in job.deliverables
        ],
        [each.description for each in job.required_documents],
        job.status,
        job.last_pdf,
    )


def _write_and_leave(window: User, field: ui.input, text: str) -> None:
    field.value = text
    UserInteraction(window, {field}, None).trigger("blur")


def _first_field(window: User, label: str) -> ui.input:
    """The first field with that label."""
    return min((each for each in window.find(ui.input).elements if each.props["label"] == label), key=lambda f: f.id)


def _press_first(window: User, text: str, *, of_work_order: bool) -> None:
    """Press the first button with that text, among those of the rows of the work orders or among the others."""
    [page] = window.find(JobPage).elements
    in_rows = {each for row in page.descendants() if isinstance(row, EstimateLineRow) for each in row.descendants()}
    buttons = [
        each
        for each in page.descendants()
        if isinstance(each, ui.button) and each.text == text and (each in in_rows) == of_work_order
    ]
    UserInteraction(window, {min(buttons, key=lambda each: each.id)}, None).click()


def _add_a_deliverable(window: User) -> None:
    [picker] = window.find(DeliverablePicker).elements
    picker.choose(INTERIOR)
    window.find(kind=ui.button, content="Añadir entregable").click()


def _add_a_work_order(window: User) -> None:
    [page] = window.find(JobPage).elements
    pickers = [each for each in page.descendants() if isinstance(each, WorkOrderPicker)]
    picker = min(pickers, key=lambda each: each.id)
    [shown] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    taken = {line.work_order.code for line in reference_job().deliverables[0].estimate_lines}
    categories = load_configuration(None, SAMPLE_DIR).catalog.categories
    code = next(order.code for each in categories for order in each.work_orders if order.code not in taken)
    assert code in shown.options
    picker.choose(code)
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    UserInteraction(window, {button}, None).click()


def _toggle_document(window: User, *, checked: bool) -> None:
    boxes = sorted(window.find(ui.checkbox).elements, key=lambda each: each.id)
    UserInteraction(window, {next(box for box in boxes if box.value is checked)}, None).click()


async def _remove_a_deliverable(window: User) -> None:
    _press_first(window, "Quitar", of_work_order=False)
    await window.should_see("Cancelar")
    _answer(window, "Quitar")


CHANGES: dict[str, Callable[[User], object]] = {
    "client": lambda window: _write_and_leave(window, _first_field(window, "Cliente"), "Otro"),
    "project": lambda window: _write_and_leave(window, _first_field(window, "Proyecto"), "Otro"),
    "start date": lambda window: _write_and_leave(window, _first_field(window, "Fecha de comienzo"), "01/03/2030"),
    "note": lambda window: _write_and_leave(window, _first_field(window, "Nota"), "Otra"),
    "hours": lambda window: _write_and_leave(window, _first_field(window, "Horas"), "99"),
    "rate": lambda window: _write_and_leave(window, _first_field(window, "Tarifa"), "99"),
    "invalid start date": lambda window: _write_and_leave(
        window, _first_field(window, "Fecha de comienzo"), "31/02/2027"
    ),
    "invalid hours": lambda window: _write_and_leave(window, _first_field(window, "Horas"), "1,234"),
    "invalid rate": lambda window: _write_and_leave(window, _first_field(window, "Tarifa"), "-1"),
    "add a deliverable": _add_a_deliverable,
    "remove a deliverable": _remove_a_deliverable,
    "add a work order": _add_a_work_order,
    "remove a work order": lambda window: _press_first(window, "Quitar", of_work_order=True),
    "check a document": lambda window: _toggle_document(window, checked=False),
    "uncheck a document": lambda window: _toggle_document(window, checked=True),
    "generate": lambda window: window.find(kind=ui.button, content="Generar contrato").click(),
}


async def _generate_with_two_windows(user: User, create_user: Callable[[], User], data_dir: Path) -> User:
    """The reference job in two windows, drawn before generating its contract in `user`. The other one is returned."""
    _store(data_dir, reference_job())
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/encargo/20260031")
    await other.open("/encargo/20260031")
    return other


def _shown(window: User) -> tuple[list[str], list[tuple[str, bool]]]:
    """What the fields and the checkboxes of a window show, in order."""
    boxes = sorted(window.find(ui.checkbox).elements, key=lambda each: each.id)
    return [field.value for field in _inputs(window)], [(box.text, box.value) for box in boxes]


def _pdfs_of(output_dir: Path) -> dict[str, bytes]:
    return {each.name: each.read_bytes() for each in output_dir.iterdir()}


async def _assert_left_as_generated(
    window: User, data_dir: Path, output_dir: Path, job: tuple[object, ...], pdfs: dict[str, bytes]
) -> None:
    await window.should_see(f"PDF generado el {format_date(contract_date(datetime.now(UTC)))}.")
    assert _everything_of(data_dir) == job
    assert _pdfs_of(output_dir) == pdfs
    assert all(_is_read_only(field) for field in _inputs(window))
    assert [row[2] for rows in _shown_estimates(window) for row in rows] == _reference_hours()
    # What it shows is what a page opened now shows: the data with which the contract went out.
    shown = _shown(window)
    await window.open("/encargo/20260031")
    assert shown == _shown(window)


@pytest.mark.parametrize("change", CHANGES)
async def test_another_window_cannot_change_a_job_with_a_pdf(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path, change: str
) -> None:
    """RF-40, RF-16, RNF-7: CA-18, a window drawn before generating changes neither the job nor its PDF, says that it
    has the PDF generated and shows the job as it went out."""
    other = await _generate_with_two_windows(user, create_user, data_dir)
    user.find(kind=ui.button, content="Generar contrato").click()
    job, pdfs = _everything_of(data_dir), _pdfs_of(output_dir)
    assert pdfs

    done = CHANGES[change](other)
    if asyncio.iscoroutine(done):
        await done

    await _assert_left_as_generated(other, data_dir, output_dir, job, pdfs)


async def test_a_removal_confirmed_after_generating_in_another_window_removes_nothing(
    user: User, create_user: Callable[[], User], data_dir: Path, output_dir: Path
) -> None:
    """RF-40, RF-11: CA-18, the question was open before the contract was generated."""
    other = await _generate_with_two_windows(user, create_user, data_dir)
    _press_first(other, "Quitar", of_work_order=False)
    await other.should_see("Cancelar")
    user.find(kind=ui.button, content="Generar contrato").click()
    job, pdfs = _everything_of(data_dir), _pdfs_of(output_dir)

    _answer(other, "Quitar")

    await _assert_left_as_generated(other, data_dir, output_dir, job, pdfs)


async def test_another_window_cannot_mark_as_rush_a_job_with_a_pdf(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-13, RF-40, RNF-7: CA-15 of E4-H1, the box of a window drawn before generating does not stay checked."""
    other = await _generate_with_two_windows(user, create_user, data_dir)
    user.find(kind=ui.button, content="Generar contrato").click()

    _press_rush(other)

    await other.should_see(f"PDF generado el {format_date(contract_date(datetime.now(UTC)))}.")
    assert (_rush_box(other).value, _is_rush_box_read_only(other)) == (False, True)
    assert _amounts(other)[2] == "448,18 €"
    job = _stored_job(data_dir)
    assert (job.is_rush, job.total()) == (False, Decimal("448.18"))


async def test_a_rush_job_put_back_in_draft_keeps_the_mark_and_can_be_unmarked(user: User, data_dir: Path) -> None:
    """RF-13, RF-40: CA-16 of E4-H1."""
    _store(data_dir, _rush_reference_job_with_a_pdf())
    await user.open("/encargo/20260031")

    _reopen(user)

    assert (_rush_box(user).value, _is_rush_box_read_only(user)) == (True, False)
    assert _stored_job(data_dir).is_rush
    _press_rush(user)
    assert not _stored_job(data_dir).is_rush
    assert _amounts(user)[2] == "448,18 €"


def _reopen(window: User) -> None:
    window.find(kind=ui.button, content=REOPEN).click()


async def test_the_rate_of_a_job_with_a_pdf_is_read_in_a_field_that_takes_nothing(user: User, data_dir: Path) -> None:
    """RF-16, RF-40: CA-11 of E6-H1."""
    await _open_locked(user, data_dir)
    before = _everything_of(data_dir)
    field = field_of(rows(user, 0)["140-100"], RateField)
    assert (field.value, _is_read_only(field)) == ("22,00", True)

    _write_and_leave(user, field, "30")

    assert _everything_of(data_dir) == before


async def test_the_rate_of_a_job_put_back_in_draft_can_be_changed(user: User, data_dir: Path) -> None:
    """RF-16, RF-40: CA-11 of E6-H1."""
    await _open_locked(user, data_dir)

    _reopen(user)
    write_rate(user, 0, "140-100", "30")

    assert _stored_rate(data_dir, "140-100") == Decimal(30)


def _notice_texts(window: User) -> list[str]:
    notices = sorted(window.find(Notice).elements, key=lambda each: each.id)
    return [label.text for notice in notices for label in notice.descendants() if isinstance(label, ui.label)]


def _list_row(window: User) -> dict[str, object]:
    [job_list] = window.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    [row] = table.rows
    return row


async def test_a_job_with_a_pdf_is_put_back_in_draft_with_one_click(user: User, data_dir: Path) -> None:
    """RF-40, RF-5, RF-7: CA-1, without any question, and the list shows it "en preparación" with the date of its last
    PDF."""
    await _open_locked(user, data_dir)
    [page] = user.find(JobPage).elements

    _reopen(user)

    # The same page, already drawn to be changed.
    assert list(user.find(JobPage).elements) == [page]
    await user.should_not_see(kind=ConfirmDialog)
    await user.should_not_see(Notice)
    assert _status(user) == "en preparación"
    assert REOPEN not in _button_texts(user)
    assert "Generar contrato" in _button_texts(user)
    assert not any(_is_read_only(field) for field in _inputs(user))
    assert _everything_of(data_dir)[-2:] == (JobStatus.DRAFT, SOME_PDF)

    await user.open("/")
    row = _list_row(user)
    assert (row["status"], row["last_pdf"]) == ("en preparación", "01/02/2027")


def _data_shown(window: User) -> tuple[object, ...]:
    """What the page shows of the job, in the order in which it is seen: the order of creation of its fields changes
    with the rows added and removed."""
    return (
        [_field(window, label).value for label in FIELDS],
        _shown_deliverables(window),
        _shown_notes(window),
        _shown_estimates(window),
        [box.text for box in _checkboxes(window) if box.value],
    )


async def test_everything_of_a_job_put_back_in_draft_can_be_changed(user: User, data_dir: Path) -> None:
    """RF-7, RF-40: CA-2, the client, the project, the start date, a note and some hours, and a deliverable, a work
    order and a kind of documentation added and removed, are all there when the job is opened again."""
    await _open_locked(user, data_dir)
    _reopen(user)
    before = _everything_of(data_dir)

    for change in (
        "client",
        "project",
        "start date",
        "note",
        "hours",
        "add a deliverable",
        "remove a deliverable",
        "add a work order",
        "remove a work order",
        "check a document",
        "uncheck a document",
    ):
        saved = _everything_of(data_dir)
        done = CHANGES[change](user)
        if asyncio.iscoroutine(done):
            await done
        # A removal goes on once its question is answered.
        await user.should_not_see(ConfirmDialog)
        assert _everything_of(data_dir) != saved, change

    after = _everything_of(data_dir)
    assert after[:3] == ("Otro", "Otro", date(2030, 3, 1))
    assert after != before
    shown = _data_shown(user)
    await user.open("/encargo/20260031")
    assert _data_shown(user) == shown
    repository = SqliteJobRepository(data_dir)
    total = repository.get(ContractNumber(2026, 31)).total()
    repository.close()
    await user.open("/")
    row = _list_row(user)
    assert (row["client"], row["project"], row["total"]) == ("Otro", "Otro", format_amount(total))


async def test_the_pdf_stays_as_it_was_while_the_job_is_corrected(user: User, data_dir: Path, output_dir: Path) -> None:
    """RF-40, RF-7: CA-3, putting the job back "en preparación" and changing it does not touch its PDF."""
    _store(data_dir, reference_job())
    await user.open("/encargo/20260031")
    user.find(kind=ui.button, content="Generar contrato").click()
    pdfs = _pdfs_of(output_dir)
    assert list(pdfs) == ["20260031 - Interiorismos García.pdf"]

    _reopen(user)
    _write_and_leave(user, _first_field(user, "Cliente"), "Otro cliente")
    _write_and_leave(user, _first_field(user, "Horas"), "99")

    assert _everything_of(data_dir)[0] == "Otro cliente"
    assert _pdfs_of(output_dir) == pdfs


async def test_a_job_that_cannot_be_put_back_in_draft_says_so_and_can_be_tried_again(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-40, RNF-7, RNF-10: CA-5, the notice says what to check, the job stays locked in every window and on disk, and
    once it can be written the same button puts it back."""
    await _open_locked(user, data_dir)
    before = _everything_of(data_dir)

    with monkeypatch.context() as unwritable:
        _refuse_to_save(unwritable)
        _reopen(user)
        _reopen(user)

        # Once, however many times it has failed.
        assert _notice_texts(user) == [GENERATED_ON, NOT_REOPENED]
        [_, failure] = sorted(user.find(Notice).elements, key=lambda each: each.id)
        assert "bg-negative" in failure.classes
        assert all(_is_read_only(field) for field in _inputs(user))
        assert _button_texts(user) == [REOPEN]
        assert _everything_of(data_dir) == before
        other = create_user()
        other.http_client.base_url = "http://localhost"
        await other.open("/encargo/20260031")
        assert _notice_texts(other) == [GENERATED_ON]
        assert all(_is_read_only(field) for field in _inputs(other))

    _reopen(user)

    await user.should_not_see(Notice)
    assert not any(_is_read_only(field) for field in _inputs(user))
    assert _everything_of(data_dir)[-2:] == (JobStatus.DRAFT, SOME_PDF)


async def test_a_window_left_behind_putting_the_job_back_in_draft_undoes_nothing(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-40, RNF-7: CA-14, no error, and the window shows the job as the other one has left it, to be changed."""
    await _open_locked(user, data_dir)
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await other.open("/encargo/20260031")
    _reopen(user)
    _write_and_leave(user, _first_field(user, "Proyecto"), "Reforma de baño y aseo")

    _reopen(other)

    await other.should_not_see(Notice)
    assert not other.notify.messages
    assert _status(other) == "en preparación"
    assert _first_field(other, "Proyecto").value == "Reforma de baño y aseo"
    assert not any(_is_read_only(field) for field in _inputs(other))
    assert _everything_of(data_dir)[1] == "Reforma de baño y aseo"
    _write_and_leave(other, _first_field(other, "Cliente"), "Otro cliente")
    assert _everything_of(data_dir)[:2] == ("Otro cliente", "Reforma de baño y aseo")


def _rate_field(user: User, deliverable: int, code: str) -> ui.input:
    return field_of(rows(user, deliverable)[code], RateField)


def _rates(user: User, code: str) -> list[str]:
    """The text of the field of the rate of that work order in each deliverable that has it."""
    return [row[3].removesuffix(" €/h") for lines in _shown_estimates(user) for row in lines if row[0] == code]


async def test_a_rate_field_left_wrong_keeps_it_and_then_takes_the_rate_it_had_before_the_job_changed_it(
    user: User, data_dir: Path
) -> None:
    """RF-16, RNF-7: CA-8; a field with a rate that is not valid keeps it while the rate is agreed in another
    deliverable. Writing there the rate the job had before is a change, which all the deliverables take."""
    _store(data_dir, _job_with_deliverables(2))
    await user.open("/encargo/20260031")
    write_rate(user, 0, "140-100", "22,505")

    write_rate(user, 1, "140-100", "30")

    assert _rates(user, "140-100") == ["22,505", "30,00"]
    assert _rate_field(user, 0, "140-100").props["error-message"] == str(InvalidRateError())

    write_rate(user, 0, "140-100", "22")

    assert _rates(user, "140-100") == ["22,00", "22,00"]
    assert not _rate_field(user, 0, "140-100").props["error"]
    assert _stored_rate(data_dir, "140-100") == Decimal(22)


@pytest.mark.parametrize("text", ["30,00", "-1", "1" + "0" * 27], ids=["unchanged", "not valid", "too big"])
async def test_leaving_a_rate_field_saves_a_rate_that_could_not_be_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    """RNF-7: the field is left as it was, or with a rate that is not taken, and the save that failed is tried again."""
    job = _deliverable_with_hours({"140-100": "1"})
    _store(data_dir, job)
    await user.open("/encargo/20260031")
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        write_rate(user, 0, "140-100", "30")
        await user.should_see(CHANGE_NOT_SAVED)

    write_rate(user, 0, "140-100", text)

    await user.should_not_see(CHANGE_NOT_SAVED)
    assert _stored_rate(data_dir, "140-100") == Decimal(30)
    if text != "30,00":
        expected = RATE_TOO_BIG if text.startswith("1") else str(InvalidRateError())
        assert _rate_field(user, 0, "140-100").props["error-message"] == expected


async def test_writing_the_rate_of_a_work_order_removed_in_another_tab_takes_its_rows_off_the_page(
    user: User, create_user: Callable[[], User], data_dir: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """RF-16, RF-42, RNF-7, ADR-0016: the first tab removes the 140-109 from all the deliverables; the second writes its
    rate, and its rows go with no error."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    _remove_work_order(user, 0, "140-109")
    _remove_work_order(user, 1, "140-109")

    write_rate(other, 0, "140-109", "30")

    assert all("140-109" not in _codes(lines) for lines in _shown_estimates(other))
    assert all("140-109" not in dict(lines) for lines in _stored_lines(data_dir))
    assert "Traceback" not in caplog.text
    assert "has been deleted" not in caplog.text


async def test_a_removal_not_saved_in_another_tab_is_told_when_its_rate_is_written_here(
    user: User, create_user: Callable[[], User], data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-16, RF-42, RNF-7, ADR-0016: the first tab removes the 140-109 and it cannot be saved. The second writes its
    rate: its row goes there too, so it has to be told as well."""
    _store(data_dir, _job_with_deliverables(1))
    other = await _open_twice(user, create_user)
    with monkeypatch.context() as failing:
        _refuse_to_save(failing)
        _remove_work_order(user, 0, "140-109")

        write_rate(other, 0, "140-109", "30")

        await other.should_see(CHANGE_NOT_SAVED)
    assert "140-109" not in _codes(_shown_estimates(other)[0])


async def test_the_rate_of_a_work_order_removed_from_one_deliverable_in_another_tab_is_taken_in_the_rest(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-16, RF-42, ADR-0016: the first tab removes the 140-109 from the first deliverable; the second writes its rate
    there, the row goes and the other deliverable, which keeps the work order, takes the rate."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    _remove_work_order(user, 0, "140-109")

    write_rate(other, 0, "140-109", "30")

    assert "140-109" not in _codes(_shown_estimates(other)[0])
    assert _rates(other, "140-109") == ["30,00"]
    repository = SqliteJobRepository(data_dir)
    stored = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert [
        line.work_order.rate
        for deliverable in stored.deliverables
        for line in deliverable.estimate_lines
        if line.work_order.code == "140-109"
    ] == [Decimal(30)]


@pytest.mark.parametrize(
    "change",
    [
        lambda window: _write_hours(window, 0, "140-110", "8"),
        lambda window: _leave_hours(window, 0, "140-110"),
        lambda window: _remove_work_order(window, 0, "140-111"),
    ],
    ids=["writing hours", "leaving hours unchanged", "removing a work order"],
)
async def test_a_tab_left_behind_shows_the_rate_agreed_in_another_in_all_the_deliverables(
    user: User, create_user: Callable[[], User], data_dir: Path, change: Callable[[User], None]
) -> None:
    """RF-16, ADR-0016: a work order never shows two rates, though the change is made in one deliverable only."""
    _store(data_dir, _job_with_deliverables(2))
    other = await _open_twice(user, create_user)
    write_rate(user, 0, "140-100", "30")

    change(other)

    assert _rates(other, "140-100") == ["30,00", "30,00"]
    assert _stored_rate(data_dir, "140-100") == Decimal(30)
