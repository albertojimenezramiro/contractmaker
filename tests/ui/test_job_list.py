"""Creating jobs, listing them on the home page and opening them from the list."""

from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobNotSavedError, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import AMOUNT_CLASSES, STATUS_CELL, EmptyState, Notice
from contractmaker.ui.job_list import JobList, job_row
from tests.reference_jobs import SOME_PDF, job_20240024


def _first_number_of_this_year() -> int:
    return datetime.now(ZoneInfo("Europe/Madrid")).year * 10_000 + 25


def _rows(user: User) -> list[tuple[int, str, str]]:
    # Through JobList and not user.find(ui.table): with no jobs the table is hidden, and find() skips it.
    [job_list] = user.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    return [(row["contract_number"], row["client"], row["status"]) for row in table.rows]


NO_JOBS = "Todavía no hay encargos. Crea el primero con el formulario de arriba."
INVALID_DATE = "La fecha no existe. Escríbela como dd/mm/aaaa"
NOT_SAVED = "No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos."


def _field(user: User, label: str) -> ui.input:
    [field] = user.find(kind=ui.input, content=label).elements
    return field


def _fill(user: User, client_name: str = "", project_name: str = "", start_date: str = "") -> None:
    for label, text in (("Cliente", client_name), ("Proyecto", project_name), ("Fecha de comienzo", start_date)):
        _field(user, label).value = text


def _create(user: User, client_name: str = "", project_name: str = "", start_date: str = "") -> None:
    _fill(user, client_name, project_name, start_date)
    user.find("Crear encargo").click()


async def _back_to_the_list(user: User) -> None:
    """From the page that creating a job opens, back to the list with "← Encargos"."""
    # Waiting for the page first: the navigation to it is still pending right after the click that creates the job.
    await user.should_see("← Encargos")
    user.find("← Encargos").trigger("click")
    await user.should_see("Preparación de ofertas y contratos")


def _stored(data_dir: Path) -> list[tuple[ContractNumber, str, str, date | None, JobStatus]]:
    repository = SqliteJobRepository(data_dir)
    jobs = repository.list_jobs()
    repository.close()
    return [(job.contract_number, job.client_name, job.project_name, job.start_date, job.status) for job in jobs]


