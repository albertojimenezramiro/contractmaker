"""The work orders of a deliverable and their amounts, in the page of a job (RF-21, RF-35)."""

import json
from collections.abc import Callable, Iterable
from decimal import Decimal
from functools import partial

from nicegui import ui

from contractmaker.domain.calculation import InvalidQuantityError, work_order_amount
from contractmaker.domain.catalog import Category, WorkOrder
from contractmaker.domain.contract import ContractObstacle, ObstacleReason
from contractmaker.domain.formats import (
    InvalidHoursError,
    InvalidRateError,
    format_hours,
    format_rate,
    format_rate_field,
    parse_hours,
    parse_rate,
)
from contractmaker.domain.job import (
    Deliverable,
    DuplicateWorkOrderError,
    EstimateLine,
    Job,
    UnknownDeliverableError,
    UnknownWorkOrderError,
)
from contractmaker.ui.base import (
    KEEP_THE_FOCUS,
    NOT_THE_SECOND_CLICK,
    Amount,
    EmptyState,
    HoursField,
    RateField,
)
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.page_fields import Correction

NO_WORK_ORDERS = "Este entregable no tiene órdenes de trabajo."
HOURS_TOO_BIG = "Esas horas son demasiadas: su importe no se puede calcular. Escribe menos."
RATE_TOO_BIG = "Esa tarifa es demasiado alta: los importes no se pueden calcular. Escribe una menor."
COLUMNS = ("Código", "Descripción", "Horas", "Tarifa", "Importe")
NUMERIC_COLUMNS = COLUMNS[2:]
# Six columns, the last one for "Quitar", without a header: the description takes what is left and is split in several lines, and the rest are as wide as their
# text. The rows are not boxes of their own (they have no layout), so that their cells are in the columns of the grid.
_GRID = "w-full grid grid-cols-[max-content_minmax(0,1fr)_max-content_max-content_max-content_max-content] gap-x-4 gap-y-1 items-baseline"
_ROW_IN_THE_GRID = "contents"


def deliverable_name(job: Job, deliverable: Deliverable) -> str:
    """What tells a deliverable apart in a notice: its place in the list, its short name and its note, if it has one.
    One removed in another tab, which a page left behind still shows, has no place."""
    place = f" {job.deliverables.index(deliverable) + 1}," if deliverable in job.deliverables else ""
    name = f"entregable{place} «{deliverable.short_name}»"
    return f"{name} («{deliverable.note}»)" if deliverable.note else name


