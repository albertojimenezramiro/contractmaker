"""The minimal job and its lock while it has a generated PDF (ADR-0016)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import pytest

from contractmaker.domain.calculation import InvalidQuantityError
from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import (
    NOTE_MAX_LENGTH,
    Deliverable,
    DuplicateRequiredDocumentError,
    EstimateLine,
    Job,
    JobLockedError,
    JobStatus,
    NoteTooLongError,
    RequiredDocument,
    UnknownDeliverableError,
    UnknownRequiredDocumentError,
    UnknownWorkOrderError,
)
from tests.reference_jobs import WORK_ORDERS, job_20230023, job_20240024

CREATIVE_DIRECTION = WorkOrder("140-100", "Render - Dirección creativa", Decimal("22.00"), 1)
INTERIOR = DeliverableType(
    "Perspectiva peatonal interior",
    "Perspectiva peatonal interior a una resolución de 2160 px de alto",
    (CREATIVE_DIRECTION,),
)
EXTERIOR = DeliverableType(
    "Perspectiva peatonal exterior",
    "Perspectiva peatonal exterior a una resolución de 2160 px de alto",
    (CREATIVE_DIRECTION,),
)
PLAN = RequiredDocumentType("Plano arquitectónico ortogonal de planta", 1)
ELEVATION = RequiredDocumentType("Plano arquitectónico ortogonal de alzado", 2)
OPENINGS = RequiredDocumentType("Esquemas acotados de puertas y ventanas", 6)


def _locked_job() -> Job:
    job = Job(
        ContractNumber(2026, 25), client_name="Interiorismos García", project_name="Baño", start_date=date(2027, 2, 5)
    )
    job.set_deliverable_note(job.add_deliverable(INTERIOR), "Vista de zona de baño")
    job.add_required_document(PLAN)
    job.mark_pdf_generated()
    return job


def test_new_job_is_a_draft() -> None:
    """RF-40: a new job is "en preparación"."""
    job = Job(ContractNumber(2026, 25))
    assert (job.contract_number, job.client_name, job.project_name) == (ContractNumber(2026, 25), "", "")
    assert job.start_date is None
    assert job.status is JobStatus.DRAFT


def test_job_is_created_with_its_start_date() -> None:
    """RF-1: the start date is one of the three data a job is created with (CA-1)."""
    job = Job(
        ContractNumber(2026, 25), "Interiorismos García", "Reforma para baño estrecho", start_date=date(2027, 2, 5)
    )
    assert job.start_date == date(2027, 2, 5)


def test_a_new_job_has_no_date_of_a_last_pdf() -> None:
    """RF-5: no PDF has been generated, so there is no date of the last one."""
    assert Job(ContractNumber(2026, 25)).last_pdf_date is None


def test_a_job_gives_the_date_of_its_last_pdf() -> None:
    """RF-5: the date of the last PDF is one of the data of a job in the list."""
    assert Job(ContractNumber(2026, 25), last_pdf_date=date(2026, 12, 16)).last_pdf_date == date(2026, 12, 16)


def test_the_date_of_the_last_pdf_cannot_be_assigned() -> None:
    """RF-5: nobody writes the date by hand: it will come from generating the PDF."""
    with pytest.raises(AttributeError):
        Job(ContractNumber(2026, 25)).last_pdf_date = date(2026, 12, 16)  # type: ignore[misc]


def test_text_made_only_of_spaces_is_empty() -> None:
    """RF-1: a client and a project made only of spaces count as empty (CA-5)."""
    job = Job(ContractNumber(2026, 25), client_name="   ", project_name=" ")
    assert (job.client_name, job.project_name) == ("", "")


def test_spaces_at_the_ends_are_removed_and_inner_ones_kept() -> None:
    """RF-1: spaces at the ends of the client and the project are removed; the inner ones stay as written."""
    job = Job(
        ContractNumber(2026, 25), client_name="  Interiorismos García ", project_name="Reforma  para baño estrecho "
    )
    assert (job.client_name, job.project_name) == ("Interiorismos García", "Reforma  para baño estrecho")


def test_setters_remove_the_spaces_at_the_ends_too() -> None:
    """RF-1: the same rule holds when the client or the project is changed later."""
    job = Job(ContractNumber(2026, 25))
    job.set_client_name("  Interiorismos García ")
    job.set_project_name("   ")
    assert (job.client_name, job.project_name) == ("Interiorismos García", "")


def test_draft_job_accepts_changes() -> None:
    """RF-40: while "en preparación", the client, the project and the start date can be changed."""
    job = Job(ContractNumber(2026, 25))
    job.set_client_name("Interiorismos García")
    job.set_project_name("Baño")
    job.set_start_date(date(2027, 2, 13))
    assert (job.client_name, job.project_name, job.start_date) == ("Interiorismos García", "Baño", date(2027, 2, 13))
    job.set_start_date(None)
    assert job.start_date is None


@pytest.mark.parametrize(
    "change",
    [
        lambda job: job.set_client_name("Otro"),
        lambda job: job.set_project_name("Otro"),
        lambda job: job.set_start_date(date(2027, 2, 13)),
        lambda job: job.add_deliverable(EXTERIOR),
        lambda job: job.remove_deliverable(job.deliverables[0]),
        lambda job: job.set_deliverable_note(job.deliverables[0], "Otra"),
        lambda job: job.set_hours(job.deliverables[0], "140-100", Decimal(8)),
        lambda job: job.add_required_document(ELEVATION),
        lambda job: job.remove_required_document(PLAN.description),
    ],
    ids=[
        "client",
        "project",
        "start_date",
        "add deliverable",
        "remove deliverable",
        "note",
        "hours",
        "add document",
        "remove document",
    ],
)
def test_job_with_generated_pdf_rejects_changes(change: Callable[[Job], None]) -> None:
    """RF-40: with "PDF generado" any change is an error and nothing changes."""
    job = _locked_job()
    deliverables, documents = job.deliverables, job.required_documents
    with pytest.raises(JobLockedError, match="20260025"):
        change(job)
    assert (job.client_name, job.project_name, job.start_date) == ("Interiorismos García", "Baño", date(2027, 2, 5))
    assert job.deliverables == deliverables
    assert job.required_documents == documents
    assert [each.note for each in deliverables] == ["Vista de zona de baño"]
    assert [line.hours for line in deliverables[0].estimate_lines] == [0]
    assert job.status is JobStatus.PDF_GENERATED


@pytest.mark.parametrize(
    "attribute",
    ["contract_number", "client_name", "project_name", "start_date", "status", "deliverables", "required_documents"],
)
def test_job_attributes_cannot_be_assigned_around_the_lock(attribute: str) -> None:
    """RF-40: the lock holds wherever the order comes from, so there is no direct assignment."""
    with pytest.raises(AttributeError):
        setattr(_locked_job(), attribute, None)


def test_reopened_job_accepts_changes_again() -> None:
    """RF-40: after going back to "en preparación", the change is accepted."""
    job = _locked_job()
    job.reopen()
    job.set_client_name("Óscar Armendía Pérez")
    job.set_start_date(date(2027, 2, 13))
    assert (job.client_name, job.start_date) == ("Óscar Armendía Pérez", date(2027, 2, 13))
    assert job.status is JobStatus.DRAFT


def test_a_new_job_has_no_deliverables() -> None:
    """RF-9: the deliverables are chosen after creating the job."""
    assert Job(ContractNumber(2026, 31)).deliverables == ()


def test_a_deliverable_takes_the_texts_of_its_type_and_has_no_note() -> None:
    """RF-9, RF-39: it copies the short name and the description the catalog has when it is added, and nothing else."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(INTERIOR)
    assert job.deliverables == (added,)
    assert (added.short_name, added.description, added.note) == (INTERIOR.short_name, INTERIOR.description, "")


