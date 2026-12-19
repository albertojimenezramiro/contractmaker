"""The page of a job: its data, the changes made to them and the way back to the list."""

from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobNotSavedError
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import EmptyState, Notice
from contractmaker.ui.job_list import JobList

FIELDS = ("Cliente", "Proyecto", "Fecha de comienzo")
CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."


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


def _field(user: User, label: str) -> ui.input:
    [field] = user.find(kind=ui.input, content=label).elements
    return field


def _leave(user: User, label: str) -> None:
    user.find(kind=ui.input, content=label).trigger("blur")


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
    await user.should_see("en preparación")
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


async def test_the_start_date_of_a_job_is_read_only(user: User, data_dir: Path) -> None:
    """RF-7: the client and the project take changes; the start date takes none that would not be kept, and the
    calendar, which would write one, is not there."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    assert [bool(_field(user, label).props.get("readonly")) for label in FIELDS] == [False, False, True]
    await user.should_not_see(kind=ui.date)


async def test_the_contract_number_is_text_and_is_in_no_field(user: User, data_dir: Path) -> None:
    """RF-7, RF-2: CA-8, the number is in the title of the page and there is no field to change it."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")

    await user.should_see("Encargo 20260031")
    fields = user.find(kind=ui.input).elements
    assert len(fields) == 3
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
    generated.mark_pdf_generated()
    _store(data_dir, generated)

    await user.open("/encargo/20260031")

    await user.should_see("PDF generado")
    await user.should_not_see("en preparación")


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
    """RF-7, RNF-7: only a change is saved, also after one has been saved."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    saved = _count_saves(monkeypatch)
    await user.open("/encargo/20260031")

    _leave(user, "Cliente")
    _leave(user, "Proyecto")
    assert saved == []

    _write(user, "Cliente", "Estudio Martín")
    _leave(user, "Cliente")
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
    [record] = [record for record in caplog.records if record.name == "contractmaker.ui.job_data_form"]
    assert record.exc_info is not None
    assert record.exc_info[0] is JobNotSavedError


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
