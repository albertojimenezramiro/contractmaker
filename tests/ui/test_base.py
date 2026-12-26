"""Base pieces of the interface: Notice, DateField, HoursField, RateField, DaysField, ConfirmDialog, Amount, EmptyState,
StatusBadge and PageHeader (docs/interfaz.md, ADR-0017)."""

import asyncio
from decimal import Decimal

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.formats import InvalidRateError
from contractmaker.domain.job import JobStatus
from contractmaker.ui.base import (
    AMOUNT_CLASSES,
    STATUS_CELL,
    Amount,
    ConfirmDialog,
    DateField,
    DaysField,
    EmptyState,
    HoursField,
    Notice,
    PageHeader,
    RateField,
    StatusBadge,
)

INVALID_DATE = "La fecha no existe. Escríbela como dd/mm/aaaa"
NOT_SAVED = "No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos."


@pytest.mark.parametrize("tone", ["negative", "warning", "positive"])
async def test_a_notice_shows_its_text_with_its_tone(user: User, tone: str) -> None:
    """RNF-2: a notice is a strip with the color of its tone and always a text, so the color is never alone."""

    @ui.page("/notice-check")
    def page() -> None:
        Notice(NOT_SAVED, tone)

    await user.open("/notice-check")
    await user.should_see(NOT_SAVED)
    [notice] = user.find(Notice).elements
    assert f"bg-{tone}" in notice.classes


async def test_a_notice_can_be_hidden_and_shown_again(user: User) -> None:
    """RNF-2: a notice stays while its cause lasts, so it hides when the cause goes and shows when it comes back."""
    notices: list[Notice] = []

    @ui.page("/notice-check")
    def page() -> None:
        notices.append(Notice(NOT_SAVED, "negative"))

    await user.open("/notice-check")
    [notice] = notices
    notice.set_visibility(False)
    await user.should_not_see(NOT_SAVED)
    notice.set_visibility(True)
    await user.should_see(NOT_SAVED)


async def test_a_notice_with_a_button_shows_it_and_does_its_action(user: User) -> None:
    """RF-40: a notice can carry the button that deals with its cause."""
    pressed: list[None] = []

    @ui.page("/notice-check")
    def page() -> None:
        Notice(NOT_SAVED, "warning", button="Reintentar", on_click=lambda: pressed.append(None))

    await user.open("/notice-check")
    await user.should_see(NOT_SAVED)
    user.find("Reintentar", kind=ui.button).click()
    assert len(pressed) == 1


async def test_the_button_of_a_notice_does_not_take_the_second_click_of_a_double_click(user: User) -> None:
    """RF-40: its action may draw the page again, so the browser does not send that click: the filter is checked here."""

    @ui.page("/notice-check")
    def page() -> None:
        Notice(NOT_SAVED, "warning", button="Reintentar", on_click=lambda: None)

    await user.open("/notice-check")
    [button] = user.find("Reintentar", kind=ui.button).elements
    [click] = [each for each in button._event_listeners.values() if each.type == "click"]
    assert click.js_handler == "(e) => { if (e.detail < 2) emit(); }"


async def test_a_notice_without_a_button_offers_none(user: User) -> None:
    """RF-40: the other notices stay as they were, without any button."""

    @ui.page("/notice-check")
    def page() -> None:
        Notice(NOT_SAVED, "warning")

    await user.open("/notice-check")
    await user.should_see(NOT_SAVED)
    await user.should_not_see(kind=ui.button)


async def _open_date_field(user: User, commits: list[str] | None = None) -> DateField:
    """A DateField on its own page. With `commits`, it keeps there the text the field has each time it is committed."""
    fields: list[DateField] = []

    @ui.page("/date-field-check")
    def page() -> None:
        on_commit = None if commits is None else lambda: commits.append(fields[0].text)
        fields.append(DateField("Fecha de comienzo", on_commit=on_commit))

    await user.open("/date-field-check")
    [field] = fields
    return field


async def test_a_date_field_writes_the_day_chosen_in_the_calendar(user: User) -> None:
    """RF-43: choosing 5 February 2027 in the calendar writes "05/02/2027", day first, in the field."""
    field = await _open_date_field(user)
    [text] = user.find("Fecha de comienzo").elements
    [calendar] = user.find(ui.date).elements
    assert text.props["mask"] == "##/##/####"
    assert calendar.props["mask"] == "DD/MM/YYYY"

    # Quasar gives the chosen day in the format of the calendar mask.
    calendar.set_value("05/02/2027")
    assert field.text == "05/02/2027"