@pytest.mark.parametrize("attribute", ["short_name", "description", "note"])
def test_a_deliverable_cannot_be_changed_around_its_job(attribute: str) -> None:
    """RF-40: a deliverable is changed only through its job, which checks the lock."""
    with pytest.raises(AttributeError):
        setattr(_locked_job().deliverables[0], attribute, "Otro")


def test_two_deliverables_of_the_same_type_are_different() -> None:
    """RF-9: the same type can be added several times, and each time it is another deliverable (CA-2)."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(INTERIOR), job.add_deliverable(INTERIOR)
    assert job.deliverables == (first, second)
    assert first != second


def test_deliverables_keep_the_order_in_which_they_are_added() -> None:
    """RF-9: the order is that of adding them, whatever their type (CA-8)."""
    job = Job(ContractNumber(2026, 31))
    added = tuple(job.add_deliverable(each) for each in (INTERIOR, EXTERIOR, INTERIOR))
    assert job.deliverables == added


@pytest.mark.parametrize("removed", [0, 1, 2])
def test_removing_one_of_several_equal_deliverables_removes_that_one(removed: int) -> None:
    """RF-11: with the same type and no notes, the one removed is the one asked for, and the rest keep their order
    (CA-6)."""
    job = Job(ContractNumber(2026, 31))
    added = [job.add_deliverable(INTERIOR) for _ in range(3)]
    job.remove_deliverable(added.pop(removed))
    assert job.deliverables == tuple(added)


def test_removing_a_deliverable_that_is_not_in_the_job_is_an_error() -> None:
    """RF-11, ADR-0016: another tab may have removed it already; the one that is left, equal to it, is not touched."""
    job = Job(ContractNumber(2026, 31))
    removed, left = job.add_deliverable(INTERIOR), job.add_deliverable(INTERIOR)
    job.remove_deliverable(removed)
    with pytest.raises(UnknownDeliverableError):
        job.remove_deliverable(removed)
    assert job.deliverables == (left,)


def test_each_deliverable_keeps_its_own_note() -> None:
    """RF-10: two deliverables of the same type can have different notes (CA-3)."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(INTERIOR), job.add_deliverable(INTERIOR)
    job.set_deliverable_note(second, "Vista de zona privada")
    job.set_deliverable_note(first, "Vista de zona de baño")
    assert [each.note for each in job.deliverables] == ["Vista de zona de baño", "Vista de zona privada"]


