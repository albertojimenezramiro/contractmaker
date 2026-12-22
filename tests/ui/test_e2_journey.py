"""The journey that ends epic E2, from the home page to the data on disk."""

from decimal import Decimal
from pathlib import Path

from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.estimate import DeliverableEstimate, EstimateLineRow, WorkOrderPicker
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from tests.reference_jobs import job_20240024

INTERIOR = "Perspectiva peatonal interior"
DEFAULT_CODES = [f"140-{number}" for number in range(100, 112)]


def _texts(element: ui.element) -> list[str]:
    return [each.text for each in element.descendants() if isinstance(each, ui.label)]


def _estimate(user: User, deliverable: int) -> DeliverableEstimate:
    """The breakdown of the deliverable in that position, counting from 0."""
    [shown] = user.find(DeliverableList).elements
    return [each for each in shown.descendants() if isinstance(each, DeliverableEstimate)][deliverable]


def _rows(user: User, deliverable: int) -> dict[str, EstimateLineRow]:
    """The work orders of the deliverable in that position, by their code."""
    return {
        _texts(row)[0]: row for row in _estimate(user, deliverable).descendants() if isinstance(row, EstimateLineRow)
    }


def _add_deliverable(user: User, short_name: str) -> None:
    [picker] = user.find(DeliverablePicker).elements
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    select.value = short_name
    user.find(kind=ui.button, content="Añadir entregable").click()


def _add_work_order(user: User, deliverable: int, code: str) -> None:
    [shown] = user.find(DeliverableList).elements
    picker = [each for each in shown.descendants() if isinstance(each, WorkOrderPicker)][deliverable]
    picker.choose(code)
    [button] = [each for each in picker.descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()


def _remove_work_order(user: User, deliverable: int, code: str) -> None:
    [button] = [each for each in _rows(user, deliverable)[code].descendants() if isinstance(each, ui.button)]
    UserInteraction(user, {button}, None).click()


def _write_hours(user: User, deliverable: int, code: str, hours: Decimal) -> None:
    """Write the hours with their decimal comma and leave the field."""
    [field] = [each for each in _rows(user, deliverable)[code].descendants() if isinstance(each, ui.input)]
    field.value = str(hours).replace(".", ",")
    UserInteraction(user, {field}, None).trigger("blur")


def _amounts(user: User) -> list[str]:
    """Subtotal, VAT, total, deposit and final payment."""
    [block] = user.find(JobAmounts).elements
    return _texts(block)[2::2]


def _deadlines(user: User) -> list[str]:
    """Total of hours, turnaround and time for revisions."""
    [block] = user.find(JobDeadlines).elements
    return _texts(block)[2::2]


async def test_the_designer_estimates_a_job_by_work_orders(user: User, data_dir: Path) -> None:
    """RF-14, RF-15, RF-17, RF-18, RF-19, RF-21, RF-35, RF-41, RF-42, RNF-3, RNF-7: the end of E2, adding the
    deliverables of the contract 20240024 with their default work orders, writing their hours, removing a work order,
    adding others of other categories and finding the amounts and deadlines of the contract, also on disk."""
    # The hours of the contract, from the one source of the tests.
    contract = [
        {line.work_order.code: line.hours for line in each.estimate_lines} for each in job_20240024().deliverables
    ]
    await user.open("/")
    [client] = user.find(kind=ui.input, content="Cliente").elements
    client.value = "Interiorismos García"
    user.find("Crear encargo").click()
    await user.should_see("← Encargos")

    for position in range(len(contract)):
        _add_deliverable(user, INTERIOR)
        assert list(_rows(user, position)) == DEFAULT_CODES

    # A work order that the contract does not have, with hours so that removing it shows.
    _write_hours(user, 0, "140-101", Decimal(2))
    for position, hours in enumerate(contract):
        for code in hours:
            if code not in DEFAULT_CODES:
                _add_work_order(user, position, code)
            _write_hours(user, position, code, hours[code])
    assert _deadlines(user)[0] == "35,2 horas"

    _remove_work_order(user, 0, "140-101")

    assert "140-101" not in _rows(user, 0)
    assert {"130-100", "130-102", "150-102"} <= set(_rows(user, 0))
    assert _texts(_rows(user, 0)["140-110"])[-1] == "56,00 €"
    assert [_texts(_estimate(user, position))[-1] for position in range(3)] == ["159,40 €", "117,60 €", "93,40 €"]
    assert _amounts(user) == ["370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €"]
    assert _deadlines(user) == ["33,2 horas", "5 días laborables", "10 días laborables"]

    # What a tool started again would read: a new repository on the same directory.
    repository = SqliteJobRepository(data_dir)
    [stored] = repository.list_jobs()
    repository.close()
    assert [
        {line.work_order.code: line.hours for line in each.estimate_lines if line.hours} for each in stored.deliverables
    ] == contract
    assert "140-101" not in [line.work_order.code for line in stored.deliverables[0].estimate_lines]
    assert (stored.total(), stored.turnaround_days(), stored.revision_days()) == (Decimal("448.18"), 5, 10)
    assert not user.notify.messages