async def test_a_date_field_is_committed_on_leaving_it_and_on_choosing_a_day(user: User) -> None:
    """RF-43: what was written is committed on leaving the field and not while writing; a day chosen in the calendar,
    which does not leave the field, is committed at once, with the day already in the field."""
    commits: list[str] = []
    field = await _open_date_field(user, commits)

    # As while writing: the field and the calendar bound to it change, and nothing is committed.
    field.text = "05/02/2027"
    assert commits == []
    user.find(kind=ui.input).trigger("blur")
    assert commits == ["05/02/2027"]
    # What Quasar sends when a day is pressed.
    user.find(ui.date).trigger("update:model-value", "13/02/2027")
    assert commits == ["05/02/2027", "13/02/2027"]


async def test_a_date_field_shows_its_error_below_and_keeps_what_was_written(user: User) -> None:
    """RF-43, RNF-10: the error goes below the field, in Spanish, and the date written stays to be corrected."""
    field = await _open_date_field(user)
    user.find("Fecha de comienzo").type("31/02/2027")

    field.show_error(INVALID_DATE)
    [text] = user.find("Fecha de comienzo").elements
    assert (text.props["error"], text.props["error-message"]) == (True, INVALID_DATE)
    assert field.text == "31/02/2027"

    field.hide_error()
    assert not text.props["error"]
    assert field.text == "31/02/2027"


async def _open_hours_field(user: User, commits: list[str] | None = None) -> HoursField:
    fields: list[HoursField] = []

    @ui.page("/hours-field-check")
    def page() -> None:
        on_commit = None if commits is None else lambda: commits.append(fields[0].text)
        fields.append(HoursField(on_commit=on_commit))

    await user.open("/hours-field-check")
    [field] = fields
    return field


async def test_an_hours_field_is_aligned_to_the_right_and_asks_for_a_decimal_keyboard(user: User) -> None:
    """RF-14, RNF-10: "Horas", with the text to the right and figures of the same width like the amounts."""
    field = await _open_hours_field(user)
    [text] = user.find("Horas").elements

    assert field.text == ""
    assert text.props["inputmode"] == "decimal"
    assert {"text-right", "tabular-nums"} <= set(text.props["input-class"].split())


async def test_an_hours_field_is_committed_on_leaving_it_and_not_while_writing(user: User) -> None:
    """RF-14: what was written is taken on leaving the field, so that "0," is never taken half written."""
    commits: list[str] = []
    field = await _open_hours_field(user, commits)

    field.text = "0,7"
    assert commits == []
    user.find(kind=ui.input).trigger("blur")
    assert commits == ["0,7"]


async def test_an_hours_field_shows_its_error_below_and_keeps_what_was_written(user: User) -> None:
    """RF-14, RNF-10: the error goes below the field, in Spanish, and the text stays to be corrected."""
    message = "Escribe las horas con coma y como mucho 2 decimales, por ejemplo 0,5"
    field = await _open_hours_field(user)
    user.find("Horas").type("0.5")

    field.show_error(message)
    [text] = user.find("Horas").elements
    assert (text.props["error"], text.props["error-message"]) == (True, message)
    assert field.text == "0.5"

    field.hide_error()
    assert not text.props["error"]
    assert field.text == "0.5"


async def _open_days_field(user: User, commits: list[str] | None = None, *, read_only: bool = False) -> DaysField:
    fields: list[DaysField] = []

    @ui.page("/days-field-check")
    def page() -> None:
        on_commit = None if commits is None else lambda: commits.append(fields[0].text)
        fields.append(DaysField("Plazo", on_commit=on_commit, read_only=read_only))

    await user.open("/days-field-check")
    [field] = fields
    return field


async def test_a_days_field_is_empty_and_asks_for_a_numeric_keyboard(user: User) -> None:
    """RF-38, RNF-10."""
    field = await _open_days_field(user)
    [text] = user.find(kind=ui.input).elements

    assert (field.text, text.props["label"]) == ("", "Plazo")
    assert text.props["inputmode"] == "numeric"
    assert "readonly" not in text.props


async def test_a_days_field_is_committed_on_leaving_it_and_not_while_writing(user: User) -> None:
    """RF-38: what was written is taken on leaving the field, so that 1 is never taken for 12."""
    commits: list[str] = []
    field = await _open_days_field(user, commits)

    field.text = "12"
    assert commits == []
    user.find(kind=ui.input).trigger("blur")
    assert commits == ["12"]


async def test_a_days_field_shows_its_error_below_and_keeps_what_was_written(user: User) -> None:
    """RF-38, RNF-10."""
    message = "Escribe un número entero de días, 1 o más"
    field = await _open_days_field(user)
    field.text = "2,5"

    field.show_error(message)
    [text] = user.find(kind=ui.input).elements
    assert (text.props["error"], text.props["error-message"]) == (True, message)
    assert field.text == "2,5"

    field.hide_error()
    assert not text.props["error"]
    assert field.text == "2,5"