@pytest.mark.parametrize(
    ("written", "kept"),
    [("  Vista  de zona de baño ", "Vista  de zona de baño"), ("   ", ""), ("", "")],
    ids=["spaces at the ends", "only spaces", "empty"],
)
def test_the_spaces_at_the_ends_of_a_note_are_removed(written: str, kept: str) -> None:
    """RF-10: as in the other data of a job, a note made only of spaces is no note (CA-4)."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(INTERIOR)
    job.set_deliverable_note(deliverable, "Vista de zona privada")
    job.set_deliverable_note(deliverable, written)
    assert deliverable.note == kept


def test_a_note_takes_140_characters_and_not_one_more() -> None:
    """RF-10: 140 characters are kept whole; with 141 it is an error and the note does not change (CA-5)."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(INTERIOR)
    longest = "ñ" * 140
    job.set_deliverable_note(deliverable, f" {longest} ")
    assert deliverable.note == longest
    with pytest.raises(NoteTooLongError):
        job.set_deliverable_note(deliverable, "a" * 141)
    assert deliverable.note == longest
    assert NOTE_MAX_LENGTH == 140


def test_the_note_of_a_deliverable_that_is_not_in_the_job_is_an_error() -> None:
    """RF-10, ADR-0016: another tab may have removed it; the one that is left, equal to it, does not get the note."""
    job = Job(ContractNumber(2026, 31))
    removed, left = job.add_deliverable(INTERIOR), job.add_deliverable(INTERIOR)
    job.remove_deliverable(removed)
    with pytest.raises(UnknownDeliverableError):
        job.set_deliverable_note(removed, "Vista de zona de baño")
    assert (removed.note, left.note) == ("", "")


def test_a_job_is_created_with_the_deliverables_it_already_had() -> None:
    """RF-40, RF-9: a job read from where it is kept has its deliverables, in order, also with the PDF generated, and
    stays locked; the list that was handed to it is not its own."""
    first = Deliverable("Perspectiva peatonal interior", "Interior.", "Vista de zona de baño")
    second = Deliverable("Perspectiva peatonal interior", "Interior.")
    handed = [first, second]
    job = Job(ContractNumber(2026, 31), status=JobStatus.PDF_GENERATED, deliverables=handed)
    handed.clear()

    assert job.deliverables == (first, second)
    assert [deliverable.note for deliverable in job.deliverables] == ["Vista de zona de baño", ""]
    with pytest.raises(JobLockedError):
        job.set_deliverable_note(first, "Vista de zona privada")


def test_a_deliverable_is_created_with_the_rules_of_its_note() -> None:
    """RF-10: the note it already had follows the same rules as a written one."""
    assert Deliverable("Interior", "Interior.", "  Vista de zona de baño ").note == "Vista de zona de baño"
    with pytest.raises(NoteTooLongError):
        Deliverable("Interior", "Interior.", "a" * 141)


def _descriptions(job: Job) -> list[str]:
    return [each.description for each in job.required_documents]


def test_a_new_job_asks_for_no_documentation() -> None:
    """RF-12: the documentation is chosen after creating the job."""
    assert Job(ContractNumber(2026, 31)).required_documents == ()


def test_a_required_document_takes_the_description_and_the_position_of_its_type() -> None:
    """RF-12, RF-39: it copies what the catalog has when it is added."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_required_document(ELEVATION)
    assert job.required_documents == (added,)
    assert added == RequiredDocument(ELEVATION.description, 2)


@pytest.mark.parametrize("attribute", ["description", "catalog_position"])
def test_a_required_document_cannot_be_changed_around_its_job(attribute: str) -> None:
    """RF-40: it has nothing that changes, so nothing can be assigned, locked job or not."""
    with pytest.raises(AttributeError):
        setattr(_locked_job().required_documents[0], attribute, 3)


@pytest.mark.parametrize("position", [1, 4], ids=["same type", "same description moved in the catalog"])
def test_a_job_asks_for_each_description_only_once(position: int) -> None:
    """RF-12: the description is what tells a kind of documentation from another (CA-2)."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_required_document(PLAN)
    with pytest.raises(DuplicateRequiredDocumentError):
        job.add_required_document(RequiredDocumentType(PLAN.description, position))
    assert job.required_documents == (added,)


def test_the_documentation_follows_the_order_of_the_catalog() -> None:
    """RF-12: whatever the order in which it is added (CA-5)."""
    job = Job(ContractNumber(2026, 31))
    for document_type in (OPENINGS, ELEVATION, PLAN):
        job.add_required_document(document_type)
    assert _descriptions(job) == [PLAN.description, ELEVATION.description, OPENINGS.description]


@pytest.mark.parametrize(
    ("first", "second"),
    [(PLAN, ELEVATION), (ELEVATION, PLAN)],
    ids=["plan first", "elevation first"],
)
def test_with_the_same_position_the_one_added_first_goes_first(
    first: RequiredDocumentType, second: RequiredDocumentType
) -> None:
    """RF-12, RF-39: two documents have the same position when the catalog changed between adding them."""
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(RequiredDocumentType(first.description, 1))
    job.add_required_document(RequiredDocumentType(second.description, 1))
    assert _descriptions(job) == [first.description, second.description]


