"""Base pieces of the interface, reused by the components (docs/interfaz.md, §4).

They create the NiceGUI elements they need instead of inheriting from them: the theme sets the default look of each
element class when the tool starts, and a subclass defined before, when this module is imported, would keep the old one.
"""

from collections.abc import Callable
from decimal import Decimal
from typing import Literal

from nicegui import ui

from contractmaker.domain.formats import format_amount
from contractmaker.domain.job import JobStatus

NoticeTone = Literal["negative", "warning", "positive"]

_NOTICE_ICONS: dict[NoticeTone, str] = {"negative": "error", "warning": "warning", "positive": "check_circle"}
# The look of an amount, for the Amount piece and for the columns of amounts of the tables.
AMOUNT_CLASSES = "text-right tabular-nums whitespace-nowrap"
BACK_TO_JOBS = "← Encargos"
# For the click of a button that removes its row: the one below moves under the pointer, and the second click of a
# double click would remove it too. The browser counts the clicks in "detail", which is 0 with the keyboard.
NOT_THE_SECOND_CLICK = "(e) => { if (e.detail < 2) emit(); }"
# A plain click on the way back is not followed by the browser: it tells the server, which navigates. The message goes
# on the same connection as the saving of a field and after it, so the list is drawn with the change already made.
# With Ctrl, Shift or Command the browser is left to open the link its own way.
_NAVIGATE_FROM_THE_SERVER = "(e) => { if (!e.ctrlKey && !e.shiftKey && !e.metaKey) { e.preventDefault(); emit(); } }"

# The mousedown handler of a button that does not take the focus from the field being written. Leaving it shows an error
# or takes a notice off, which moves the button before it is released: the click would be lost, and in a list of rows a
# second one would act on the row above. Whatever the button does has to count what is written and not left.
KEEP_THE_FOCUS = "(e) => e.preventDefault()"

STATUS_LABELS = {JobStatus.DRAFT: "en preparación", JobStatus.PDF_GENERATED: "PDF generado"}
STATUS_COLORS = {JobStatus.DRAFT: "primary", JobStatus.PDF_GENERATED: "positive"}
_COLORS_BY_LABEL = ", ".join(f"'{STATUS_LABELS[status]}': '{color}'" for status, color in STATUS_COLORS.items())
# StatusBadge as the cell of a table, where no Python element fits: a Quasar slot whose value is the status label.
# Generated from the same colors as the piece, so that the two cannot drift apart.
STATUS_CELL = f"""
<q-td :props="props">
    <q-badge :color="{{{_COLORS_BY_LABEL}}}[props.value]" :label="props.value" />
</q-td>
"""


def job_path(number: int | str) -> str:
    """The address of the page of a job. With an empty number, what comes before the number."""
    return f"/encargo/{number}"


class Notice(ui.element):
    """A strip in the page that stays while its cause lasts, in the color of its tone and always with a text (RNF-2).

    It is hidden and shown again with set_visibility(), and its text changes with set_text() while it stays.

    With `button`, it carries a primary button of that text that calls `on_click`, once also on a double click.

    States (in the state catalog): "negative", "warning", "positive", "texto largo", "con botón".
    """

    def __init__(
        self, text: str, tone: NoticeTone, *, button: str | None = None, on_click: Callable[[], None] | None = None
    ) -> None:
        super().__init__("q-banner")
        # The tone colors of the theme are dark: "dark" makes Quasar write the text in a light color on them.
        self.props("dense rounded dark")
        self.classes(f"bg-{tone}")
        with self.add_slot("avatar"):
            ui.icon(_NOTICE_ICONS[tone])
        with self:
            # A notice may carry what the designer has written: a word that does not fit is split, and does not widen
            # the page (RNF-9).
            self._label = ui.label(text).classes("[overflow-wrap:anywhere]")
        if button is not None:
            assert on_click is not None, "a button does something"
            with self.add_slot("action"):
                # The action may draw the page again: the second click would reach a button of the new one.
                ui.button(button).on("click", lambda: on_click(), js_handler=NOT_THE_SECOND_CLICK)

    def set_text(self, text: str) -> None:
        self._label.text = text


