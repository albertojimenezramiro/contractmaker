"""What only a real browser sees, which the `User` fixture of NiceGUI cannot (ADR-0021)."""

import re
from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from playwright.sync_api import Locator, Page, expect

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from tests.reference_jobs import reference_job

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
INTERIOR = "Perspectiva peatonal interior"
JOB_NUMBER = ContractNumber(2026, 31)


def _stored(data_dir: Path, number: ContractNumber = JOB_NUMBER) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(number)
    repository.close()
    return job


def _job_with_six_deliverables_and_all_the_documents() -> Job:
    job = Job(
        JOB_NUMBER,
        "Interiorismos García",
        "Reforma para baño estrecho",
        deliverables=[Deliverable(INTERIOR, "...", f"Nota {position}") for position in range(1, 7)],
    )
    for document in load_configuration(None, SAMPLE_DIR).catalog.required_document_types:
        job.add_required_document(document)
    return job


def _longest_job() -> Job:
    """The job above, with one more deliverable that has its 12 work orders, with hours in the longest ones."""
    job = _job_with_six_deliverables_and_all_the_documents()
    interior = next(
        each for each in load_configuration(None, SAMPLE_DIR).catalog.deliverable_types if each.short_name == INTERIOR
    )
    deliverable = job.add_deliverable(interior)
    for code in ("140-104", "140-105", "140-110"):
        job.set_hours(deliverable, code, Decimal("1234.5"))
    return job