def test_reordering_the_catalog_does_not_move_what_the_job_already_asks_for() -> None:
    """RF-39: the position is the one the type had when it was added."""
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(PLAN)
    job.add_required_document(ELEVATION)

    # The catalog now has the doors and windows first, then the elevation and then the plan.
    job.add_required_document(RequiredDocumentType(OPENINGS.description, 1))
    with pytest.raises(DuplicateRequiredDocumentError):
        job.add_required_document(RequiredDocumentType(ELEVATION.description, 2))

    assert job.required_documents == (
        RequiredDocument(PLAN.description, 1),
        RequiredDocument(OPENINGS.description, 1),
        RequiredDocument(ELEVATION.description, 2),
    )


@pytest.mark.parametrize("removed", [PLAN, ELEVATION, OPENINGS], ids=["first", "middle", "last"])
def test_removing_a_document_leaves_the_others_in_order(removed: RequiredDocumentType) -> None:
    """RF-12: only the one asked for is removed (CA-3)."""
    job = Job(ContractNumber(2026, 31))
    for document_type in (OPENINGS, PLAN, ELEVATION):
        job.add_required_document(document_type)
    job.remove_required_document(removed.description)
    assert _descriptions(job) == [each.description for each in (PLAN, ELEVATION, OPENINGS) if each != removed]


def test_removing_a_document_that_the_job_does_not_ask_for_is_an_error() -> None:
    """RF-12, ADR-0016: another tab may have removed it already; the others are not touched."""
    job = Job(ContractNumber(2026, 31))
    left = job.add_required_document(PLAN)
    with pytest.raises(UnknownRequiredDocumentError):
        job.remove_required_document(ELEVATION.description)
    assert job.required_documents == (left,)


def test_a_removed_document_can_be_added_again() -> None:
    """RF-12, RF-39: it takes the text and the position of the type it is added from now (CA-4)."""
    job = Job(ContractNumber(2026, 31))
    job.add_required_document(PLAN)
    job.add_required_document(ELEVATION)
    job.remove_required_document(PLAN.description)

    job.add_required_document(RequiredDocumentType(PLAN.description, 3))

    assert job.required_documents == (
        RequiredDocument(ELEVATION.description, 2),
        RequiredDocument(PLAN.description, 3),
    )


def test_a_job_is_created_with_the_documentation_it_already_had() -> None:
    """RF-40, RF-12: a job read from where it is kept has its documents, also with the PDF generated, in the order of
    their positions and, with the same one, in the order given; the list that was handed to it is not its own."""
    openings = RequiredDocument(OPENINGS.description, 6)
    elevation = RequiredDocument(ELEVATION.description, 1)
    plan = RequiredDocument(PLAN.description, 1)
    handed = [openings, elevation, plan]
    job = Job(ContractNumber(2026, 31), status=JobStatus.PDF_GENERATED, required_documents=handed)
    handed.clear()

    assert job.required_documents == (elevation, plan, openings)
    with pytest.raises(JobLockedError):
        job.remove_required_document(plan.description)


def test_a_job_cannot_be_created_asking_twice_for_the_same_description() -> None:
    """RF-12: the documentation it already had follows the same rule as the one that is added."""
    repeated = [RequiredDocument(PLAN.description, 1), RequiredDocument(PLAN.description, 4)]
    with pytest.raises(DuplicateRequiredDocumentError):
        Job(ContractNumber(2026, 31), required_documents=repeated)


RENDERING = WorkOrder("140-110", "Render – Renderizado", Decimal("7.00"), 11)
# The twelve work orders of the sample catalog, from 140-100 to 140-111.
SAMPLE_WORK_ORDERS = tuple(
    RENDERING if number == 110 else WorkOrder(f"140-{number}", f"Orden {number}", Decimal("22.00"), number - 99)
    for number in range(100, 112)
)
FULL = DeliverableType("Perspectiva peatonal interior", "Perspectiva peatonal interior a…", SAMPLE_WORK_ORDERS)


def test_a_new_deliverable_brings_the_default_work_orders_of_its_type_without_hours() -> None:
    """RF-41: from 140-100 to 140-111, none with hours, and the deliverable and each of them worth 0,00 €."""
    job = Job(ContractNumber(2026, 31))

    added = job.add_deliverable(FULL)

    assert [line.work_order for line in added.estimate_lines] == list(SAMPLE_WORK_ORDERS)
    assert all(line.hours == 0 and str(line.amount()) == "0.00" for line in added.estimate_lines)
    assert not added.has_hours
    assert str(added.amount()) == "0.00"