class EstimateLineRow(ui.element):
    """A work order of a deliverable, with its code, description, hours, rate, amount and the button that removes it, in
    the grid of its DeliverableEstimate. Its hours and its rate are written in fields and saved on leaving them, like
    the note of a deliverable.

    `change_hours` takes the hours to the job and gives back the line with them, or None if the work order, or its
    deliverable, is no longer in the job. It raises InvalidQuantityError if the amount cannot be calculated. `on_left_unchanged` is called when the
    field is left with the hours it had, to show those the job has now.

    The rate is that of the job, not of this row (RF-16): `change_rate` takes it to the job and says whether the work
    order is still in it, raising InvalidQuantityError if the amounts cannot be calculated with it, and `on_rate_left` is
    called after taking it, or leaving it as it was, to show the job in all its deliverables. `on_remove` is what "Quitar" does: at once,
    without asking (RF-42). `hours_correction` and `rate_correction` tell what to correct while its hours, or its rate, are
    not valid.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows old hours never undoes a change made in another one (ADR-0016). Leaving it tries again a save
    that failed (RNF-7).

    A read only row has its hours and its rate in fields that cannot be written in, and no "Quitar" (RF-40).

    Its states are those of the rows of DeliverableEstimate.
    """

    def __init__(
        self,
        line: EstimateLine,
        saver: JobSaver,
        change_hours: Callable[[Decimal], EstimateLine | None],
        on_left_unchanged: Callable[[], None],
        change_rate: Callable[[Decimal], bool],
        on_rate_left: Callable[[], None],
        on_remove: Callable[[], None],
        hours_correction: Callable[[], Correction],
        rate_correction: Callable[[], Correction],
        *,
        read_only: bool = False,
    ) -> None:
        super().__init__()
        self._work_order = line.work_order
        self._saver = saver
        self._change_hours = change_hours
        self._on_left_unchanged = on_left_unchanged
        self._change_rate = change_rate
        self._on_rate_left = on_rate_left
        self.classes(_ROW_IN_THE_GRID)
        # The last text each field took from the job or gave to it, which tells whether it has been changed here. The
        # value of the job would not tell: another page may have changed it since.
        self._known_hours = format_hours(line.hours)
        self._known_rate = format_rate_field(line.work_order.rate)
        with self:
            ui.label(line.work_order.code)
            ui.label(line.work_order.description)
            # No hours is an empty field, like any empty datum (docs/interfaz.md, §5).
            self._hours = HoursField(on_commit=self._leave, text=self._known_hours, read_only=read_only)
            if not read_only:
                saver.fields.add(
                    self._hours,
                    lambda: self._hours.text != self._known_hours,
                    self._leave,
                    lambda: hours_correction() if self._hours_need_correction else None,
                )
            self._rate = RateField(on_commit=self._leave_rate, text=self._known_rate, read_only=read_only)
            if not read_only:
                saver.fields.add(
                    self._rate,
                    lambda: self._rate.text != self._known_rate,
                    self._leave_rate,
                    lambda: rate_correction() if self._rate_needs_correction else None,
                )
            self._amount = Amount(line.amount())
            if read_only:
                # The cell of the column of "Quitar" has to be there.
                ui.element()
            else:
                button = ui.button("Quitar").props("flat")
                button.on("click", lambda: on_remove(), js_handler=NOT_THE_SECOND_CLICK)
                button.on("mousedown", js_handler=KEEP_THE_FOCUS)

    def bring_up_to_date(self, line: EstimateLine) -> None:
        """Show the hours, the rate and the amount of that line, which the job may have changed. A field changed here
        that the job has not taken keeps what was written, which is not lost; the other one and the amount are shown."""
        self._work_order = line.work_order
        if self._hours.text == self._known_hours:
            self._hours.text = self._known_hours = format_hours(line.hours)
        # The rate is that of the job, which may have been agreed in another row (RF-16): what is written next is compared
        # with it even if the field keeps something written here.
        rate = format_rate_field(line.work_order.rate)
        if self._rate.text == self._known_rate:
            self._rate.text = rate
        self._known_rate = rate
        self._amount.set_value(line.amount())

    def shows(self, work_order: WorkOrder) -> bool:
        """Whether the row shows the description of that work order. Its rate is brought up to date in its field, and its
        place in the catalog does not show in the row."""
        return self._work_order.description == work_order.description

    @property
    def has_written_hours(self) -> bool:
        """Whether the field has hours other than zero, which the job may not have taken yet: they are taken on leaving
        the field, and the browser sends that after the click on another button."""
        try:
            return parse_hours(self._hours.text) > 0
        except InvalidHoursError:
            return False
        except InvalidQuantityError:
            # Too many to take, but written.
            return True

    @property
    def _hours_need_correction(self) -> bool:
        """Whether the hours written cannot be taken. The text tells it, not only the error shown, which goes as soon as
        the text changes. The error still tells what the text alone does not: that the totals of the job cannot be
        calculated with them."""
        if self._hours.has_error:
            return True
        try:
            work_order_amount(parse_hours(self._hours.text), self._work_order.rate)
        except InvalidHoursError, InvalidQuantityError:
            return True
        return False

    @property
    def _rate_needs_correction(self) -> bool:
        """Whether the rate written cannot be taken, as with the hours. The text alone tells that it is too big if not
        even one hour of it can be calculated."""
        if self._rate.has_error:
            return True
        try:
            work_order_amount(Decimal(1), parse_rate(self._rate.text))
        except InvalidRateError, InvalidQuantityError:
            return True
        return False

    def _leave(self) -> None:
        with self._saver.unless_locked():
            try:
                self._take(self._hours.text)
            except InvalidHoursError as error:
                self._hours.show_error(str(error))
                self._saver.retry()
            except InvalidQuantityError:
                # What gets here is only too big: the text has already the form of hours, without sign, and not too
                # many decimals.
                self._hours.show_error(HOURS_TOO_BIG)
                self._saver.retry()

    def _take(self, text: str) -> None:
        """Take the hours written to the job and save it, if they are not those the field had. Raises InvalidHoursError
        and InvalidQuantityError, and changes nothing, if they are not valid."""
        hours = parse_hours(text)
        # Written another way, "0,50" or "0", but the same hours: nothing changes.
        if format_hours(hours) == self._known_hours:
            self._hours.text = self._known_hours
            self._hours.hide_error()
            self._saver.retry()
            # Another tab may have written its hours while something else was written here.
            self._on_left_unchanged()
            return
        line = self._change_hours(hours)
        if line is None:
            # Removed in another tab: its row goes, and with it the field.
            return
        self._hours.hide_error()
        # The job may keep it otherwise than written, "0,50" as "0,5" or "0" as nothing.
        self._hours.text = self._known_hours = format_hours(line.hours)
        self._amount.set_value(line.amount())
        self._saver.save()

    def _leave_rate(self) -> None:
        with self._saver.unless_locked():
            try:
                self._take_rate(self._rate.text)
            except InvalidRateError as error:
                self._rate.show_error(str(error))
                self._saver.retry()
            except InvalidQuantityError:
                # What gets here is only too big, like the hours.
                self._rate.show_error(RATE_TOO_BIG)
                self._saver.retry()

    def _take_rate(self, text: str) -> None:
        """Take the rate written to the job and save it, if it is not that the field had. Raises InvalidRateError and
        InvalidQuantityError, and changes nothing, if it is not valid."""
        rate = parse_rate(text)
        # Written another way, "22" for "22,00", but the same rate: nothing changes.
        if format_rate_field(rate) == self._known_rate:
            self._rate.text = self._known_rate
            self._rate.hide_error()
            self._saver.retry()
            self._on_rate_left()
            return
        if not self._change_rate(rate):
            # Removed from the job in another tab: its row goes, and with it the field.
            return
        self._rate.hide_error()
        self._rate.text = self._known_rate = format_rate_field(rate)
        # Before saving, so that what saving shows of the job comes after what its deliverables show.
        self._on_rate_left()
        self._saver.save()