class DateField(ui.element):
    """A date as "dd/mm/aaaa": written with a mask or chosen in a calendar, with its error below the field (RF-43).

    The mask only helps in the browser; the date is checked by parse_date in the domain.

    `on_commit` is called when what the field has is to be taken: on leaving it and on choosing a day in the calendar.
    A read only one only shows its date: it has no calendar and `on_commit` is never called (RF-40).

    States (in the state catalog): "vacía", "con fecha", "no válida", "solo lectura".
    """

    def __init__(self, label: str, on_commit: Callable[[], None] | None = None, *, read_only: bool = False) -> None:
        super().__init__()
        with self:
            self._input = ui.input(label).props('mask="##/##/####"')
            if read_only:
                self._input.props("readonly")
                return
            with self._input.add_slot("append"), ui.icon("event").classes("cursor-pointer"), ui.menu() as menu:
                # The calendar speaks the language of the tool (Spanish) and starts on Monday. It has no header
                # ("minimal"): Quasar writes there the month before the day, whatever the language (RNF-10).
                calendar = ui.date(mask="DD/MM/YYYY", on_change=menu.close).bind_value(self._input)
                calendar.props("minimal")
            if on_commit is not None:
                self._input.on("blur", on_commit)
                # Choosing a day does not leave the field. This runs after the calendar's own handler, so the field
                # already has the day. on_change would not do: it also fires while the date is being written.
                calendar.on("update:model-value", on_commit)

    @property
    def text(self) -> str:
        """What is written in the field, which may be empty or not a date."""
        # The calendar sends None when the chosen day is pressed again: the field is then empty.
        return self._input.value or ""

    @text.setter
    def text(self, text: str) -> None:
        self._input.value = text

    def show_error(self, message: str) -> None:
        """Show the message below the field, which keeps what was written so that it can be corrected."""
        self._input.error = message

    def hide_error(self) -> None:
        self._input.error = None


class _QuantityField(ui.element):
    """A quantity written with a decimal comma, with its error below the field. What HoursField and RateField share.

    The format is checked in the domain, not here. The text is aligned to the right with figures of the same width, like
    the amounts, and a phone or a tablet shows its numeric keyboard.

    `text` is what it has when it is drawn. It is given here and not set afterwards: each text set on a field already made
    is sent to the browser apart, which on loading the page could put it back over what the designer has started to write.

    `on_commit` is called when what the field has is to be taken: on leaving it. A read only one only shows its value:
    `on_commit` is never called (RF-40).
    """

    def __init__(
        self, label: str, width: str, on_commit: Callable[[], None] | None, *, text: str, read_only: bool
    ) -> None:
        super().__init__()
        with self:
            self._input = ui.input(label, value=text).props('inputmode="decimal" input-class="text-right tabular-nums"')
            # Wide enough for its error to take few lines: it goes below the field, in the width of the field.
            self._input.classes(width)
            if read_only:
                self._input.props("readonly")
            elif on_commit is not None:
                self._input.on("blur", on_commit)

    @property
    def text(self) -> str:
        """What is written in the field, which may be empty or not a quantity."""
        return self._input.value or ""

    @text.setter
    def text(self, text: str) -> None:
        self._input.value = text

    @property
    def has_error(self) -> bool:
        """Whether it shows that what was written is not valid."""
        return self._input.error is not None

    def show_error(self, message: str) -> None:
        """Show the message below the field, which keeps what was written so that it can be corrected."""
        self._input.error = message

    def hide_error(self) -> None:
        self._input.error = None


class HoursField(_QuantityField):
    """The hours of a work order (RF-14), checked by parse_hours in the domain.

    States (in the state catalog): "vacías", "con horas", "no válidas", "solo lectura".
    """

    def __init__(self, on_commit: Callable[[], None] | None = None, *, text: str = "", read_only: bool = False) -> None:
        super().__init__("Horas", "w-48", on_commit, text=text, read_only=read_only)


class RateField(_QuantityField):
    """The rate of a work order in a job, in "€/h" (RF-16), checked by parse_rate in the domain.

    States (in the state catalog): "con tarifa", "no válida", "solo lectura".
    """

    def __init__(self, on_commit: Callable[[], None] | None = None, *, text: str = "", read_only: bool = False) -> None:
        super().__init__("Tarifa", "w-40", on_commit, text=text, read_only=read_only)
        self._input.props('suffix="€/h"')