def test_the_default_work_orders_follow_the_order_of_the_catalog_and_not_the_list_of_the_type() -> None:
    """RF-41: a type that lists the 140-110 before the 140-100 gives them as the catalog has them."""
    lines = Job(ContractNumber(2026, 31)).add_deliverable(
        DeliverableType("Planta", "Planta a…", (RENDERING, CREATIVE_DIRECTION))
    )

    assert [line.work_order.code for line in lines.estimate_lines] == ["140-100", "140-110"]


def test_a_type_without_default_work_orders_gives_a_deliverable_without_work_orders() -> None:
    """RF-41: it has no work orders, no hours and an amount of 0,00 €, an exact quantity."""
    added = Job(ContractNumber(2026, 31)).add_deliverable(DeliverableType("Planta", "Planta a…", ()))

    assert added.estimate_lines == ()
    assert not added.has_hours
    assert isinstance(added.amount(), Decimal)
    assert str(added.amount()) == "0.00"


def test_a_deliverable_is_created_with_the_work_orders_and_hours_it_already_had() -> None:
    """RF-14, RF-41: what is read from where the job is kept keeps its hours, and they give its amounts."""
    deliverable = Deliverable(
        "Planta",
        "Planta a…",
        estimate_lines=[EstimateLine(RENDERING, Decimal("8")), EstimateLine(CREATIVE_DIRECTION, Decimal(0))],
    )

    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [
        ("140-100", Decimal(0)),
        ("140-110", Decimal(8)),
    ]
    assert deliverable.has_hours
    assert str(deliverable.amount()) == "56.00"


def test_a_line_of_a_deliverable_cannot_be_changed() -> None:
    """RF-14: hours are changed through the job, which checks the lock, so a line is read-only."""
    line = EstimateLine(RENDERING, Decimal(0))

    with pytest.raises(AttributeError):
        line.hours = Decimal(8)


def _with_rate(deliverable_type: DeliverableType, rate: str) -> DeliverableType:
    """The same type with the 140-100 at another rate, as if the catalog had changed."""
    changed = WorkOrder("140-100", "Render - Dirección creativa (nueva)", Decimal(rate), 1)
    return DeliverableType(deliverable_type.short_name, deliverable_type.description, (changed,))


def test_another_deliverable_of_the_job_takes_the_work_order_the_job_already_has() -> None:
    """RF-39: the 140-100 keeps its description and rate in the job while a deliverable has it, whatever the type brings."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(INTERIOR)

    second = job.add_deliverable(_with_rate(INTERIOR, "25.00"))

    assert [line.work_order for line in second.estimate_lines] == [CREATIVE_DIRECTION]


def test_another_job_takes_the_work_order_of_the_type() -> None:
    """RF-39: what a job keeps is its own, so a job that does not have the 140-100 takes the one of the catalog."""
    Job(ContractNumber(2026, 31)).add_deliverable(INTERIOR)
    other = Job(ContractNumber(2026, 32))

    added = other.add_deliverable(_with_rate(INTERIOR, "25.00"))

    assert [line.work_order.rate for line in added.estimate_lines] == [Decimal("25.00")]


def test_a_work_order_no_deliverable_has_is_forgotten() -> None:
    """RF-39: once the only deliverable that had the 140-100 is removed, the next one takes the one of the type."""
    job = Job(ContractNumber(2026, 31))
    job.remove_deliverable(job.add_deliverable(INTERIOR))

    added = job.add_deliverable(_with_rate(INTERIOR, "25.00"))

    assert [line.work_order.rate for line in added.estimate_lines] == [Decimal("25.00")]


def test_a_work_order_is_kept_while_any_deliverable_has_it() -> None:
    """RF-39: with two deliverables that have the 140-100, removing the first does not make the job forget it."""
    job = Job(ContractNumber(2026, 31))
    first, _ = job.add_deliverable(INTERIOR), job.add_deliverable(INTERIOR)
    job.remove_deliverable(first)

    added = job.add_deliverable(_with_rate(INTERIOR, "25.00"))

    assert [line.work_order for line in added.estimate_lines] == [CREATIVE_DIRECTION]


@pytest.mark.parametrize(
    "other",
    [
        WorkOrder("140-100", "Render - Dirección creativa", Decimal("25.00"), 1),
        WorkOrder("140-100", "Otra descripción", Decimal("22.00"), 1),
        WorkOrder("140-100", "Render - Dirección creativa", Decimal("22.00"), 2),
    ],
    ids=["another rate", "another description", "another place"],
)
def test_a_job_cannot_be_created_with_two_versions_of_the_same_work_order(other: WorkOrder) -> None:
    """RF-39: a job has one description, one rate and one place for each work order, in all its deliverables."""
    deliverables = [
        Deliverable("A", "A a…", estimate_lines=[EstimateLine(CREATIVE_DIRECTION, Decimal(0))]),
        Deliverable("B", "B a…", estimate_lines=[EstimateLine(other, Decimal(0))]),
    ]

    with pytest.raises(ValueError, match="140-100"):
        Job(ContractNumber(2026, 31), deliverables=deliverables)


def _hours(deliverable: Deliverable) -> dict[str, Decimal]:
    return {line.work_order.code: line.hours for line in deliverable.estimate_lines}


def test_setting_the_hours_of_a_work_order_changes_that_work_order_of_that_deliverable_only() -> None:
    """RF-14, RF-41, CA-11: the other work orders of the deliverable and the other deliverable, even of the same type,
    keep their hours."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)

    job.set_hours(first, "140-110", Decimal("8"))

    assert _hours(first)["140-110"] == Decimal("8")
    assert all(hours == 0 for code, hours in _hours(first).items() if code != "140-110")
    assert all(hours == 0 for hours in _hours(second).values())
    assert (first.has_hours, second.has_hours) == (True, False)
    assert str(first.amount()) == "56.00"
    assert str(second.amount()) == "0.00"


