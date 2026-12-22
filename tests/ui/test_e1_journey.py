"""The journey that ends epic E1, from the first click to the data on disk."""

from datetime import date
from pathlib import Path

from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.domain.job import JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.deliverable_list import DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.job_list import JobList
from contractmaker.ui.required_document_list import RequiredDocumentList

INTERIOR = "Perspectiva peatonal interior"
EXTERIOR = "Perspectiva peatonal exterior"


def _rows(user: User) -> list[tuple[int, str, str]]:
    [job_list] = user.find(JobList).elements
    [table] = [element for element in job_list if isinstance(element, ui.table)]
    return [(row["contract_number"], row["client"], row["status"]) for row in table.rows]


def _add(user: User, short_name: str, note: str) -> None:
    """Choose the type, press "Añadir entregable" and write the note of the deliverable that is last in the list."""
    # Each deliverable has its own select of work orders: this is the one of the types.
    [picker] = user.find(DeliverablePicker).elements
    [select] = [each for each in picker.descendants() if isinstance(each, ui.select)]
    select.value = short_name
    user.find(kind=ui.button, content="Añadir entregable").click()
    [shown] = user.find(DeliverableList).elements
    last = [each for each in shown.descendants() if isinstance(each, ui.input) and each.props["label"] == "Nota"][-1]
    last.value = note
    UserInteraction(user, {last}, None).trigger("blur")


def _check(user: User, position: int) -> None:
    """Press the checkbox of the kind of documentation in that position, counted from 1."""
    [shown] = user.find(RequiredDocumentList).elements
    boxes = [each for each in shown.descendants() if isinstance(each, ui.checkbox)]
    UserInteraction(user, {boxes[position - 1]}, None).click()


async def test_the_designer_creates_a_job_and_chooses_what_it_includes(user: User, data_dir: Path) -> None:
    """RF-1, RF-2, RF-5, RF-7, RF-9, RF-10, RF-12, RNF-7: the end of E1, creating a job with its three data, adding two
    deliverables with a note each, choosing the documentation and finding it all in the list and on disk."""
    await user.open("/")
    for label, text in (
        ("Cliente", "Interiorismos García"),
        ("Proyecto", "Reforma para baño estrecho"),
        ("Fecha de comienzo", "05/02/2027"),
    ):
        [field] = user.find(kind=ui.input, content=label).elements
        field.value = text
    user.find("Crear encargo").click()
    await user.should_see("← Encargos")

    _add(user, INTERIOR, "Vista del pasillo")
    _add(user, EXTERIOR, "")
    _check(user, 1)
    _check(user, 3)

    user.find("← Encargos").trigger("click")
    await user.should_see("Preparación de ofertas y contratos")
    [(number, client, status)] = _rows(user)
    assert (client, status) == ("Interiorismos García", "en preparación")

    # What a tool started again would read: a new repository on the same directory.
    repository = SqliteJobRepository(data_dir)
    [stored] = repository.list_jobs()
    repository.close()
    assert int(stored.contract_number) == number
    assert (stored.client_name, stored.project_name, stored.start_date) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
    )
    assert stored.status is JobStatus.DRAFT
    assert [(each.short_name, each.note) for each in stored.deliverables] == [
        (INTERIOR, "Vista del pasillo"),
        (EXTERIOR, ""),
    ]
    assert [each.catalog_position for each in stored.required_documents] == [1, 3]
    assert not user.notify.messages