class WorkOrderPicker(ui.element):
    """The work orders of the catalog grouped in their categories, and the button that adds the chosen one (RF-14).

    Choosing adds nothing: `on_add` gets the chosen work order when the button is pressed, and then nothing stays
    chosen and the focus goes back to the list. The headers of the categories and the work orders in `taken`, those the deliverable has, cannot be chosen:
    see set_taken().

    States (in the state catalog): "sin elegir", "orden elegida".
    """

    def __init__(
        self, categories: tuple[Category, ...], on_add: Callable[[WorkOrder], None], taken: Iterable[str] = ()
    ) -> None:
        super().__init__()
        self._on_add = on_add
        self._work_orders = {order.code: order for category in categories for order in category.work_orders}
        # The headers are options too, keyed by the code of their category, which is not that of any work order.
        options: dict[str, str] = {}
        self._headers: list[str] = []
        for category in categories:
            options[category.code] = f"{category.code} · {category.name}"
            self._headers.append(category.code)
            for order in category.work_orders:
                options[order.code] = f"{order.code} · {order.description} · {format_rate(order.rate)}"
        self._codes = list(options)
        with self, ui.row().classes("items-center gap-2"):
            self._select = ui.select(options, label="Orden de trabajo", on_change=self._update_button).classes("w-128")
            self._button = ui.button("Añadir orden", on_click=self._add).props("flat")
        self.set_taken(taken)

    def choose(self, code: str) -> None:
        """Choose the work order with that code, as the designer does in the list."""
        self._select.value = code

    def set_taken(self, codes: Iterable[str]) -> None:
        """Let the work orders with those codes not be chosen, and the rest of them be. If the chosen one is among them,
        nothing stays chosen."""
        self._taken = set(codes)
        # NiceGUI sends each option as its place and its label, without more: Quasar is told the places.
        disabled = [place for place, code in enumerate(self._codes) if code in self._taken or code in self._headers]
        self._select.props[":option-disable"] = f"(opt) => opt !== null && {json.dumps(disabled)}.includes(opt.value)"
        if self._select.value in self._taken:
            self._select.value = None
        self._update_button()

    @property
    def _chosen(self) -> WorkOrder | None:
        """The chosen work order, or None if nothing is chosen or what is chosen cannot be added."""
        code = self._select.value
        return None if code in self._taken else self._work_orders.get(code)

    def _update_button(self) -> None:
        self._button.set_enabled(self._chosen is not None)

    def _add(self) -> None:
        work_order = self._chosen
        if work_order is None:
            return
        self._on_add(work_order)
        # Adding may take the whole deliverable off the page, if another tab had removed it.
        if self.is_deleted:
            return
        self._select.value = None
        # The button is disabled now and would lose the focus: it goes back to the list, to add another one.
        self._select.run_method("focus")