def test_the_hours_of_a_work_order_can_be_changed_again() -> None:
    """RF-14: the new hours replace the old ones, and the work order keeps its place."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", Decimal("8"))

    job.set_hours(added, "140-110", Decimal("7"))

    assert [line.work_order.code for line in added.estimate_lines] == [f"140-{number}" for number in range(100, 112)]
    assert _hours(added)["140-110"] == Decimal("7")
    assert str(added.amount()) == "49.00"


def test_zero_hours_leave_a_work_order_without_hours() -> None:
    """RF-41: a work order that had hours and gets 0 counts as 0 hours and is worth 0,00 €."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", Decimal("8"))

    job.set_hours(added, "140-110", Decimal(0))

    assert not added.has_hours
    assert str(added.amount()) == "0.00"


@pytest.mark.parametrize("hours", ["0.333", "-1", "NaN", "Infinity"])
def test_hours_that_are_not_valid_do_not_change_the_work_order(hours: str) -> None:
    """RF-14, RNF-10: hours with more than 2 decimals, negative or not a number are rejected, and the previous ones stay."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", Decimal("8"))

    with pytest.raises(InvalidQuantityError):
        job.set_hours(added, "140-110", Decimal(hours))

    assert _hours(added)["140-110"] == Decimal("8")


def test_setting_the_hours_of_a_deliverable_that_is_not_in_the_job_is_an_error() -> None:
    """RF-14: for example because it was removed in another tab."""
    job = Job(ContractNumber(2026, 31))
    removed = job.add_deliverable(FULL)
    job.remove_deliverable(removed)

    with pytest.raises(UnknownDeliverableError):
        job.set_hours(removed, "140-110", Decimal("8"))


def test_setting_the_hours_of_a_work_order_the_deliverable_does_not_have_is_an_error() -> None:
    """RF-41: a work order that is not among its work orders cannot get hours."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(INTERIOR)

    with pytest.raises(UnknownWorkOrderError, match="140-110"):
        job.set_hours(added, "140-110", Decimal("8"))

    assert not added.has_hours


def test_hours_whose_amount_does_not_fit_do_not_change_the_work_order() -> None:
    """RF-14, RF-15, RNF-3: 10^25 hours pass the check of the hours, but at 22,00 €/h their amount cannot be
    calculated, so they are rejected like any other invalid hours and the work order keeps its hours and its amount."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-100", Decimal("8"))

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", Decimal("1" + "0" * 25))

    assert _hours(added)["140-100"] == Decimal("8")
    assert str(added.amount()) == "176.00"


def test_the_same_hours_are_accepted_where_their_amount_fits() -> None:
    """RF-14: there is no maximum of hours, only what the amount allows: at 7,00 €/h, 10^25 hours fit."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)

    job.set_hours(added, "140-110", Decimal("1" + "0" * 25))

    assert str(added.amount()) == "70000000000000000000000000.00"


def test_hours_that_make_the_amount_of_the_deliverable_not_fit_are_rejected() -> None:
    """RF-14, RF-17, RNF-3: each amount fits, but the deliverable would not, so the hours that go over are rejected
    and the earlier ones stay."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", Decimal("1" + "0" * 25))

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", Decimal("3" + "0" * 24))

    assert _hours(added)["140-100"] == Decimal(0)
    assert str(added.amount()) == "70000000000000000000000000.00"


def test_hours_that_make_the_total_of_the_job_not_fit_are_rejected() -> None:
    """RF-14, RF-17, RNF-3: 4·10^24 hours at 22,00 €/h make 88·10^24 €, which fits, but not with the VAT added, so the
    job could not be priced: they are rejected, the work order keeps its hours and the job its price; hours that
    still fit are accepted."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-100", Decimal("8"))

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", Decimal("4" + "0" * 24))

    assert _hours(added)["140-100"] == Decimal("8")
    assert str(job.total()) == "212.96"
    job.set_hours(added, "140-100", Decimal("3" + "0" * 24))
    assert str(job.total()) == "79860000000000000000000000.00"