async def test_a_read_only_days_field_shows_its_days_and_is_never_committed(user: User) -> None:
    """RF-40."""
    commits: list[str] = []
    field = await _open_days_field(user, commits, read_only=True)
    field.text = "3"
    [text] = user.find(kind=ui.input).elements

    user.find(kind=ui.input).trigger("blur")

    assert "readonly" in text.props
    assert (field.text, commits) == ("3", [])


@pytest.mark.parametrize("bold", [False, True])
async def test_an_amount_is_shown_the_spanish_way_aligned_to_the_right(user: User, bold: bool) -> None:
    """RNF-10: "1.234,56 €", to the right and with figures of the same width; in bold only if asked."""

    @ui.page("/amount-check")
    def page() -> None:
        Amount(Decimal("1234.56"), bold=bold)

    await user.open("/amount-check")
    await user.should_see("1.234,56 €")
    [amount] = user.find(Amount).elements
    assert {"text-right", "tabular-nums", "whitespace-nowrap"} <= set(AMOUNT_CLASSES.split()) <= set(amount.classes)
    assert ("font-bold" in amount.classes) is bold


async def test_an_amount_can_show_another_one_without_being_drawn_again(user: User) -> None:
    """RF-17, RNF-10: the new amount comes with its format, in the same element, which keeps its bold."""
    amounts: list[Amount] = []

    @ui.page("/amount-check")
    def page() -> None:
        amounts.append(Amount(Decimal("56"), bold=True))

    await user.open("/amount-check")
    [amount] = amounts

    amount.set_value(Decimal("1234.5"))

    await user.should_see("1.234,50 €")
    await user.should_not_see("56,00 €")
    assert user.find(Amount).elements == {amount}
    assert "font-bold" in amount.classes


async def test_an_empty_state_says_what_is_missing_as_secondary_text(user: User) -> None:
    """RF-6: what has no content says so, in the muted color of secondary text."""
    text = "Todavía no hay encargos. Crea el primero con el formulario de arriba."

    @ui.page("/empty-state-check")
    def page() -> None:
        EmptyState(text)

    await user.open("/empty-state-check")
    await user.should_see(text)
    [empty] = user.find(EmptyState).elements
    assert "text-muted" in empty.classes


@pytest.mark.parametrize(
    ("status", "text", "color"),
    [(JobStatus.DRAFT, "en preparación", "primary"), (JobStatus.PDF_GENERATED, "PDF generado", "positive")],
)
async def test_a_status_badge_shows_the_status_in_spanish_with_its_color(
    user: User, status: JobStatus, text: str, color: str
) -> None:
    """RF-5, RNF-10: each status has its color and always its text, so the color is never alone."""

    @ui.page("/status-check")
    def page() -> None:
        StatusBadge(status)

    await user.open("/status-check")
    await user.should_see(text)
    [badge] = user.find(ui.badge).elements
    assert (badge.text, badge.props["color"]) == (text, color)


def test_the_status_cell_of_a_table_names_the_color_of_each_status() -> None:
    """RF-5: the badge inside a table has the same colors as the piece, and shows the text of the cell."""
    # The whole binding: without the leading colon, Vue would pass the expression as the name of a color.
    assert ''':color="{'en preparación': 'primary', 'PDF generado': 'positive'}[props.value]"''' in STATUS_CELL
    assert ':label="props.value"' in STATUS_CELL


async def _open_page_header(user: User, *, back: bool) -> None:
    @ui.page("/page-header-check")
    def page() -> None:
        PageHeader("Encargo 20260031", back=back)

    await user.open("/page-header-check")


async def test_a_page_header_shows_its_title(user: User) -> None:
    """RF-7, RNF-2: each page says what it is, with the size of a page title."""
    await _open_page_header(user, back=False)
    await user.should_see("Encargo 20260031")
    [title] = user.find("Encargo 20260031").elements
    assert "text-h5" in title.classes


async def test_the_way_back_of_a_page_header_is_a_link_that_navigates_from_the_server(user: User) -> None:
    """RF-7, RNF-2: "← Encargos" is a real link to the list, but a plain click is handled by the server, which goes
    there after whatever the page had already sent; with Ctrl, Shift or Command the browser acts."""
    await _open_page_header(user, back=True)
    [link] = user.find(ui.link).elements
    assert (link.text, link.props["href"]) == ("← Encargos", "/")
    # The browser part, which the simulated user does not run: only the text of the handler can be checked.
    [listener] = [each for each in link._event_listeners.values() if each.type == "click"]
    assert listener.js_handler == (
        "(e) => { if (!e.ctrlKey && !e.shiftKey && !e.metaKey) { e.preventDefault(); emit(); } }"
    )

    # trigger() and not click(): click() would also follow the href, as if the browser had done it.
    user.find("← Encargos").trigger("click")

    await user.should_see("Preparación de ofertas y contratos")