class DeliverableEstimate(ui.element):
    """The work orders of a deliverable in a grid, with their hours, rates and amounts and the "Quitar" of each one
    (RF-42), the amount of the deliverable and, at the end, the picker that adds another work order of the catalog. The hours and the rates are
    written in their fields; the amounts are only read (RF-35).

    When some hours or a rate change, the rows show them without being drawn again. When the
    work orders change, see refresh(), the rows that stay are not drawn again, so that what is being written in them is
    not lost.

    `on_job_changed` is called when other deliverables may have to be shown again: when a work order is added, which
    may move it in all of them (RF-41), when a rate changes, which is that of all of them (RF-16), when its hours or
    its work orders are changed or looked over, since another tab may have agreed a rate, and when another tab has
    removed this one.

    That of a locked job only shows its work orders: its rows are read only and it has no picker (RF-40).

    States (in the state catalog): "con horas", "sin horas", "sin órdenes", "solo lectura".
    """

    def __init__(
        self,
        job: Job,
        deliverable: Deliverable,
        saver: JobSaver,
        categories: tuple[Category, ...],
        on_job_changed: Callable[[], None],
    ) -> None:
        super().__init__()
        self.classes(_GRID)
        self._job = job
        self._deliverable = deliverable
        self._saver = saver
        self._on_job_changed = on_job_changed
        self._read_only = job.is_locked
        # By the code of their work order.
        self._rows: dict[str, EstimateLineRow] = {}
        with self:
            # Over their values: the numbers go to the right (docs/interfaz.md, §5).
            self._header = [
                ui.label(column).classes("text-muted text-right" if column in NUMERIC_COLUMNS else "text-muted")
                for column in COLUMNS
            ]
            # The column of "Quitar" has no header, but its cell has to be there.
            self._header.append(ui.element())
            self._empty = EmptyState(NO_WORK_ORDERS).classes("col-span-6")
            ui.label("Importe del entregable").classes("col-span-4 text-right")
            self._amount = Amount(deliverable.amount(), bold=True)
            self._picker: WorkOrderPicker | None = None
            if not self._read_only:
                self._picker = WorkOrderPicker(categories, on_add=self._add_work_order)
                self._picker.classes("col-span-6")
        self.refresh()

    @property
    def has_written_hours(self) -> bool:
        """Whether any of its fields has hours other than zero written, taken by the job or not yet."""
        return any(row.has_written_hours for row in self._rows.values())

    def refresh(self) -> None:
        """Make the rows those of the work orders of the deliverable, in their order, which changes when the job puts
        them in the place the catalog has now (RF-41). A row is deleted if its work order is gone, or has another
        description; the rest are moved, and show the hours and the rate the job has in the fields not being edited."""
        lines = {line.work_order.code: line for line in self._deliverable.estimate_lines}
        for code, row in list(self._rows.items()):
            line = lines.get(code)
            if line is None or not row.shows(line.work_order):
                self._rows.pop(code).delete()
        for place, (code, line) in enumerate(lines.items(), start=len(self._header)):
            if code not in self._rows:
                with self:
                    self._rows[code] = EstimateLineRow(
                        line,
                        self._saver,
                        change_hours=partial(self._change_hours, code),
                        on_left_unchanged=self._show_job,
                        change_rate=partial(self._change_rate, code),
                        on_rate_left=self._on_job_changed,
                        on_remove=partial(self._remove_work_order, code),
                        hours_correction=partial(
                            self._correction,
                            code,
                            "las horas",
                            0,
                            replaces=(ContractObstacle(ObstacleReason.MISSING_HOURS, self._deliverable),),
                        ),
                        rate_correction=partial(self._correction, code, "la tarifa", 1),
                        read_only=self._read_only,
                    )
            else:
                self._rows[code].bring_up_to_date(line)
            if self.default_slot.children[place] is not self._rows[code]:
                self._rows[code].move(target_index=place)
        for label in self._header:
            label.set_visibility(bool(lines))
        self._empty.set_visibility(not lines)
        self._amount.set_value(self._deliverable.amount())
        if self._picker is not None:
            self._picker.set_taken(lines)

    def _show_job(self) -> None:
        """Show the job as it is now, here and in the other deliverables: another tab may have agreed a rate, which is
        that of all of them (RF-16)."""
        self.refresh()
        self._on_job_changed()

    def _correction(
        self, code: str, datum: str, column: int, replaces: tuple[ContractObstacle, ...] = ()
    ) -> Correction:
        """What the notice says of a datum of that work order while it is not valid. `column` is that of its field in the
        row, and `replaces` what the job may seem to lack because it has not taken it."""
        deliverables = self._job.deliverables
        # Removed in another tab, the deliverable or the work order goes last.
        deliverable_place = (
            deliverables.index(self._deliverable) if self._deliverable in deliverables else len(deliverables)
        )
        codes = [line.work_order.code for line in self._deliverable.estimate_lines]
        return Correction(
            f"{datum} de la orden {code} del {deliverable_name(self._job, self._deliverable)}",
            replaces,
            (1, deliverable_place, codes.index(code) if code in codes else len(codes), column),
        )

    def _add_work_order(self, work_order: WorkOrder) -> None:
        """Add that work order to the deliverable and save it. If it cannot be saved, it is shown all the same."""
        with self._saver.unless_locked():
            try:
                self._job.add_work_order(self._deliverable, work_order)
            except UnknownDeliverableError:
                # Removed in another tab: saved all the same, in case that tab could not.
                self._on_job_changed()
                self._saver.save()
                return
            except DuplicateWorkOrderError:
                # Added in another tab: the page is brought up to date, and saved all the same, in case that tab could not.
                pass
            # It refreshes this grid and those of the other deliverables, where the work order may have moved.
            self._on_job_changed()
            self._saver.save()

    def _remove_work_order(self, code: str) -> None:
        """Remove that work order from the deliverable and save it. If it cannot be saved, it is not shown all the same."""
        with self._saver.unless_locked():
            try:
                self._job.remove_work_order(self._deliverable, code)
            except UnknownDeliverableError:
                # Removed in another tab: saved all the same, in case that tab could not.
                self._on_job_changed()
                self._saver.save()
                return
            except UnknownWorkOrderError:
                # Removed in another tab: its row goes, and it is saved all the same, in case that tab could not.
                pass
            self._show_job()
            self._saver.save()

    def _change_rate(self, code: str, rate: Decimal) -> bool:
        try:
            self._job.set_rate(code, rate)
        except UnknownWorkOrderError:
            # Removed from the job in another tab: its rows go, and it is saved all the same, in case that tab could not.
            self.refresh()
            self._on_job_changed()
            self._saver.save()
            return False
        # Its own rows, with the amount of the deliverable; the other deliverables are shown by `on_job_changed`.
        self.refresh()
        return True

    def _change_hours(self, code: str, hours: Decimal) -> EstimateLine | None:
        try:
            self._job.set_hours(self._deliverable, code, hours)
        except UnknownDeliverableError:
            # Removed in another tab: saved all the same, in case that tab could not.
            self._on_job_changed()
            self._saver.save()
            return None
        except UnknownWorkOrderError:
            # Removed in another tab: its row goes, and it is saved all the same, in case that tab could not.
            self.refresh()
            self._saver.save()
            return None
        # Other rows too: another tab may have written their hours, which the amount of the deliverable counts.
        self._show_job()
        return next(line for line in self._deliverable.estimate_lines if line.work_order.code == code)