def test_hours_that_make_the_subtotal_of_the_job_not_fit_are_rejected() -> None:
    """RF-14, RF-17, RNF-3: each of two deliverables of 7·10^25 € fits, but the subtotal of the job would not, so the
    hours of the second are rejected, it stays without hours and the job can still be priced."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    job.set_hours(first, "140-110", Decimal("1" + "0" * 25))

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(second, "140-110", Decimal("1" + "0" * 25))

    assert _hours(second)["140-110"] == Decimal(0)
    assert str(job.subtotal()) == "70000000000000000000000000.00"
    assert job.deposit() + job.final_payment() == job.total()


def _in_catalog(*codes_and_positions: tuple[str, int]) -> DeliverableType:
    work_orders = tuple(
        WorkOrder(code, f"Orden {code}", Decimal("22.00"), position) for code, position in codes_and_positions
    )
    return DeliverableType("Planta", "Planta a…", work_orders)


def test_the_work_orders_go_by_their_place_in_the_catalog_even_if_the_codes_say_otherwise() -> None:
    """RF-41: the 140-102 placed before the 140-101 in the catalog comes before it in the deliverable."""
    deliverable_type = _in_catalog(("140-101", 3), ("140-100", 1), ("140-102", 2))

    added = Job(ContractNumber(2026, 31)).add_deliverable(deliverable_type)

    assert [line.work_order.code for line in added.estimate_lines] == ["140-100", "140-102", "140-101"]


def test_two_work_orders_with_the_same_place_go_by_code() -> None:
    """RF-41: it can happen when the catalog changes between two deliverables, and the order must not depend on how
    they were read."""
    deliverable = Deliverable(
        "Planta",
        "Planta a…",
        estimate_lines=[
            EstimateLine(WorkOrder("140-102", "Orden", Decimal("22.00"), 2), Decimal(0)),
            EstimateLine(WorkOrder("140-101", "Orden", Decimal("22.00"), 2), Decimal(0)),
        ],
    )

    assert [line.work_order.code for line in deliverable.estimate_lines] == ["140-101", "140-102"]


def test_adding_a_deliverable_puts_the_place_of_the_catalog_in_the_work_orders_the_job_has() -> None:
    """RF-39, RF-41: if the catalog moves the 140-100 later, the next deliverable and the one the job already had both
    follow the new order, with the hours of the old one intact; a job that has none takes the new place as well."""
    job = Job(ContractNumber(2026, 31))
    first = job.add_deliverable(_in_catalog(("140-100", 1), ("140-101", 2)))
    job.set_hours(first, "140-100", Decimal("8"))
    moved = _in_catalog(("140-101", 1), ("140-100", 2))

    second = job.add_deliverable(moved)
    other = Job(ContractNumber(2026, 32)).add_deliverable(moved)

    assert [line.work_order.code for line in second.estimate_lines] == ["140-101", "140-100"]
    assert [line.work_order.code for line in first.estimate_lines] == ["140-101", "140-100"]
    assert _hours(first)["140-100"] == Decimal("8")
    assert [line.work_order.code for line in other.estimate_lines] == ["140-101", "140-100"]


def test_the_place_is_updated_but_the_description_and_rate_stay_as_they_came_in() -> None:
    """RF-39, RF-41, AR-3: the 140-103 of the job moves from the place 3 to the 5, because the catalog put two work
    orders before it, but it keeps its rate; the new deliverable comes out in the order of the current catalog."""
    job = Job(ContractNumber(2026, 31))
    first = job.add_deliverable(_in_catalog(("140-103", 3)))
    current = DeliverableType(
        "Planta",
        "Planta a…",
        (
            WorkOrder("140-103", "Otra descripción", Decimal("25.00"), 5),
            WorkOrder("140-104", "Orden", Decimal("22.00"), 4),
        ),
    )

    second = job.add_deliverable(current)

    assert [line.work_order.code for line in second.estimate_lines] == ["140-104", "140-103"]
    [kept, *_] = [line.work_order for line in second.estimate_lines if line.work_order.code == "140-103"]
    assert (kept.description, kept.rate, kept.position) == ("Orden 140-103", Decimal("22.00"), 5)
    assert first.estimate_lines[0].work_order == kept


def test_a_work_order_the_new_deliverable_does_not_bring_keeps_its_place() -> None:
    """RF-41: a known limit. Only the work orders of the type that comes in are brought up to date."""
    job = Job(ContractNumber(2026, 31))
    first = job.add_deliverable(_in_catalog(("140-101", 1), ("140-102", 2)))

    job.add_deliverable(_in_catalog(("140-102", 5)))

    assert [(line.work_order.code, line.work_order.position) for line in first.estimate_lines] == [
        ("140-101", 1),
        ("140-102", 5),
    ]


def test_a_deliverable_cannot_have_the_same_work_order_twice() -> None:
    """RF-14: a work order cannot be twice in one deliverable, whatever its hours, or its amount would be counted twice."""
    lines = [EstimateLine(RENDERING, Decimal("8")), EstimateLine(RENDERING, Decimal("8"))]

    with pytest.raises(ValueError, match="140-110"):
        Deliverable("Planta", "Planta a…", estimate_lines=lines)


def test_the_same_work_order_can_be_in_two_deliverables_of_the_job() -> None:
    """RF-14, CA-11: each deliverable has its own hours for the same work order."""
    first = Deliverable("A", "A a…", estimate_lines=[EstimateLine(RENDERING, Decimal("8"))])
    second = Deliverable("B", "B a…", estimate_lines=[EstimateLine(RENDERING, Decimal("1"))])

    job = Job(ContractNumber(2026, 31), deliverables=[first, second])

    assert [str(each.amount()) for each in job.deliverables] == ["56.00", "7.00"]


def _prices(job: Job) -> list[str]:
    """Subtotal, VAT, total, deposit and final payment of a job, as the designer reads them."""
    return [str(each) for each in (job.subtotal(), job.vat(), job.total(), job.deposit(), job.final_payment())]


def _job_of_102_50() -> Job:
    """A job with one deliverable of 4,5 h at 22 €/h and 0,5 h at 7 €/h: 102,50 €."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(
        DeliverableType("Perspectiva baño 4K", "Perspectiva baño 4K", (WORK_ORDERS["140-100"], WORK_ORDERS["140-110"]))
    )
    job.set_hours(deliverable, "140-100", Decimal("4.5"))
    job.set_hours(deliverable, "140-110", Decimal("0.5"))
    return job