class DaysField(ui.element):
    """A number of working days, with its error below the field (RF-38).

    What is written is checked by parse_days in the domain, not here. A phone or a tablet shows its numeric keyboard.

    `on_commit` is called when what the field has is to be taken: on leaving it. A read only one only shows its days:
    `on_commit` is never called (RF-40).

    States (in the state catalog): "vacío", "con días", "no válido", "solo lectura".
    """

    def __init__(self, label: str, on_commit: Callable[[], None] | None = None, *, read_only: bool = False) -> None:
        super().__init__()
        with self:
            self._input = ui.input(label).props('inputmode="numeric"')
            # Wide enough for its label and for its error to take one line.
            self._input.classes("w-80")
            if read_only:
                self._input.props("readonly")
            elif on_commit is not None:
                self._input.on("blur", on_commit)

    @property
    def text(self) -> str:
        """What is written in the field, which may be empty or not a number of days."""
        return self._input.value or ""

    @text.setter
    def text(self, text: str) -> None:
        self._input.value = text

    def show_error(self, message: str) -> None:
        """Show the message below the field, which keeps what was written so that it can be corrected."""
        self._input.error = message

    def hide_error(self) -> None:
        self._input.error = None


class ConfirmDialog(ui.element):
    """A question with two buttons: "Cancelar", secondary, and the one of the action, primary. ask() opens it and says
    whether the action was confirmed (RF-11). Closing it without answering, with Escape or with a click outside, is
    not confirming.

    One dialog asks one question, once: it goes away with its answer.

    States (in the state catalog): "abierto".
    """

    def __init__(self, question: str, action: str) -> None:
        super().__init__()
        with self, ui.dialog() as self._dialog, ui.card():
            ui.label(question)
            with ui.row().classes("justify-end w-full"):
                ui.button("Cancelar", on_click=lambda: self._dialog.submit(False)).props("flat")
                ui.button(action, on_click=lambda: self._dialog.submit(True))

    async def ask(self) -> bool:
        """Open the dialog and wait for the answer: True if the action was confirmed, False otherwise."""
        confirmed = await self._dialog is True
        # The page may have been left, and with it the dialog.
        if not self.is_deleted:
            self.delete()
        return confirmed


class Amount(ui.element):
    """An amount as "1.234,56 €", aligned to the right and with figures of the same width. It can show another amount
    without being drawn again: see set_value().

    States (in the state catalog): "cero", "con miles", "negrita".
    """

    def __init__(self, value: Decimal, *, bold: bool = False) -> None:
        super().__init__()
        # The width of its column, so that there is room to align it to the right. Not stretched: in a grid, that would
        # also stretch it in height and put its text on top of the row, over the baseline of the other cells.
        self.classes(f"{AMOUNT_CLASSES} w-full")
        if bold:
            self.classes("font-bold")
        with self:
            self._label = ui.label(format_amount(value))

    def set_value(self, value: Decimal) -> None:
        """Show that amount instead, so that what is around it stays where it is."""
        self._label.text = format_amount(value)


class EmptyState(ui.element):
    """What is missing and where it is added, in the place of the content (docs/interfaz.md, §5).

    States (in the state catalog): "texto corto", "texto largo".
    """

    def __init__(self, text: str) -> None:
        super().__init__()
        self.classes("text-muted")
        with self:
            ui.label(text)


class StatusBadge(ui.element):
    """The status of a job in its color, always with its text. In a table, use STATUS_CELL.

    States (in the state catalog): "en preparación", "PDF generado".
    """

    def __init__(self, status: JobStatus) -> None:
        super().__init__()
        with self:
            ui.badge(STATUS_LABELS[status], color=STATUS_COLORS[status])


class PageHeader(ui.element):
    """The title of a page and, if asked, the link back to the list of jobs above it (docs/interfaz.md, §2).

    States (in the state catalog): "con enlace de vuelta", "sin enlace de vuelta".
    """

    def __init__(self, title: str, *, back: bool = False) -> None:
        super().__init__()
        with self:
            if back:
                link = ui.link(BACK_TO_JOBS, "/")
                link.on("click", lambda: ui.navigate.to("/"), js_handler=_NAVIGATE_FROM_THE_SERVER)
            ui.label(title).classes("text-h5")