async def test_a_page_header_without_a_way_back_has_no_link(user: User) -> None:
    """RF-7: the list of jobs is the first page, with nowhere to go back to."""
    await _open_page_header(user, back=False)
    await user.should_not_see(kind=ui.link)


QUESTION = "¿Quitar «Perspectiva peatonal interior» y sus horas? Se pierde su estimación."


async def _ask(user: User) -> tuple[ConfirmDialog, asyncio.Task[bool]]:
    """Open a page, ask its question and leave the dialog open and unanswered."""
    dialogs: list[ConfirmDialog] = []

    @ui.page("/confirm-dialog-check")
    def page() -> None:
        dialogs.append(ConfirmDialog(QUESTION, "Quitar"))

    await user.open("/confirm-dialog-check")
    [dialog] = dialogs
    answer = asyncio.create_task(dialog.ask())
    # The task opens the dialog when it runs, which is not before the test lets the loop go.
    await asyncio.sleep(0)
    assert dialog._dialog.value
    await user.should_see(QUESTION)
    return dialog, answer


async def test_a_confirm_dialog_shows_its_question_with_the_cancel_and_the_action_buttons(user: User) -> None:
    """RF-11, RNF-10: the question in Spanish and two buttons: "Cancelar", secondary, and the action, primary."""
    _, answer = await _ask(user)

    [cancel] = user.find(kind=ui.button, content="Cancelar").elements
    [action] = user.find(kind=ui.button, content="Quitar").elements
    assert "flat" in cancel.props
    assert "flat" not in action.props
    assert not answer.done()
    answer.cancel()


async def test_a_confirm_dialog_answers_yes_on_pressing_the_button_of_the_action(user: User) -> None:
    """RF-11: pressing the button of the action confirms."""
    _, answer = await _ask(user)

    user.find(kind=ui.button, content="Quitar").click()

    assert await answer is True
    await user.should_not_see(QUESTION)


async def test_a_confirm_dialog_answers_no_on_pressing_cancel(user: User) -> None:
    """RF-11: "Cancelar" does not confirm."""
    _, answer = await _ask(user)

    user.find(kind=ui.button, content="Cancelar").click()

    assert await answer is False
    await user.should_not_see(QUESTION)


async def test_a_confirm_dialog_answers_no_on_closing_it_without_answering(user: User) -> None:
    """RF-11: closing it, with Escape or with a click outside, does not confirm."""
    dialog, answer = await _ask(user)

    # What Escape or a click outside do in the browser; the test has no one to press them.
    dialog._dialog.close()

    assert await answer is False
    await user.should_not_see(QUESTION)


async def _open_rate_field(user: User, commits: list[str] | None = None, *, read_only: bool = False) -> RateField:
    fields: list[RateField] = []

    @ui.page("/rate-field-check")
    def page() -> None:
        on_commit = None if commits is None else lambda: commits.append(fields[0].text)
        fields.append(RateField(on_commit=on_commit, read_only=read_only))

    await user.open("/rate-field-check")
    [field] = fields
    return field


async def test_a_rate_field_has_its_unit_and_is_aligned_to_the_right_with_a_decimal_keyboard(user: User) -> None:
    """RF-16, RNF-10: "Tarifa" in "€/h", with the text to the right and figures of the same width like the amounts."""
    field = await _open_rate_field(user)
    [text] = user.find("Tarifa").elements

    assert field.text == ""
    assert text.props["suffix"] == "€/h"
    assert text.props["inputmode"] == "decimal"
    assert {"text-right", "tabular-nums"} <= set(text.props["input-class"].split())


async def test_a_rate_field_is_committed_on_leaving_it_and_not_while_writing(user: User) -> None:
    """RF-16: what was written is taken on leaving the field, so that "22," is never taken half written."""
    commits: list[str] = []
    field = await _open_rate_field(user, commits)

    field.text = "22,5"
    assert commits == []
    user.find(kind=ui.input).trigger("blur")
    assert commits == ["22,5"]


async def test_a_read_only_rate_field_is_never_committed(user: User) -> None:
    """RF-40: it only shows its rate, which can be read and copied."""
    commits: list[str] = []
    await _open_rate_field(user, commits, read_only=True)
    [text] = user.find("Tarifa").elements

    user.find(kind=ui.input).trigger("blur")

    assert "readonly" in text.props
    assert commits == []


async def test_a_rate_field_shows_its_error_below_and_keeps_what_was_written(user: User) -> None:
    """RF-16, RNF-10: the error goes below the field, in Spanish, and the text stays to be corrected."""
    message = str(InvalidRateError())
    field = await _open_rate_field(user)
    user.find("Tarifa").type("22.5")

    field.show_error(message)
    [text] = user.find("Tarifa").elements
    assert (text.props["error"], text.props["error-message"]) == (True, message)
    assert field.text == "22.5"
    assert field.has_error

    field.hide_error()
    assert not field.has_error