def test_the_prices_of_the_contract_20240024() -> None:
    """RF-17, RNF-3, CA-1: 370,40 € of subtotal, 77,78 € of VAT (77,784), 448,18 € of total and two payments of 224,09 €."""
    assert _prices(job_20240024()) == ["370.40", "77.78", "448.18", "224.09", "224.09"]


def test_the_prices_of_the_contract_20230023() -> None:
    """RF-17, RNF-3, CA-2: 455,70 € of subtotal, 95,70 € of VAT (95,697), 551,40 € of total and two payments of 275,70 €."""
    assert _prices(job_20230023()) == ["455.70", "95.70", "551.40", "275.70", "275.70"]


def test_the_vat_and_the_deposit_of_a_job_round_half_a_cent_up() -> None:
    """RF-17, RNF-3, CA-3: 102,50 € of subtotal give 21,53 € of VAT (21,525) and 124,03 € of total, whose deposit is
    62,02 € (62,015) and what is left, 62,01 €."""
    assert _prices(_job_of_102_50()) == ["102.50", "21.53", "124.03", "62.02", "62.01"]


def test_the_prices_follow_the_removal_of_a_deliverable() -> None:
    """RF-17, CA-4: without the "Perspectiva inodoro 4K" (93,40 €) the subtotal is 277,00 €, and the deposit, 167,59 €,
    is one cent more than the last payment."""
    job = job_20240024()
    job.remove_deliverable(job.deliverables[2])
    assert _prices(job) == ["277.00", "58.17", "335.17", "167.59", "167.58"]


def test_the_prices_follow_a_change_of_hours() -> None:
    """RF-17, CA-5: the 140-110 of the "Perspectiva baño 4K" from 8 to 7 hours takes 7,00 € off the subtotal."""
    job = job_20240024()
    job.set_hours(job.deliverables[1], "140-110", Decimal(7))
    assert _prices(job) == ["363.40", "76.31", "439.71", "219.86", "219.85"]


def test_the_prices_of_a_deliverable_without_a_work_order_with_hours() -> None:
    """RF-17, CA-10: a "Perspectiva baño 4K" without the 140-109, 0,2 h at 22,00 €/h (4,40 €), lowers the subtotal to
    366,00 €."""
    job = job_20240024()
    bathroom = job.deliverables[1]
    without_effects = Deliverable(
        bathroom.short_name,
        bathroom.description,
        estimate_lines=[line for line in bathroom.estimate_lines if line.work_order.code != "140-109"],
    )
    job = Job(job.contract_number, deliverables=[job.deliverables[0], without_effects, job.deliverables[2]])
    assert _prices(job) == ["366.00", "76.86", "442.86", "221.43", "221.43"]


def test_a_job_without_hours_has_every_price_at_zero() -> None:
    """RF-17, RNF-3, CA-6: with no deliverable, or with a deliverable without hours, the five amounts are 0,00 €,
    exact quantities and not floats."""
    job = Job(ContractNumber(2026, 31))
    assert _prices(job) == ["0.00"] * 5
    job.add_deliverable(INTERIOR)
    assert _prices(job) == ["0.00"] * 5
    assert all(isinstance(each, Decimal) for each in (job.subtotal(), job.vat(), job.total()))
    assert all(isinstance(each, Decimal) for each in (job.deposit(), job.final_payment()))


@pytest.mark.parametrize("job", [job_20240024(), job_20230023(), _job_of_102_50(), Job(ContractNumber(2026, 31))])
def test_the_deposit_and_the_final_payment_always_add_up_to_the_total(job: Job) -> None:
    """RF-17, RNF-3: the two payments are the exact total, with no cent lost or added by the rounding."""
    assert job.deposit() + job.final_payment() == job.total()


def test_the_total_of_a_job_is_not_kept_but_calculated_each_time() -> None:
    """RF-17, ADR-0014: changing the hours changes every price, with nothing to update."""
    job = job_20240024()
    before = job.total()
    job.set_hours(job.deliverables[1], "140-110", Decimal(7))
    assert (before, job.total()) == (Decimal("448.18"), Decimal("439.71"))