def _store(data_dir: Path, *jobs: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    for job in jobs:
        repository.add(job)
    repository.close()


async def test_a_created_job_is_in_the_list_on_going_back(user: User, data_dir: Path) -> None:
    """RF-1, RF-2, RF-5: a new job is listed with its number, its client and "en preparación", and is saved."""
    await user.open("/")
    assert _rows(user) == []

    _create(user, "Interiorismos García")
    await _back_to_the_list(user)

    number = _first_number_of_this_year()
    assert _rows(user) == [(number, "Interiorismos García", "en preparación")]
    repository = SqliteJobRepository(data_dir)
    assert repository.get(ContractNumber.from_int(number)).client_name == "Interiorismos García"
    repository.close()


async def test_jobs_are_listed_from_the_highest_number_with_their_status(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: the stored jobs are shown in descending order with their status in Spanish."""
    sent = Job(ContractNumber(2026, 26), client_name="Óscar Armendía Pérez")
    sent.mark_pdf_generated(SOME_PDF)
    _store(
        data_dir, Job(ContractNumber(2026, 25), client_name="Interiorismos García"), Job(ContractNumber(2026, 27)), sent
    )

    await user.open("/")

    assert _rows(user) == [
        (20260027, "", "en preparación"),
        (20260026, "Óscar Armendía Pérez", "PDF generado"),
        (20260025, "Interiorismos García", "en preparación"),
    ]
    [table] = user.find(ui.table).elements
    labels = ["Número", "Cliente", "Proyecto", "Importe total", "Último PDF", "Estado"]
    assert [column["label"] for column in table.columns] == labels


async def test_two_users_get_different_consecutive_numbers(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-2, RNF-7: two tabs creating one job each do not repeat the number, and both jobs are listed (CA-11)."""
    existing = _first_number_of_this_year() - 25 + 40
    _store(data_dir, Job(ContractNumber.from_int(existing), client_name="Interiorismos García"))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/")
    await other.open("/")

    _create(user, "Primera pestaña")
    await user.should_see(f"Encargo {existing + 1}")
    _create(other, "Segunda pestaña")
    await other.should_see(f"Encargo {existing + 2}")

    expected = [
        (existing + 2, "Segunda pestaña", "en preparación"),
        (existing + 1, "Primera pestaña", "en preparación"),
        (existing, "Interiorismos García", "en preparación"),
    ]
    await other.open("/")
    assert _rows(other) == expected
    await user.open("/")
    assert _rows(user) == expected


async def test_a_job_is_created_with_its_three_data(user: User, data_dir: Path) -> None:
    """RF-1, RF-43: CA-1, the client, the project and 05/02/2027 are saved as the 5th of February, in preparation."""
    await user.open("/")
    _create(user, "Interiorismos García", "Reforma para baño estrecho", "05/02/2027")
    assert _stored(data_dir) == [
        (
            ContractNumber.from_int(_first_number_of_this_year()),
            "Interiorismos García",
            "Reforma para baño estrecho",
            date(2027, 2, 5),
            JobStatus.DRAFT,
        )
    ]


async def test_creating_a_job_opens_its_page_with_its_number(user: User) -> None:
    """RF-2: CA-2, creating a job opens its page, where the number is seen without looking for it, and there is no
    notification."""
    await user.open("/")
    _create(user, "Interiorismos García", "Reforma para baño estrecho", "05/02/2027")

    await user.should_see(f"Encargo {_first_number_of_this_year()}")
    fields = [_field(user, label).value for label in ("Cliente", "Proyecto", "Fecha de comienzo")]
    assert fields == ["Interiorismos García", "Reforma para baño estrecho", "05/02/2027"]
    assert not user.notify.messages


async def test_a_job_can_be_created_with_only_the_client(user: User, data_dir: Path) -> None:
    """RF-1: CA-3, the job has no project nor start date and is in the list."""
    await user.open("/")
    _create(user, "Interiorismos García")
    await _back_to_the_list(user)
    number = _first_number_of_this_year()
    assert _stored(data_dir) == [(ContractNumber.from_int(number), "Interiorismos García", "", None, JobStatus.DRAFT)]
    assert _rows(user) == [(number, "Interiorismos García", "en preparación")]


async def test_a_job_can_be_created_with_no_data(user: User, data_dir: Path) -> None:
    """RF-1: CA-4, the three data may be left empty."""
    await user.open("/")
    _create(user)
    assert _stored(data_dir) == [(ContractNumber.from_int(_first_number_of_this_year()), "", "", None, JobStatus.DRAFT)]


async def test_data_made_only_of_spaces_are_empty(user: User, data_dir: Path) -> None:
    """RF-1: CA-5, a client, a project and a start date made only of spaces are saved empty, with no error."""
    await user.open("/")
    _create(user, "   ", "  ", "   ")
    assert _stored(data_dir) == [(ContractNumber.from_int(_first_number_of_this_year()), "", "", None, JobStatus.DRAFT)]
    assert not _field(user, "Fecha de comienzo").error


async def test_the_three_fields_are_empty_on_going_back_after_creating(user: User) -> None:
    """RF-1: the form is ready for the next job, which does not take the data of the previous one by accident."""
    await user.open("/")
    _create(user, "Interiorismos García", "Reforma para baño estrecho", "05/02/2027")
    await _back_to_the_list(user)
    assert [_field(user, label).value for label in ("Cliente", "Proyecto", "Fecha de comienzo")] == ["", "", ""]


async def test_a_wrong_date_shows_its_error_on_leaving_the_field(user: User, data_dir: Path) -> None:
    """RF-43, RNF-10: on leaving the field with "31/02/2027" the error shows without pressing the button, and the
    field keeps what was written; leaving it with a valid date, or empty, takes the error away."""
    await user.open("/")
    start_date = _field(user, "Fecha de comienzo")

    _fill(user, start_date="31/02/2027")
    user.find(kind=ui.input, content="Fecha de comienzo").trigger("blur")
    assert (start_date.error, start_date.value) == (INVALID_DATE, "31/02/2027")
    assert _stored(data_dir) == []

    for text in ("28/02/2027", "31/02/2027", ""):
        start_date.value = text
        user.find(kind=ui.input, content="Fecha de comienzo").trigger("blur")
        assert start_date.error == (INVALID_DATE if text == "31/02/2027" else None)


async def test_choosing_a_day_in_the_calendar_takes_the_date_error_away(user: User) -> None:
    """RF-43: a day chosen in the calendar is checked at once, without leaving the field."""
    await user.open("/")
    start_date = _field(user, "Fecha de comienzo")
    _fill(user, start_date="31/02/2027")
    user.find(kind=ui.input, content="Fecha de comienzo").trigger("blur")
    assert start_date.error == INVALID_DATE

    user.find(ui.date).trigger("update:model-value", "28/02/2027")

    assert (start_date.error, start_date.value) == (None, "28/02/2027")


@pytest.mark.parametrize("text", ["31/02/2027", "mañana"])
async def test_a_wrong_date_creates_nothing_until_it_is_corrected(user: User, data_dir: Path, text: str) -> None:
    """RF-43, RNF-10: CA-12, a date that does not exist or a text that is not a date shows the error and creates
    nothing; with "28/02/2027" the job is created and the error goes."""
    await user.open("/")
    start_date = _field(user, "Fecha de comienzo")

    _create(user, "Interiorismos García", start_date=text)
    assert (start_date.error, start_date.value) == (INVALID_DATE, text)
    assert _stored(data_dir) == []
    assert _rows(user) == []

    _create(user, "Interiorismos García", start_date="28/02/2027")
    assert [job_date for _, _, _, job_date, _ in _stored(data_dir)] == [date(2027, 2, 28)]
    assert start_date.error is None


async def test_a_start_date_before_today_is_accepted(user: User, data_dir: Path) -> None:
    """RF-43: CA-13, 01/12/2026 is before today and the job is created with it, with no error."""
    await user.open("/")
    _create(user, "Interiorismos García", start_date="01/12/2026")
    assert [job_date for _, _, _, job_date, _ in _stored(data_dir)] == [date(2026, 12, 1)]
    assert _field(user, "Fecha de comienzo").error is None


async def test_the_designer_is_told_when_the_job_is_not_saved(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-7, RNF-10: CA-10, if the job cannot be written the notice says so in Spanish, the job is not listed, the
    client stays in its field and the error goes to the log; after an attempt that goes well, the notice goes."""
    original_add = SqliteJobRepository.add

    def refuse(repository: SqliteJobRepository, job: Job) -> None:
        raise JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "add", refuse)
    await user.open("/")
    await user.should_not_see(NOT_SAVED)

    _create(user, "Interiorismos García")
    await user.should_see(NOT_SAVED)
    assert _rows(user) == []
    assert _field(user, "Cliente").value == "Interiorismos García"
    assert not user.notify.messages
    [record] = [record for record in caplog.records if record.name == "contractmaker.ui.new_job_form"]
    assert record.exc_info is not None
    assert record.exc_info[0] is JobNotSavedError

    monkeypatch.setattr(SqliteJobRepository, "add", original_add)
    [notice] = user.find(Notice).elements
    user.find("Crear encargo").click()
    assert not notice.visible
    await _back_to_the_list(user)
    await user.should_not_see(NOT_SAVED)
    assert _rows(user) == [(_first_number_of_this_year(), "Interiorismos García", "en preparación")]


async def test_a_day_unselected_in_the_calendar_leaves_the_date_empty(user: User, data_dir: Path) -> None:
    """RF-1, RF-43: choosing a day and unselecting it in the calendar empties the date, and the job is created
    without one, with no error."""
    await user.open("/")
    [calendar] = user.find(ui.date).elements
    calendar.set_value("05/02/2027")
    # Quasar sends null when the chosen day is pressed again.
    calendar.set_value(None)

    user.find(kind=ui.input, content="Fecha de comienzo").trigger("blur")
    user.find("Crear encargo").click()

    assert _stored(data_dir) == [(ContractNumber.from_int(_first_number_of_this_year()), "", "", None, JobStatus.DRAFT)]
    assert _field(user, "Fecha de comienzo").error is None


async def test_a_bug_when_creating_is_not_reported_as_a_job_not_saved(
    user: User, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-7, ADR-0016: only a job not saved shows its notice; a programming error is not blamed on the data
    directory and comes out as an error."""

    def fail(repository: SqliteJobRepository, job: Job) -> None:
        raise RuntimeError("a bug")

    monkeypatch.setattr(SqliteJobRepository, "add", fail)
    await user.open("/")

    _create(user, "Interiorismos García")
    await user.should_not_see(NOT_SAVED)
    assert [record.levelname for record in caplog.records if record.exc_info] == ["ERROR"]
    # The error is the expected outcome here, so it must not fail the test as an unexpected one.
    caplog.clear()


def _row(number: int, client: str = "", project: str = "", status: str = "en preparación") -> dict[str, str | int]:
    """The row of a job with no deliverables and no PDF generated."""
    return {
        "contract_number": number,
        "client": client,
        "project": project,
        "total": "0,00 €",
        "last_pdf": "sin generar",
        "status": status,
    }


def _table(user: User) -> ui.table:
    [table] = user.find(ui.table).elements
    return table


async def test_each_job_shows_its_six_data_without_opening_it(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: CA-1, the number, the client, the project, the total, the last PDF and the status."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García", "Reforma para baño estrecho"))

    await user.open("/")

    table = _table(user)
    assert table.rows == [_row(20260031, "Interiorismos García", "Reforma para baño estrecho")]
    assert [column["field"] for column in table.columns] == list(table.rows[0])


async def test_the_jobs_go_from_the_highest_number_whatever_their_year(user: User, data_dir: Path) -> None:
    """RF-5: CA-2, 20270033, 20260032 and 20260031."""
    _store(data_dir, Job(ContractNumber(2026, 31)), Job(ContractNumber(2026, 32)), Job(ContractNumber(2027, 33)))
    await user.open("/")
    assert [row["contract_number"] for row in _table(user).rows] == [20270033, 20260032, 20260031]


async def test_the_status_of_each_job_is_shown_in_spanish_with_its_badge(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: 20260031 is "en preparación" and 20260032, "PDF generado", each drawn as a status badge."""
    generated = Job(ContractNumber(2026, 32))
    generated.mark_pdf_generated(SOME_PDF)
    _store(data_dir, Job(ContractNumber(2026, 31)), generated)

    await user.open("/")

    table = _table(user)
    assert [row["status"] for row in table.rows] == ["PDF generado", "en preparación"]
    assert table.slots["body-cell-status"].template == STATUS_CELL


async def test_an_empty_datum_is_shown_blank(user: User, data_dir: Path) -> None:
    """RF-5: CA-6, no client and no project leave their cells blank, and the rest is shown."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    assert _table(user).rows == [_row(20260031)]


async def test_a_long_text_is_shown_whole(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: CA-8, a project of 150 characters is whole in its row and the table wraps it in lines."""
    project = ("Reforma integral de la vivienda unifamiliar " * 4)[:149] + "."
    assert len(project) == 150
    _store(data_dir, Job(ContractNumber(2026, 31), project_name=project))

    await user.open("/")

    table = _table(user)
    assert table.rows[0]["project"] == project
    assert table.props["wrap-cells"] is True


async def test_the_total_is_aligned_as_an_amount_and_a_missing_pdf_is_secondary_text(
    user: User, data_dir: Path
) -> None:
    """RF-5, RNF-10: the total goes to the right like every amount, and "sin generar" in the muted color."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    table = _table(user)
    [total] = [column for column in table.columns if column["name"] == "total"]
    assert (total["align"], total["classes"]) == ("right", AMOUNT_CLASSES)
    template = table.slots["body-cell-last_pdf"].template
    assert "props.value === 'sin generar' ? 'text-muted'" in template
    assert "{{ props.value }}" in template


def test_the_row_of_a_job_with_a_pdf_gives_its_date() -> None:
    """RF-5, RNF-10: the date of the last PDF is written "dd/mm/aaaa"; no stored job has one until PDFs exist."""
    assert (
        job_row(Job(ContractNumber(2026, 31), last_pdf=GeneratedPdf(date(2026, 12, 16), "20260031.pdf")))["last_pdf"]
        == "16/12/2026"
    )


async def test_with_no_jobs_the_list_says_so_and_points_to_the_form(user: User) -> None:
    """RF-6: CA-3, the notice is where the list goes, on the same page as the form and below it."""
    await user.open("/")

    await user.should_see(NO_JOBS)
    await user.should_not_see(kind=ui.table)
    [empty] = user.find(EmptyState).elements
    [button] = user.find("Crear encargo").elements
    # Elements are numbered as they are created, top to bottom.
    assert button.id < empty.id


async def test_after_creating_the_first_job_the_list_replaces_the_notice(user: User) -> None:
    """RF-6: CA-4, on going back the notice is gone and the job is listed."""
    await user.open("/")
    await user.should_see(NO_JOBS)

    _create(user, "Interiorismos García")
    await _back_to_the_list(user)

    await user.should_not_see(NO_JOBS)
    await user.should_see(kind=ui.table)
    assert _rows(user) == [(_first_number_of_this_year(), "Interiorismos García", "en preparación")]


async def test_a_list_with_jobs_has_no_notice_of_an_empty_one(user: User, data_dir: Path) -> None:
    """RF-6: with a job stored, the list is opened without the notice."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    await user.should_not_see(NO_JOBS)
    await user.should_see(kind=ui.table)


async def test_the_header_of_the_list_stays_while_the_rows_scroll(user: User, data_dir: Path) -> None:
    """RF-5: the table has the class whose header stays in place (the rule is in the theme)."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    assert "sticky-header" in _table(user).classes


async def test_500_jobs_are_all_in_the_list_with_their_six_data(user: User, data_dir: Path) -> None:
    """RF-5, RNF-6: CA-5, no paging: every job is a row. The time is measured by hand (docs/prd/mediciones-rnf.md)."""
    numbers = range(20260001, 20260501)
    _store(
        data_dir,
        *(
            Job(ContractNumber.from_int(number), "Interiorismos García", "Reforma para baño estrecho")
            for number in numbers
        ),
    )

    await user.open("/")

    table = _table(user)
    assert table.rows == [
        _row(number, "Interiorismos García", "Reforma para baño estrecho") for number in reversed(numbers)
    ]
    assert table.props["pagination"] == {"rowsPerPage": 0}


async def test_a_job_created_in_another_tab_is_there_when_the_list_is_opened_again(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-5, RNF-7: CA-7, the second tab, open before the job was created, lists it when it loads the list again."""
    existing = _first_number_of_this_year() - 25 + 31
    _store(data_dir, Job(ContractNumber.from_int(existing)))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/")
    await other.open("/")

    _create(user)
    await user.should_see(f"Encargo {existing + 1}")
    await other.open("/")

    assert [row["contract_number"] for row in _table(other).rows] == [existing + 1, existing]


def test_the_row_writes_the_total_the_domain_calculates() -> None:
    """RF-5, RF-17, RNF-10: the total of the contract 20240024, with its VAT, written as the designer reads it."""
    assert job_row(job_20240024())["total"] == "448,18 €"


async def test_the_date_of_the_last_pdf_is_never_split_in_lines(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: neither "sin generar", a date nor the title of the column wraps, however long the other texts."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    [last_pdf] = [column for column in _table(user).columns if column["name"] == "last_pdf"]
    assert (last_pdf["classes"], last_pdf["headerClasses"]) == ("whitespace-nowrap", "whitespace-nowrap")


def _press_row(user: User, number: int) -> None:
    # What the browser sends with the arguments the list asks for: nothing of the event, and only the number of the row.
    user.find(ui.table).trigger("rowClick", [{}, {"contract_number": number}])


async def test_pressing_the_row_of_a_job_opens_it(user: User, data_dir: Path) -> None:
    """RF-7: CA-1 of E1-H3, from the list to the page of the job of the row pressed, with its data."""
    _store(
        data_dir,
        Job(ContractNumber(2026, 31), "Interiorismos García"),
        Job(ContractNumber(2026, 32), "Óscar Armendía Pérez"),
    )
    await user.open("/")

    _press_row(user, 20260031)

    await user.should_see("Encargo 20260031")
    await user.should_see("en preparación")
    fields = [_field(user, label).value for label in ("Cliente", "Proyecto", "Fecha de comienzo")]
    assert fields == ["Interiorismos García", "", ""]


async def test_the_list_asks_the_browser_only_for_the_number_of_the_pressed_row(user: User, data_dir: Path) -> None:
    """RF-7: the event of the row brings only what opening the job needs."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")
    [listener] = [each for each in _table(user)._event_listeners.values() if each.type == "rowClick"]
    assert listener.args == [[], ["contract_number"]]


async def test_the_number_of_a_job_is_a_link_to_its_page(user: User, data_dir: Path) -> None:
    """RF-7, RNF-2: the number is a real link, reached with the keyboard and opened in another tab, to the address of
    the page; it stops the click, so that opening it in another tab does not open the job in this one too."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/")

    template = _table(user).slots["body-cell-contract_number"].template

    link = """<a class="nicegui-link" :href="'/encargo/' + props.value" @click.stop>{{ props.value }}</a>"""
    assert link in template
    assert """<q-td :props="props">""" in template
    await user.open("/encargo/20260031")
    await user.should_see("Encargo 20260031")


async def test_the_list_shows_the_total_calculated_for_a_job(user: User, data_dir: Path) -> None:
    """RF-5, RF-17, RNF-10: CA-7 of E2-H3, the total with VAT of the contract 20240024."""
    _store(data_dir, job_20240024())

    await user.open("/")

    [table] = user.find(ui.table).elements
    assert [row["total"] for row in table.rows] == ["448,18 €"]