def test_a_double_click_on_remove_takes_away_only_one_deliverable(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-9, E1-H4 AR-1: when the row goes, the one below comes under the cursor; the second click must not remove it."""
    page = new_page()
    page.goto(start_app(_job_with_six_deliverables_and_all_the_documents()) + "/encargo/20260031")
    buttons = page.get_by_role("button", name="Quitar")
    expect(buttons).to_have_count(6)
    _double_click(page, buttons.nth(1))

    page.wait_for_timeout(600)
    expect(buttons).to_have_count(5)
    assert len(_stored(data_dir).deliverables) == 5


def _double_click(page: Page, button: Locator) -> None:
    """The two clicks of a double click where the button is, 120 ms apart, as a hand does: the second one has "detail"
    2, and reaches whatever is there by then."""
    box = button.bounding_box()
    assert box is not None
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    page.mouse.up()
    page.wait_for_timeout(120)
    page.mouse.down(click_count=2)
    page.mouse.up(click_count=2)


def test_a_double_click_on_remove_takes_away_only_one_work_order(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-42, RNF-7, ADR-0021: when the row of a work order goes, the one below comes under the cursor; the second click
    must not remove it."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    buttons = page.locator(".grid > .contents button")
    expect(buttons).to_have_count(12)
    buttons.nth(1).scroll_into_view_if_needed()

    _double_click(page, buttons.nth(1))

    page.wait_for_timeout(600)
    expect(buttons).to_have_count(11)
    codes = [line.work_order.code for line in _stored(data_dir).deliverables[-1].estimate_lines]
    assert codes == ["140-100", *(f"140-{number}" for number in range(102, 112))]


def test_a_click_on_remove_is_not_lost_when_the_field_being_written_has_hours_that_are_not_valid(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-42, RNF-7, ADR-0021, E2-H2.T4 AR-1: with "0.5" written in a field and not left, pressing the "Quitar" of a
    work order below removes that one: the error of the field does not move the rows before the button is released, so
    that pressing again would not remove the work order above."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    buttons = page.locator(".grid > .contents button")
    # In sight before writing, so that the mouse is over it and the field stays where it is.
    buttons.nth(4).scroll_into_view_if_needed()
    page.get_by_label("Horas").nth(1).fill("0.5")
    box = buttons.nth(4).bounding_box()
    assert box is not None

    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    # As long as a hand holds the button: the server has time to answer to the leaving of the field.
    page.wait_for_timeout(120)
    page.mouse.up()

    expect(buttons).to_have_count(11)
    page.wait_for_timeout(500)
    codes = [line.work_order.code for line in _stored(data_dir).deliverables[-1].estimate_lines]
    assert codes == [f"140-{number}" for number in range(100, 112) if number != 104]


def test_the_pages_have_no_horizontal_scroll_at_1366_by_768(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RNF-9, C-UI-3: the list and the longest page of a job, with six notes, the six descriptions, a deliverable with
    its 12 work orders, each with its "Quitar" inside the window, and the amounts and deadlines of the job."""
    page = new_page()
    base = start_app(_longest_job())
    for path in ("/", "/encargo/20260031"):
        page.goto(base + path)
        page.wait_for_load_state("networkidle")
        widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        assert widths[0] <= widths[1], f"{path}: scrollWidth {widths[0]} > clientWidth {widths[1]}"

    expect(page.get_by_text("Importes del encargo")).to_be_visible()
    expect(page.get_by_text("Plazos del encargo")).to_be_visible()
    # 3 work orders with 1.234,5 h each: the longest values the block gets in this page.
    expect(page.get_by_text("3703,5 horas", exact=True)).to_be_visible()
    expect(page.get_by_text("926 días laborables", exact=True)).to_be_visible()
    buttons = page.locator(".grid > .contents button")
    expect(buttons).to_have_count(12)
    for button in buttons.all():
        box = button.bounding_box()
        assert box is not None
        assert box["x"] + box["width"] <= widths[1], f"a Quitar goes out of the window: {box}"


def test_the_amount_of_a_deliverable_is_under_the_column_of_the_amounts_of_its_work_orders(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-21, RNF-10, E2-H1 AR-3: the total of a deliverable and the amounts of its 12 work orders end at the same
    place, which a test with the User fixture cannot see."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")

    edges = page.evaluate(
        """() => {
            // The last grid with rows of work orders: the amounts of the job have a grid too.
            const grid = [...document.querySelectorAll(".grid")].filter((each) => each.querySelector(".contents")).at(-1);
            const right = (element) => Math.round(element.getBoundingClientRect().right);
            return {
                amounts: [...grid.querySelectorAll(":scope > .contents")].map((row) => right(row.children[4])),
                // The amount of the deliverable is before the picker of work orders, which is last.
                total: right(grid.lastElementChild.previousElementSibling),
            };
        }"""
    )

    assert len(edges["amounts"]) == 12
    assert set(edges["amounts"]) == {edges["total"]}


def test_a_field_of_hours_with_its_error_does_not_make_the_page_scroll_sideways(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-14, RNF-9, RNF-10, C-UI-3: with an error below its field, in the longest page, there is still no horizontal
    scroll at 1366 x 768, and the error is in sight."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    fields = page.get_by_label("Horas")
    expect(fields).to_have_count(12)

    fields.nth(0).fill("0.5")
    fields.nth(0).press("Tab")

    error = page.get_by_text("Escribe las horas con coma y como mucho 2 decimales, por ejemplo 0,5")
    expect(error).to_be_visible()
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"


def test_a_field_of_rate_with_its_error_does_not_make_the_page_scroll_sideways(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-16, RNF-9, RNF-10, C-UI-3: with an error below the field of a rate, in the longest page, there is still no
    horizontal scroll at 1366 x 768, and the error is in sight."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    fields = page.get_by_label("Tarifa")
    expect(fields).to_have_count(12)

    fields.nth(0).fill("22.5")
    fields.nth(0).press("Tab")

    expect(page.get_by_text("Escribe la tarifa con coma y como mucho 2 decimales, por ejemplo 22,50")).to_be_visible()
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"


def test_the_hours_are_written_with_the_keyboard_passing_from_one_work_order_to_the_next_with_tab(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-14, RNF-5, RNF-7, C-UI-6, E2-H1 AR-1: writing 8 hours and pressing Tab saves them and shows the amounts, and
    two more, after the rate and the "Quitar" of the row, leave the focus in the field of the next work order, where what is
    written at once is kept: nothing is drawn again under the keyboard."""
    job = Job(JOB_NUMBER)
    job.add_deliverable(
        next(
            each
            for each in load_configuration(None, SAMPLE_DIR).catalog.deliverable_types
            if each.short_name == INTERIOR
        )
    )
    page = new_page()
    page.goto(start_app(job) + "/encargo/20260031")
    fields = page.get_by_label("Horas")

    fields.nth(10).fill("8")
    fields.nth(10).press("Tab")
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    # At once, without waiting for the server: if the amounts drew the rows again, this field would be drawn again
    # and would lose the focus and the text when the answer arrives.
    page.keyboard.type("2")

    # The amount of the work order, that of the deliverable and the subtotal of the job.
    expect(page.get_by_text("56,00 €")).to_have_count(3)
    expect(fields.nth(11)).to_be_focused()
    expect(fields.nth(11)).to_have_value("2")
    page.keyboard.press("Tab")
    page.wait_for_timeout(500)
    hours = {line.work_order.code: line.hours for line in _stored(data_dir).deliverables[0].estimate_lines}
    assert (hours["140-110"], hours["140-111"]) == (Decimal(8), Decimal(2))


def test_the_amount_of_a_work_order_is_on_the_line_of_its_field_of_hours(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RNF-10, E2-H1 T4: the cells of a row are on the baseline of the text of the field, which is taller than they are:
    the amount is not left on top of the row, above the code and the description."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")

    gaps = page.evaluate(
        """() => {
            // The last grid with rows of work orders: the amounts of the job have a grid too.
            const grid = [...document.querySelectorAll(".grid")].filter((each) => each.querySelector(".contents")).at(-1);
            const middle = (element) => {
                const box = element.getBoundingClientRect();
                return box.top + box.height / 2;
            };
            return [...grid.querySelectorAll(":scope > .contents")].map((row) =>
                Math.abs(middle(row.children[4]) - middle(row.firstElementChild)));
        }"""
    )

    assert len(gaps) == 12
    assert max(gaps) < 4, f"the amounts are {max(gaps)} px away from the code of their row"


def test_a_date_written_as_dd_mm_aaaa_is_taken_in_a_browser_in_english(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RNF-10, ADR-0010 (H-8): with navigator.language en-US, 05/02/2027 is the 5th of February, not the 2nd of May."""
    page = new_page(locale="en-US")
    assert page.evaluate("navigator.language") == "en-US"
    assert page.evaluate("[innerWidth, innerHeight]") == [1366, 768]
    page.goto(start_app())

    page.get_by_label("Cliente").fill("Interiorismos García")
    page.get_by_label("Fecha de comienzo").fill("05/02/2027")
    page.get_by_role("button", name="Crear encargo").click()

    expect(page).to_have_url(re.compile(r"/encargo/\d{8}$"))
    # The application numbers the job with the year of its clock, which is not always the one of the tests.
    created = re.search(r"/encargo/(\d{4})(\d{4})$", page.url)
    assert created is not None
    assert _stored(data_dir, ContractNumber(int(created[1]), int(created[2]))).start_date == date(2027, 2, 5)


def test_the_calendar_is_in_spanish_from_monday_and_shows_no_month_before_the_day(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RNF-10: the calendar is in Spanish and its week starts on Monday, whatever the browser's language. The header of
    Quasar's calendar says "Vie, Dic 25" whatever the language, so it has none."""
    page = new_page(locale="en-US")
    job = Job(JOB_NUMBER, "Interiorismos García", "", start_date=date(2026, 12, 25))
    page.goto(start_app(job) + "/encargo/20260031")

    page.locator("i.q-icon", has_text="event").click()

    calendar = page.locator(".q-date")
    expect(calendar.get_by_role("button", name="Diciembre", exact=True)).to_be_visible()
    expect(calendar.locator(".q-date__calendar-weekdays > div")).to_have_text(
        ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    )
    expect(calendar).not_to_contain_text("Dic 25")
    expect(page.get_by_label("Fecha de comienzo")).to_have_value("25/12/2026")


def test_a_documentation_checkbox_is_toggled_with_the_keyboard_and_keeps_the_focus(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-12, C-UI-6: Space checks and unchecks the first box and the focus stays on it."""
    page = new_page()
    page.goto(start_app(Job(JOB_NUMBER)) + "/encargo/20260031")
    box = page.get_by_role("checkbox").first
    box.focus()

    page.keyboard.press("Space")
    expect(box).to_be_checked()
    assert page.evaluate("document.activeElement.getAttribute('role')") == "checkbox"
    assert len(_stored(data_dir).required_documents) == 1

    page.keyboard.press("Space")
    expect(box).not_to_be_checked()
    assert page.evaluate("document.activeElement.getAttribute('role')") == "checkbox"
    assert len(_stored(data_dir).required_documents) == 0


def test_removing_a_deliverable_just_after_writing_its_hours_asks_first(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-11, RNF-7, E2-H1.T5 AR-1: the hours are written and "Quitar" is pressed without leaving the field: the browser
    sends the click before the leaving, so the hours are not yet in the job when the click arrives. The question is
    asked all the same, and cancelling keeps the deliverable with its hours."""
    job = Job(JOB_NUMBER)
    job.add_deliverable(
        next(
            each
            for each in load_configuration(None, SAMPLE_DIR).catalog.deliverable_types
            if each.short_name == INTERIOR
        )
    )
    page = new_page()
    page.goto(start_app(job) + "/encargo/20260031")
    page.get_by_label("Horas").nth(10).fill("8")

    page.get_by_role("button", name="Quitar").first.click()

    question = page.get_by_text(f"¿Quitar «{INTERIOR}» y sus horas? Se pierde su estimación.")
    expect(question).to_be_visible()
    page.get_by_role("button", name="Cancelar").click()
    expect(question).to_have_count(0)
    expect(page.get_by_label("Horas").nth(10)).to_have_value("8")
    page.wait_for_timeout(500)
    stored = _stored(data_dir)
    assert len(stored.deliverables) == 1
    assert {line.work_order.code: line.hours for line in stored.deliverables[0].estimate_lines}["140-110"] == Decimal(8)


def test_a_category_and_a_work_order_already_there_cannot_be_chosen(
    start_server: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-14, ADR-0021: CA-5 and CA-6 of E2-H2, in the state "sin elegir" of WorkOrderPicker, which has the 140-100 and
    the 140-103 already: pressing a category or one of those chooses nothing, and pressing another work order does."""
    page = new_page()
    page.goto(start_server("dev.component_catalog") + "/workorderpicker/sin-elegir")
    field = page.get_by_role("combobox", name="Orden de trabajo")
    button = page.get_by_role("button", name="Añadir orden")
    field.click()

    for name in ("140 · Imagen estática, render", "140-100 · Render - Dirección creativa · 22,00 €/h"):
        option = page.get_by_role("option", name=name)
        expect(option).to_have_attribute("aria-disabled", "true")
        # Forced: Playwright would wait for the option to be enabled, and what is tried is pressing it.
        option.click(force=True)
        page.wait_for_timeout(300)
        expect(option).to_be_visible()
        expect(button).to_be_disabled()

    page.get_by_role("option", name="140-110 · Render – Renderizado · 7,00 €/h").click()
    expect(button).to_be_enabled()


def test_the_open_list_of_work_orders_does_not_make_the_page_scroll_sideways(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-14, RNF-9, C-UI-3: with the 29 work orders and their 7 categories open over the last picker of the longest
    page, there is no horizontal scroll at 1366 x 768 and the list is inside the window."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")

    page.get_by_role("combobox", name="Orden de trabajo").last.click()

    menu = page.locator(".q-menu")
    expect(menu).to_be_visible()
    expect(page.get_by_role("option", name="100 · Misc", exact=True)).to_be_visible()
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"
    box = menu.bounding_box()
    assert box is not None
    assert box["x"] >= 0, f"the list goes out of the window: {box}"
    assert box["x"] + box["width"] <= widths[1], f"the list goes out of the window: {box}"


def test_work_orders_are_added_with_the_keyboard_one_after_another(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-14, RNF-5, C-UI-6: after adding, the focus is back in the list of work orders of the same deliverable, though
    the button is disabled again, so that the next one is chosen without going through the page."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    field = page.get_by_role("combobox", name="Orden de trabajo").first
    button = page.get_by_role("button", name="Añadir orden").first
    field.focus()

    for added in (1, 2):
        page.keyboard.press("ArrowDown")
        expect(page.get_by_role("option", name="100 · Misc", exact=True)).to_be_visible()
        page.keyboard.press("ArrowDown")
        expect(page.locator(".q-menu .q-manual-focusable--focused")).to_have_count(1)
        page.keyboard.press("Enter")
        expect(button).to_be_enabled()
        page.keyboard.press("Tab")
        expect(button).to_be_focused()
        page.keyboard.press("Enter")
        expect(field).to_be_focused()
        expect(button).to_be_disabled()
        page.wait_for_timeout(500)
        assert len(_stored(data_dir).deliverables[0].estimate_lines) == added


def test_the_amounts_of_the_job_are_beside_their_labels_and_below_the_documentation(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-17, RF-21, E2-H3.T2 AR-2: each amount is on the line of its label and to its right, and the block comes after
    the required documentation, which a test with the User fixture cannot see."""
    page = new_page()
    page.goto(start_app(_longest_job()) + "/encargo/20260031")
    title = page.get_by_text("Importes del encargo")
    label = page.get_by_text("Total", exact=True)
    # The only bold amount of the block is the total.
    amount = title.locator("xpath=..").locator(".font-bold")
    expect(amount).to_be_visible()

    boxes = [each.bounding_box() for each in (label, amount, title, page.get_by_role("checkbox").last)]
    label_box, amount_box, title_box, last_document = [box for box in boxes if box is not None]

    assert abs(label_box["y"] - amount_box["y"]) < 4, "the total is not on the line of its label"
    assert amount_box["x"] > label_box["x"] + label_box["width"], "the total is not to the right of its label"
    assert title_box["y"] > last_document["y"] + last_document["height"], "the amounts are not below the documentation"


def _job_ready_to_generate() -> Job:
    """The reference job, with a start date that the clock of the application has not passed."""
    job = reference_job()
    job.set_start_date(date.today() + timedelta(days=30))
    return job


@pytest.mark.parametrize("pressed_with", ["mouse", "keyboard"])
def test_hours_written_just_before_generating_come_in_the_contract(
    start_app: Callable[..., str],
    new_page: Callable[..., Page],
    data_dir: Path,
    output_dir: Path,
    pressed_with: str,
) -> None:
    """RF-22, RNF-7, ADR-0021: with 9 written in a field of hours, "Generar contrato" is pressed: with the mouse, without
    leaving the field, so that the browser sends the click before the leaving; with the keyboard, going to the button
    with Tab. The job is generated with the 9 hours."""
    page = new_page()
    page.goto(start_app(_job_ready_to_generate()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    button = page.get_by_role("button", name="Generar contrato")
    # In sight before writing, so that nothing moves under the pointer.
    button.scroll_into_view_if_needed()
    field = page.get_by_label("Horas").last
    field.fill("9")

    if pressed_with == "mouse":
        button.click()
    else:
        for _ in range(40):
            page.keyboard.press("Tab")
            if button.evaluate("(element) => element === document.activeElement"):
                break
        expect(button).to_be_focused()
        page.keyboard.press("Enter")

    expect(page.get_by_text("PDF generado: 20260031 - Interiorismos García.pdf")).to_be_visible()
    expect(button).to_have_count(0)
    stored = _stored(data_dir)
    assert stored.status is JobStatus.PDF_GENERATED
    assert stored.deliverables[-1].estimate_lines[-1].hours == Decimal(9)
    assert [each.name for each in output_dir.iterdir()] == ["20260031 - Interiorismos García.pdf"]


def test_a_click_on_generate_is_not_lost_when_the_datum_being_written_takes_the_notice_off(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-22, RNF-9, ADR-0021: in a tall window, where the page does not fill it, the notice going would move the button
    up before it is released. With the project written and not left, one click generates the contract."""
    job = Job(JOB_NUMBER, "Interiorismos García", "", start_date=date.today() + timedelta(days=30))
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    interior = next(each for each in catalog.deliverable_types if each.short_name == INTERIOR)
    job.set_hours(job.add_deliverable(interior), "140-110", Decimal(8))
    job.add_required_document(catalog.required_document_types[0])
    page = new_page()
    page.set_viewport_size({"width": 3840, "height": 2160})
    page.goto(start_app(job) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    button = page.get_by_role("button", name="Generar contrato")
    button.click()
    expect(page.get_by_text("Falta el proyecto.")).to_be_visible()
    page.get_by_label("Proyecto").fill("Reforma para baño estrecho")
    box = button.bounding_box()
    assert box is not None
    # All of the page in sight: otherwise the browser would scroll, and the button would not move.
    assert page.evaluate("document.documentElement.scrollHeight <= window.innerHeight")

    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    # As long as a hand holds the button: the server has time to answer to the leaving of the field.
    page.wait_for_timeout(120)
    page.mouse.up()

    expect(page.get_by_text("PDF generado: 20260031 - Interiorismos García.pdf")).to_be_visible()
    assert _stored(data_dir).status is JobStatus.PDF_GENERATED


def test_a_double_click_on_generate_does_not_generate_the_page_drawn_again(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path, output_dir: Path
) -> None:
    """RF-22, ADR-0021: with an earlier notice over the button, the page left behind is drawn again with another one of
    the same height, so the button comes under the pointer; the second click must not generate the contract."""
    url = start_app(_job_ready_to_generate()) + "/encargo/20260031"
    first, second = new_page(), new_page()
    for page in (first, second):
        page.goto(url)
        page.wait_for_load_state("networkidle")
    button = second.get_by_role("button", name="Generar contrato")
    output_dir.rmdir()
    button.click()
    expect(second.get_by_text("no se ha podido guardar el PDF")).to_be_visible()
    output_dir.mkdir()
    client = first.get_by_label("Cliente")
    client.fill("Otro cliente")
    client.press("Tab")
    first.wait_for_timeout(600)

    button.scroll_into_view_if_needed()
    _double_click(second, button)

    expect(second.get_by_text("ha cambiado en otra ventana")).to_be_visible()
    second.wait_for_timeout(1500)
    assert _stored(data_dir).status is JobStatus.DRAFT
    assert list(output_dir.iterdir()) == []


def test_a_long_word_in_a_notice_does_not_make_the_page_scroll_sideways(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-22, RNF-9, C-UI-3: the notice of the hours that are missing names the note of the deliverable, which may be
    a single long word."""
    note = "M" * 140
    job = _job_ready_to_generate()
    catalog = load_configuration(None, SAMPLE_DIR).catalog
    interior = next(each for each in catalog.deliverable_types if each.short_name == INTERIOR)
    job.set_deliverable_note(job.add_deliverable(interior), note)
    page = new_page()
    page.goto(start_app(job) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")

    page.get_by_role("button", name="Generar contrato").click()

    expect(page.get_by_text("Faltan las horas del entregable")).to_contain_text(note)
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"


def test_the_notice_of_a_contract_that_cannot_be_saved_does_not_make_the_page_scroll_sideways(
    start_app: Callable[..., str], new_page: Callable[..., Page], output_dir: Path
) -> None:
    """RF-23, RNF-9, C-UI-3: with the long notice over the button, there is no horizontal scroll at 1366 x 768."""
    page = new_page()
    page.goto(start_app(_job_ready_to_generate()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    output_dir.rmdir()

    page.get_by_role("button", name="Generar contrato").click()

    expect(page.get_by_text("no se ha podido guardar el PDF")).to_be_visible()
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"


def _locked_job_with_long_texts() -> Job:
    """The longest job, rush, with a client, a project and a note as long as they can get, and its PDF generated."""
    job = _longest_job()
    job.set_client_name("Estudio de Arquitectura e Interiorismos García, Martínez y Asociados " * 2)
    job.set_project_name("Rehabilitación" * 8)
    job.set_start_date(date(2027, 2, 5))
    job.set_deliverable_note(job.deliverables[0], "x" * 140)
    job.set_rush(True)
    job.mark_pdf_generated(GeneratedPdf(date(2027, 2, 1), "20260031 - García.pdf"))
    return job


def _values_of(page: Page) -> tuple[list[str], list[str | None]]:
    """What the fields and the checkboxes of the page show."""
    fields = [field.input_value() for field in page.locator("input:not([type=checkbox])").all()]
    boxes = [box.get_attribute("aria-checked") for box in page.get_by_role("checkbox").all()]
    return fields, boxes


def _as_stored(data_dir: Path) -> tuple[object, ...]:
    job = _stored(data_dir)
    return (
        job.client_name,
        job.project_name,
        job.start_date,
        job.is_rush,
        [(each.note, [line.hours for line in each.estimate_lines]) for each in job.deliverables],
        [each.description for each in job.required_documents],
    )


def test_neither_the_mouse_nor_the_keyboard_changes_a_job_with_a_pdf(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-40, RF-13, RNF-9, ADR-0021: typing in its fields, clicking its checkboxes and pressing the space bar wherever
    Tab takes the focus change neither what the page shows nor the job, and the page does not scroll sideways. Its only
    button, the one that puts it back "en preparación", is not pressed."""
    page = new_page()
    page.goto(start_app(_locked_job_with_long_texts()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    expect(page.get_by_text("PDF generado el 01/02/2027.")).to_be_visible()
    expect(page.get_by_role("button")).to_have_count(1)
    expect(page.get_by_role("button", name="Poner en preparación")).to_be_visible()
    boxes = page.get_by_role("checkbox")
    expect(boxes.first).to_be_visible()
    before, stored = _values_of(page), _as_stored(data_dir)

    # Only those in sight: that of the revision days is hidden in a rush job.
    for field in page.locator("input:not([type=checkbox]):visible").all():
        field.click()
        page.keyboard.type("9")
        page.keyboard.press("Delete")
        page.keyboard.press("Backspace")
    for box in boxes.all():
        box.scroll_into_view_if_needed()
        place = box.bounding_box()
        assert place is not None
        page.mouse.click(place["x"] + 10, place["y"] + place["height"] / 2)
    page.locator("body").click(position={"x": 2, "y": 2})
    for _ in range(len(before[0]) + len(before[1]) + 10):
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.getAttribute('role')") != "checkbox"
        # Pressing it is what puts the job back.
        if page.evaluate("document.activeElement.textContent.trim()") != "Poner en preparación":
            page.keyboard.press("Space")

    page.wait_for_timeout(600)
    assert _values_of(page) == before
    assert _as_stored(data_dir) == stored
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_a_job_put_back_in_draft_takes_what_is_typed_in_it(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-40, ADR-0021: the button is reached after scrolling down, and then a field can be written, without loading the
    page again."""
    page = new_page()
    page.goto(start_app(_locked_job_with_long_texts()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    page.mouse.wheel(0, 2000)
    button = page.get_by_role("button", name="Poner en preparación")
    expect(button).to_be_in_viewport()

    button.click()

    expect(button).to_have_count(0)
    client = page.get_by_label("Cliente", exact=True)
    client.fill("Otro cliente")
    client.press("Tab")
    expect(client).to_have_value("Otro cliente")
    page.wait_for_timeout(600)
    stored = _stored(data_dir)
    assert (stored.client_name, stored.status) == ("Otro cliente", JobStatus.DRAFT)


def test_nothing_covers_the_button_of_a_job_with_a_pdf_when_the_page_scrolls(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RF-40, RNF-9, ADR-0021: the notice stays on top of the fields that scroll under it, so a click on its button
    reaches it at any height."""
    page = new_page()
    page.goto(start_app(_locked_job_with_long_texts()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    button = page.get_by_role("button", name="Poner en preparación")
    expect(button).to_be_visible()

    height = page.evaluate("document.documentElement.scrollHeight - window.innerHeight")
    assert height > 0
    for offset in range(0, height + 1, 25):
        page.evaluate(f"window.scrollTo(0, {offset})")
        assert button.evaluate(
            """(element) => {
                const place = element.getBoundingClientRect();
                const top = document.elementFromPoint(place.x + place.width / 2, place.y + place.height / 2);
                return element.contains(top);
            }"""
        ), f"covered after scrolling {offset} px"


def test_the_rush_mark_is_pressed_with_the_keyboard_and_keeps_the_focus(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-13, C-UI-6, ADR-0021: Space marks and unmarks "Urgente", the line of the surcharge comes and goes, and the
    focus stays on the box."""
    page = new_page()
    page.goto(start_app(reference_job()) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")
    box = page.get_by_role("checkbox", name="Urgente")
    surcharge = page.get_by_text("Recargo por urgencia (50 %)")
    box.focus()

    for checked in (True, False):
        page.keyboard.press("Space")
        expect(box).to_be_checked(checked=checked)
        expect(surcharge).to_be_visible(visible=checked)
        expect(box).to_be_focused()
        page.wait_for_timeout(500)
        assert _stored(data_dir).is_rush is checked


def test_the_page_of_a_rush_job_has_no_horizontal_scroll_at_1366_by_768(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RNF-9, C-UI-3, ADR-0021: the longest page of a job, with its mark and the line of the surcharge."""
    job = _longest_job()
    job.set_rush(True)
    page = new_page()
    page.goto(start_app(job) + "/encargo/20260031")
    page.wait_for_load_state("networkidle")

    expect(page.get_by_text("Recargo por urgencia (50 %)")).to_be_visible()
    widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert widths[0] <= widths[1], f"scrollWidth {widths[0]} > clientWidth {widths[1]}"
