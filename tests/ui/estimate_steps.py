"""The steps of the designer that estimate a job, shared by the tests of the journeys of the epics."""

from decimal import Decimal

from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.ui.base import HoursField, RateField
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.estimate import DeliverableEstimate, EstimateLineRow, WorkOrderPicker
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.rush_mark import RushMark


def texts(element: ui.element) -> list[str]:
    """The texts of the labels in sight inside the element: not those of what is hidden, like the line of the rush
    surcharge of a job that is not rush."""
    return [
        each.text
        for each in element.descendants()
        if isinstance(each, ui.label) and all(shown.visible for shown in (each, *each.ancestors()))
    ]


def estimate(user: User, deliverable: int) -> DeliverableEstimate:
    """The breakdown of the deliverable in that position, counting from 0."""
    [shown] = user.find(DeliverableList).elements
    return [each for each in shown.descendants() if isinstance(each, DeliverableEstimate)][deliverable]


def rows(user: User, deliverable: int) -> dict[str, EstimateLineRow]:
    """The work orders of the deliverable in that position, by their code."""
    return {texts(row)[0]: row for row in estimate(user, deliverable).descendants() if isinstance(row, EstimateLineRow)}


def add_deliverable(user: User, short_name: str) -> None:
    [picker] = user.find(DeliverablePicker).elements
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    select.value = short_name
    user.find(kind=ui.button, content="Añadir entregable").click()


def add_work_order(user: User, deliverable: int, code: str) -> None:
    [shown] = user.find(DeliverableList).elements
    picker = [each for each in shown.descendants() if isinstance(each, WorkOrderPicker)][deliverable]
    picker.choose(code)
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()


def field_of(row: EstimateLineRow, kind: type[HoursField] | type[RateField]) -> ui.input:
    """The input of the field of that kind in the row."""
    [field] = [each for each in row.descendants() if isinstance(each, kind)]
    [text] = [each for each in field.descendants() if isinstance(each, ui.input)]
    return text


def write_rate(user: User, deliverable: int, code: str, text: str) -> None:
    """Write the text in the field of the rate and leave it."""
    field = field_of(rows(user, deliverable)[code], RateField)
    field.value = text
    UserInteraction(user, {field}, None).trigger("blur")


def write_hours(user: User, deliverable: int, code: str, hours: Decimal) -> None:
    """Write the hours with their decimal comma and leave the field."""
    field = field_of(rows(user, deliverable)[code], HoursField)
    field.value = str(hours).replace(".", ",")
    UserInteraction(user, {field}, None).trigger("blur")


def hours_of(user: User, code: str) -> list[ui.input]:
    """The fields of hours of that work order, one per deliverable that has it, from top to bottom."""
    lines = sorted(user.find(EstimateLineRow).elements, key=lambda each: each.id)
    return [field_of(line, HoursField) for line in lines if texts(line)[0] == code]


def rates_of(user: User, code: str) -> list[str]:
    """The rate shown for that work order with its unit, one per deliverable that has it, from top to bottom."""
    lines = sorted(user.find(EstimateLineRow).elements, key=lambda each: each.id)
    return [f"{field_of(line, RateField).value} €/h" for line in lines if texts(line)[0] == code]


def total(user: User) -> str:
    """The total of the job, as its page shows it."""
    [block] = user.find(JobAmounts).elements
    shown = texts(block)
    return shown[shown.index("Total") + 1]


def press_rush_mark(user: User) -> None:
    """Press the checkbox "Urgente" of the page of the job."""
    [mark] = user.find(RushMark).elements
    [box] = [each for each in mark.descendants() if isinstance(each, ui.checkbox)]
    UserInteraction(user, {box}, None).click()
