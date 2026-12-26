"""The minimal job and its lock while it has a generated PDF (ADR-0016)."""

from collections.abc import Callable
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from contractmaker.domain.calculation import (
    InvalidDaysError,
    InvalidQuantityError,
    deposit,
    rush_surcharge,
    sum_amounts,
    vat,
)
from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract import ContractObstacle, GeneratedPdf, ObstacleReason
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import (
    NOTE_MAX_LENGTH,
    Deliverable,
    DuplicateRequiredDocumentError,
    DuplicateWorkOrderError,
    EstimateLine,
    Job,
    JobLockedError,
    JobNotRushError,
    JobRushError,
    JobStatus,
    NoteTooLongError,
    RequiredDocument,
    UnknownDeliverableError,
    UnknownRequiredDocumentError,
    UnknownWorkOrderError,
)
from tests.reference_jobs import SOME_PDF, WORK_ORDERS, job_20230023, job_20240024, reference_job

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
    job.mark_pdf_generated(SOME_PDF)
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


def test_a_job_cannot_be_created_with_its_pdf_generated_and_no_pdf() -> None:
    """RF-5, RF-40: "PDF generado" always goes with the PDF that locked the job."""
    with pytest.raises(ValueError, match="without its PDF"):
        Job(ContractNumber(2026, 25), status=JobStatus.PDF_GENERATED)


def test_a_job_gives_the_date_of_its_last_pdf() -> None:
    """RF-5: the date of the last PDF is one of the data of a job in the list."""
    assert Job(ContractNumber(2026, 25), last_pdf=SOME_PDF).last_pdf_date == date(2027, 2, 1)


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
        lambda job: job.set_rush(True),
        lambda job: job.add_deliverable(EXTERIOR),
        lambda job: job.remove_deliverable(job.deliverables[0]),
        lambda job: job.set_deliverable_note(job.deliverables[0], "Otra"),
        lambda job: job.set_hours(job.deliverables[0], "140-100", Decimal(8)),
        lambda job: job.add_work_order(job.deliverables[0], FURNITURE_150_102),
        lambda job: job.remove_work_order(job.deliverables[0], "140-100"),
        lambda job: job.add_required_document(ELEVATION),
        lambda job: job.remove_required_document(PLAN.description),
    ],
    ids=[
        "client",
        "project",
        "start_date",
        "rush",
        "add deliverable",
        "remove deliverable",
        "note",
        "hours",
        "add work order",
        "remove work order",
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
    assert not job.is_rush
    assert job.deliverables == deliverables
    assert job.required_documents == documents
    assert [each.note for each in deliverables] == ["Vista de zona de baño"]
    assert [line.hours for line in deliverables[0].estimate_lines] == [0]
    assert job.status is JobStatus.PDF_GENERATED


@pytest.mark.parametrize(
    "attribute",
    [
        "contract_number",
        "client_name",
        "project_name",
        "start_date",
        "status",
        "is_rush",
        "deliverables",
        "required_documents",
    ],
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
    job = Job(ContractNumber(2026, 31), status=JobStatus.PDF_GENERATED, last_pdf=SOME_PDF, deliverables=handed)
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
    job = Job(ContractNumber(2026, 31), status=JobStatus.PDF_GENERATED, last_pdf=SOME_PDF, required_documents=handed)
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
# Work orders of other categories, placed as in the sample catalog: the 130 before the 140 and the 150 after it.
MODELLING_130_100 = WorkOrder("130-100", "Modelado – Dirección", Decimal("22.00"), 5)
MODELLING_130_102 = WorkOrder("130-102", "Modelado – Ortogonal", Decimal("22.00"), 7)
FURNITURE_150_102 = WorkOrder("150-102", "Modelado mobiliario – Modelado ortogonal", Decimal("22.00"), 25)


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


# At 7,00 €/h, 54,6·10^24 €: a job can be priced with them, rush or not, but not with them twice.
HOURS_THAT_FIT_ONCE = Decimal("78" + "0" * 23)
# Its hours are its amount, so a test can choose the subtotal to the cent.
AT_ONE_EURO = DeliverableType(
    "Vista", "Vista", (WorkOrder("140-100", "Render - Dirección creativa", Decimal("1.00"), 1),)
)


def test_the_same_hours_are_accepted_where_their_amount_fits() -> None:
    """RF-14: there is no maximum of hours, only what the amount allows: 78·10^23 hours do not
    fit at 22,00 €/h, but they do at 7,00 €/h."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", HOURS_THAT_FIT_ONCE)

    job.set_hours(added, "140-110", HOURS_THAT_FIT_ONCE)

    assert str(added.amount()) == "54600000000000000000000000.00"


def test_hours_that_make_the_amount_of_the_deliverable_not_fit_are_rejected() -> None:
    """RF-14, RF-17, RNF-3: each amount fits, but the deliverable would not, so the hours that go over are rejected
    and the earlier ones stay."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", HOURS_THAT_FIT_ONCE)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", Decimal("3" + "0" * 24))

    assert _hours(added)["140-100"] == Decimal(0)
    assert str(added.amount()) == "54600000000000000000000000.00"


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
    job.set_hours(added, "140-100", Decimal("2" + "0" * 24))
    assert str(job.total()) == "53240000000000000000000000.00"


def test_hours_that_make_the_subtotal_of_the_job_not_fit_are_rejected() -> None:
    """RF-14, RF-17, RNF-3: each of two deliverables of 54,6·10^24 € fits, but the subtotal of the job would not, so the
    hours of the second are rejected, it stays without hours and the job can still be priced."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    job.set_hours(first, "140-110", HOURS_THAT_FIT_ONCE)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(second, "140-110", HOURS_THAT_FIT_ONCE)

    assert _hours(second)["140-110"] == Decimal(0)
    assert str(job.subtotal()) == "54600000000000000000000000.00"
    assert job.deposit() + job.final_payment() == job.total()


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_hours_that_only_fit_while_the_job_is_not_rush_are_rejected(is_rush: bool) -> None:
    """RF-14, RF-37, RNF-3: 10^25 hours at 7,00 €/h make 70·10^24 €, whose total fits without the rush surcharge but
    not with it: they are rejected, whether the job is rush or not, so that marking it does not leave it without a
    price."""
    job = Job(ContractNumber(2026, 31), is_rush=is_rush)
    added = job.add_deliverable(FULL)
    job.set_hours(added, "140-110", Decimal(8))

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-110", Decimal("1" + "0" * 25))

    assert _hours(added)["140-110"] == Decimal(8)
    assert str(added.amount()) == "56.00"


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_hours_that_only_fit_while_the_job_is_rush_are_rejected(is_rush: bool) -> None:
    """RF-14, RF-37, RNF-3, ADR-0012: the surcharge is rounded, so it can give a base whose VAT is exact when that of
    the subtotal is not. Those hours are rejected too, whether the job is rush or not: unmarking it does not leave it
    without a price."""
    subtotal = Decimal("5" + "0" * 24 + ".13")
    with pytest.raises(InvalidQuantityError):
        vat(subtotal)
    base = sum_amounts((subtotal, rush_surcharge(subtotal)))
    total = sum_amounts((base, vat(base)))
    assert sum_amounts((total, -deposit(total))) > 0
    job = Job(ContractNumber(2026, 31), is_rush=is_rush)
    added = job.add_deliverable(AT_ONE_EURO)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", subtotal)

    assert _hours(added)["140-100"] == Decimal(0)


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_hours_whose_total_fits_but_not_its_payments_are_rejected(is_rush: bool) -> None:
    """RF-14, RF-17, RF-37, RNF-3: with 12·10^24 + 0,40 € of subtotal the total can be calculated, rush or not, but not
    the deposit of the rush one: the hours are rejected, because the page of the job shows the payments too."""
    subtotal = Decimal("12" + "0" * 24 + ".40")
    assert sum_amounts((subtotal, vat(subtotal))) > 0
    base = sum_amounts((subtotal, rush_surcharge(subtotal)))
    with pytest.raises(InvalidQuantityError):
        deposit(sum_amounts((base, vat(base))))
    job = Job(ContractNumber(2026, 31), is_rush=is_rush)
    added = job.add_deliverable(AT_ONE_EURO)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_hours(added, "140-100", subtotal)

    assert _hours(added)["140-100"] == Decimal(0)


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


def _lines(deliverable: Deliverable) -> list[str]:
    return [line.work_order.code for line in deliverable.estimate_lines]


def _full_with_hours_of_ca_1() -> tuple[Job, Deliverable]:
    """The "Perspectiva peatonal interior" of CA-1 of E2-H2, which comes to 137,40 €, with the 140 at the place the
    sample catalog gives it once it has the 29 work orders."""
    job = Job(ContractNumber(2026, 31))
    placed = tuple(replace(work_order, position=work_order.position + 10) for work_order in SAMPLE_WORK_ORDERS)
    deliverable = job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "Perspectiva…", placed))
    for code, hours in {
        "140-100": "1",
        "140-102": "0.3",
        "140-103": "0.3",
        "140-104": "0.2",
        "140-105": "0.5",
        "140-108": "0.7",
        "140-109": "0.2",
        "140-110": "8",
        "140-111": "0.5",
    }.items():
        job.set_hours(deliverable, code, Decimal(hours))
    return job, deliverable


def test_work_orders_of_other_categories_are_added_to_a_deliverable_with_their_amounts() -> None:
    """RF-14, RF-41, CA-1: the 130-100 with 0,1 h, the 130-102 with 0,2 and the 150-102 with 0,7 come to 2,20, 4,40 and
    15,40 €, and the deliverable to 159,40 €."""
    job, deliverable = _full_with_hours_of_ca_1()
    assert str(deliverable.amount()) == "137.40"

    for work_order, hours in ((MODELLING_130_100, "0.1"), (MODELLING_130_102, "0.2"), (FURNITURE_150_102, "0.7")):
        job.add_work_order(deliverable, work_order)
        job.set_hours(deliverable, work_order.code, Decimal(hours))

    amounts = {line.work_order.code: str(line.amount()) for line in deliverable.estimate_lines}
    assert [amounts["130-100"], amounts["130-102"], amounts["150-102"]] == ["2.20", "4.40", "15.40"]
    assert str(deliverable.amount()) == "159.40"


def test_an_added_work_order_comes_in_without_hours_with_the_description_and_rate_it_is_given() -> None:
    """RF-14, RF-41, CA-2: it gives back its line, worth 0,00 €, and the deliverable is not worth more."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(FULL)

    line = job.add_work_order(deliverable, FURNITURE_150_102)

    assert line == EstimateLine(FURNITURE_150_102, Decimal(0))
    assert deliverable.estimate_lines[-1] == line
    assert str(line.amount()) == "0.00"
    assert str(deliverable.amount()) == "0.00"
    assert not deliverable.has_hours


def test_the_work_orders_added_go_in_the_order_of_the_catalog_and_not_in_the_order_added() -> None:
    """RF-41, CA-3: the 150-102 and then the 130-102 end up as the 130-102, the 140 and the 150-102."""
    job, deliverable = _full_with_hours_of_ca_1()

    job.add_work_order(deliverable, FURNITURE_150_102)
    job.add_work_order(deliverable, MODELLING_130_102)

    assert _lines(deliverable) == ["130-102", *(f"140-{number}" for number in range(100, 112)), "150-102"]


def test_a_work_order_the_deliverable_already_has_is_not_added_again() -> None:
    """RF-14, RF-41, CA-6, AR-1: it is an error and nothing changes, neither its hours nor the others, nor the place
    of the work order in the deliverables that have it, even if the catalog now gives it another."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    job.set_hours(first, "140-110", Decimal("8"))
    before = first.estimate_lines, second.estimate_lines
    moved = replace(RENDERING, position=0)

    with pytest.raises(DuplicateWorkOrderError, match="140-110"):
        job.add_work_order(first, moved)

    assert (first.estimate_lines, second.estimate_lines) == before
    assert _hours(first)["140-110"] == Decimal("8")


def test_a_work_order_one_deliverable_has_can_be_added_to_another() -> None:
    """RF-14, CA-6: each deliverable has its own hours for the same work order."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(DeliverableType("Planta", "Planta a…", ()))
    job.set_hours(first, "140-110", Decimal("8"))

    job.add_work_order(second, RENDERING)

    assert _hours(second) == {"140-110": Decimal(0)}
    assert _hours(first)["140-110"] == Decimal("8")


def test_an_added_work_order_takes_the_description_and_rate_another_deliverable_has_it_with() -> None:
    """RF-39: the 140-110 of the catalog is now at 25,00 €/h, but the job keeps it at 7,00 €/h while a deliverable has it."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(FULL)
    second = job.add_deliverable(DeliverableType("Planta", "Planta a…", ()))
    changed = replace(RENDERING, description="Render – Renderizado (nueva)", rate=Decimal("25.00"))

    line = job.add_work_order(second, changed)

    assert line.work_order == RENDERING


def test_a_work_order_no_deliverable_has_is_added_with_the_description_and_rate_it_is_given() -> None:
    """RF-39, CA-11: with nobody having it, it comes in as the catalog has it now."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(DeliverableType("Planta", "Planta a…", ()))
    changed = replace(RENDERING, rate=Decimal("25.00"))

    line = job.add_work_order(deliverable, changed)

    assert line.work_order == changed


def test_adding_a_work_order_puts_its_place_up_to_date_in_all_the_deliverables_that_have_it() -> None:
    """RF-39, RF-41: the catalog put the 150 before the 140, so the 150-102 goes from the place 25 to the 13. The one of
    the first deliverable moves with the one that comes in on the second, and keeps its 0,7 h and its rate. The 140 keep
    their places, from 11 to 22, so both show it between the 140-102 and the 140-103."""
    job = Job(ContractNumber(2026, 31))
    placed = tuple(replace(work_order, position=work_order.position + 10) for work_order in SAMPLE_WORK_ORDERS)
    interior = DeliverableType("Perspectiva peatonal interior", "Perspectiva…", placed)
    first, second = job.add_deliverable(interior), job.add_deliverable(interior)
    job.add_work_order(first, FURNITURE_150_102)
    job.set_hours(first, "150-102", Decimal("0.7"))
    moved = replace(FURNITURE_150_102, position=13, rate=Decimal("30.00"))

    line = job.add_work_order(second, moved)

    assert line.work_order == replace(FURNITURE_150_102, position=13)
    assert _lines(first) == _lines(second)
    assert _lines(first)[2:5] == ["140-102", "150-102", "140-103"]
    assert first.estimate_lines[3].work_order == line.work_order
    assert _hours(first)["150-102"] == Decimal("0.7")


def test_adding_a_work_order_to_a_deliverable_that_is_not_in_the_job_is_an_error() -> None:
    """RF-14: for example because it was removed in another tab."""
    job = Job(ContractNumber(2026, 31))
    removed = job.add_deliverable(FULL)
    job.remove_deliverable(removed)

    with pytest.raises(UnknownDeliverableError):
        job.add_work_order(removed, FURNITURE_150_102)

    assert "150-102" not in _lines(removed)


def test_removing_a_work_order_takes_its_hours_and_its_amount_out_of_that_deliverable_only() -> None:
    """RF-42, RF-39, CA-7: the 140-109 with 0,2 h at 22,00 €/h goes, the deliverable comes down 4,40 € and no other
    changes."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    for each in (first, second):
        job.set_hours(each, "140-109", Decimal("0.2"))

    job.remove_work_order(first, "140-109")

    assert "140-109" not in _lines(first)
    assert (str(first.amount()), str(second.amount())) == ("0.00", "4.40")
    assert _hours(second)["140-109"] == Decimal("0.2")
    assert len(first.estimate_lines) == 11


def test_a_work_order_that_was_removed_comes_back_without_hours_and_in_its_place() -> None:
    """RF-42, RF-41, CA-8: between the 140-108 and the 140-110, with 0,00 €."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(FULL)
    job.set_hours(deliverable, "140-109", Decimal("0.2"))
    job.remove_work_order(deliverable, "140-109")

    job.add_work_order(deliverable, SAMPLE_WORK_ORDERS[9])

    assert _lines(deliverable)[8:11] == ["140-108", "140-109", "140-110"]
    assert _hours(deliverable)["140-109"] == Decimal(0)
    assert str(deliverable.amount()) == "0.00"


def test_a_deliverable_can_be_left_without_work_orders_and_admits_new_ones() -> None:
    """RF-42, CA-9: with no lines and 0,00 €, an exact quantity."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(FULL)
    job.set_hours(deliverable, "140-110", Decimal("8"))

    for code in _lines(deliverable):
        job.remove_work_order(deliverable, code)

    assert deliverable.estimate_lines == ()
    assert not deliverable.has_hours
    assert isinstance(deliverable.amount(), Decimal)
    assert str(deliverable.amount()) == "0.00"
    assert job.deliverables == (deliverable,)
    job.add_work_order(deliverable, RENDERING)
    assert _lines(deliverable) == ["140-110"]


def test_a_removed_work_order_comes_back_with_the_rate_another_deliverable_keeps() -> None:
    """RF-39, RF-42, CA-11: the catalog now has the 140-109 at 25,00 €/h, but the second deliverable still has it at
    22,00 €/h, so it comes back to the first at 22,00."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    in_catalog = replace(SAMPLE_WORK_ORDERS[9], rate=Decimal("25.00"))
    job.remove_work_order(first, "140-109")

    line = job.add_work_order(first, in_catalog)

    assert line.work_order.rate == Decimal("22.00")
    assert second.estimate_lines[9].work_order == line.work_order


def test_a_work_order_no_deliverable_keeps_comes_back_with_the_rate_of_the_catalog() -> None:
    """RF-39, RF-42, CA-11: after removing it from both, the job forgets it, and it comes back at 25,00 €/h."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    in_catalog = replace(SAMPLE_WORK_ORDERS[9], rate=Decimal("25.00"))
    job.remove_work_order(first, "140-109")
    job.remove_work_order(second, "140-109")

    line = job.add_work_order(first, in_catalog)

    assert line.work_order.rate == Decimal("25.00")


def test_removing_a_work_order_the_deliverable_does_not_have_is_an_error() -> None:
    """RF-42: for example because it was removed in another tab; nothing changes."""
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(DeliverableType("Planta", "Planta a…", (RENDERING,)))
    before = deliverable.estimate_lines

    with pytest.raises(UnknownWorkOrderError, match="140-100"):
        job.remove_work_order(deliverable, "140-100")

    assert deliverable.estimate_lines == before


def test_removing_a_work_order_of_a_deliverable_that_is_not_in_the_job_is_an_error() -> None:
    """RF-42: for example because it was removed in another tab."""
    job = Job(ContractNumber(2026, 31))
    removed = job.add_deliverable(FULL)
    job.remove_deliverable(removed)

    with pytest.raises(UnknownDeliverableError):
        job.remove_work_order(removed, "140-110")


@pytest.mark.parametrize(("job", "expected"), [(job_20240024(), "33.2"), (job_20230023(), "26.85")])
def test_the_total_hours_of_a_reference_contract(job: Job, expected: str) -> None:
    """RF-18, RNF-3, CA-1, CA-2: the hours of all the work orders of all the deliverables."""
    assert job.total_hours() == Decimal(expected)


def test_the_hours_of_a_work_order_at_zero_rate_count() -> None:
    """RF-18, RF-21, CA-5: 1 hour at 0,00 €/h adds to the total of hours and nothing to the price."""
    textures = WorkOrder("140-107", "Render - Adquisición de mapas o texturas", Decimal("0.00"), 1)
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(DeliverableType("Vista", "Vista", (textures,)))
    job.set_hours(deliverable, textures.code, Decimal(1))
    assert job.total_hours() == Decimal(1)
    assert job.total() == Decimal("0.00")


@pytest.mark.parametrize("deliverables", [(), (INTERIOR,)], ids=["no deliverables", "no hours"])
def test_the_total_hours_of_a_job_without_hours_is_an_exact_zero(deliverables: tuple[DeliverableType, ...]) -> None:
    """RF-18, RNF-3, CA-4: a Decimal, and not an int or a float."""
    job = Job(ContractNumber(2026, 31))
    for deliverable_type in deliverables:
        job.add_deliverable(deliverable_type)
    total = job.total_hours()
    assert isinstance(total, Decimal)
    assert total == 0


def test_removing_a_work_order_takes_its_hours_off_the_total() -> None:
    """RF-18, CA-6: without the 140-109 of the "Perspectiva baño 4K", 0,2 hours, 33 are left."""
    job = job_20240024()
    job.remove_work_order(job.deliverables[1], "140-109")
    assert job.total_hours() == Decimal(33)


def test_the_total_hours_follow_a_change_of_hours() -> None:
    """RF-18, CA-7: the 140-110 of the "Perspectiva baño 4K" from 8 to 6,8 hours leaves 32."""
    job = job_20240024()
    job.set_hours(job.deliverables[1], "140-110", Decimal("6.8"))
    assert job.total_hours() == Decimal(32)


def _job_of_one_hour_at_zero_rate() -> Job:
    textures = WorkOrder("140-107", "Render - Adquisición de mapas o texturas", Decimal("0.00"), 1)
    job = Job(ContractNumber(2026, 31))
    deliverable = job.add_deliverable(DeliverableType("Vista", "Vista", (textures,)))
    job.set_hours(deliverable, textures.code, Decimal(1))
    return job


def _job_20240024_with_32_hours() -> Job:
    job = job_20240024()
    job.set_hours(job.deliverables[1], "140-110", Decimal("6.8"))
    return job


@pytest.mark.parametrize(
    ("job", "turnaround", "revision"),
    [
        (job_20240024(), 5, 10),
        (job_20230023(), 4, 8),
        (Job(ContractNumber(2026, 31)), 0, 0),
        (_job_of_one_hour_at_zero_rate(), 1, 2),
        (_job_20240024_with_32_hours(), 4, 8),
    ],
    ids=["20240024", "20230023", "without hours", "zero rate", "32 hours"],
)
def test_the_deadlines_of_a_job_come_from_its_total_hours(job: Job, turnaround: int, revision: int) -> None:
    """RF-18, RF-19, CA-1, CA-2, CA-4, CA-5, CA-7."""
    assert job.turnaround_days() == turnaround
    assert job.revision_days() == revision


def _rush(job: Job) -> Job:
    job.set_rush(True)
    return job


def test_a_new_job_is_not_rush() -> None:
    """RF-13, CA-10: a job is not rush until the designer marks it, so it has no surcharge, which is not one of 0,00 €."""
    job = Job(ContractNumber(2026, 31))
    assert job.is_rush is False
    assert job.rush_surcharge() is None


def test_a_job_is_created_with_the_rush_mark_it_already_had() -> None:
    """RF-13: also with its PDF generated, when marking it is no longer allowed."""
    job = Job(ContractNumber(2026, 31), status=JobStatus.PDF_GENERATED, last_pdf=SOME_PDF, is_rush=True)
    assert job.is_rush is True


def test_a_rush_job_has_a_surcharge_that_counts_in_the_vat_and_the_total() -> None:
    """RF-17, RF-37, RNF-3, CA-1: 185,20 € of surcharge on 370,40 €, and the VAT is that of 555,60 € (116,676)."""
    job = _rush(job_20240024())
    assert str(job.rush_surcharge()) == "185.20"
    assert _prices(job) == ["370.40", "116.68", "672.28", "336.14", "336.14"]


def test_the_surcharge_of_a_job_rounds_half_a_cent_up() -> None:
    """RF-17, RF-37, RNF-3, CA-4: 99,77 € of subtotal give 49,89 € of surcharge (49,885; to even it would be 49,88), and
    the two payments add up to the total."""
    job = Job(ContractNumber(2026, 31))
    work_orders = (WORK_ORDERS["140-100"], WORK_ORDERS["140-110"])
    deliverable = job.add_deliverable(DeliverableType("Vista", "Vista", work_orders))
    job.set_hours(deliverable, "140-100", Decimal("4.5"))
    job.set_hours(deliverable, "140-110", Decimal("0.11"))
    job.set_rush(True)

    assert str(job.rush_surcharge()) == "49.89"
    assert _prices(job) == ["99.77", "31.43", "181.09", "90.55", "90.54"]
    assert job.deposit() + job.final_payment() == job.total()


def test_the_surcharge_of_a_rush_job_follows_a_change_of_hours() -> None:
    """RF-17, RF-37, CA-5, ADR-0014: the 140-110 of the "Perspectiva baño 4K" from 8 to 7 hours."""
    job = _rush(job_20240024())
    job.set_hours(job.deliverables[1], "140-110", Decimal(7))
    assert str(job.rush_surcharge()) == "181.70"
    assert _prices(job) == ["363.40", "114.47", "659.57", "329.79", "329.78"]


def test_a_rush_job_without_hours_has_a_surcharge_of_zero() -> None:
    """RF-37, RNF-3, CA-6: a surcharge of 0,00 €, an exact quantity, and not the lack of one."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(INTERIOR)
    job.set_rush(True)
    assert isinstance(job.rush_surcharge(), Decimal)
    assert str(job.rush_surcharge()) == "0.00"
    assert _prices(job) == ["0.00"] * 5


def test_a_rush_job_has_no_time_for_changes_and_keeps_its_turnaround() -> None:
    """RF-19, CA-2: 0 working days for changes, and the turnaround is still 5."""
    job = _rush(job_20240024())
    assert (job.turnaround_days(), job.revision_days()) == (5, 0)


def test_unmarking_a_rush_job_brings_back_its_prices_and_its_time_for_changes() -> None:
    """RF-13, RF-17, RF-19, RF-37, CA-3."""
    job = _rush(job_20240024())
    job.set_rush(False)
    assert job.is_rush is False
    assert job.rush_surcharge() is None
    assert _prices(job) == ["370.40", "77.78", "448.18", "224.09", "224.09"]
    assert (job.turnaround_days(), job.revision_days()) == (5, 10)


def test_marking_a_rush_job_again_is_not_an_error() -> None:
    """RF-13, ADR-0016: another tab may have marked it before."""
    job = _rush(job_20240024())
    job.set_rush(True)
    assert job.is_rush is True


def _rush_with_agreed_days(days: int) -> Job:
    job = _rush(job_20240024())
    job.set_agreed_turnaround_days(days)
    return job


def test_a_new_job_has_no_agreed_turnaround() -> None:
    """RF-38: until the designer agrees one, the turnaround of a rush job comes from its hours."""
    job = _rush(job_20240024())
    assert job.agreed_turnaround_days is None
    assert job.turnaround_days() == 5


def test_an_agreed_turnaround_replaces_the_calculated_one_of_a_rush_job() -> None:
    """RF-38: 3 days instead of the 5 of its 33,2 hours, still with no time for changes and the same total."""
    job = _rush_with_agreed_days(3)

    assert job.agreed_turnaround_days == 3
    assert (job.turnaround_days(), job.revision_days()) == (3, 0)
    assert str(job.total()) == "672.28"


@pytest.mark.parametrize("days", [1, 12, 9999])
def test_an_agreed_turnaround_may_be_shorter_or_longer_than_the_calculated_one(days: int) -> None:
    """RF-38: any whole number of days from 1 to 9999."""
    assert _rush_with_agreed_days(days).turnaround_days() == days


def test_an_agreed_turnaround_does_not_follow_the_hours_and_taking_it_off_does() -> None:
    """RF-38: at 32 hours it stays at 3 days; without it, the 4 days of those hours."""
    job = _rush_with_agreed_days(3)
    job.set_hours(job.deliverables[1], "140-110", Decimal("6.8"))
    assert (job.total_hours(), job.turnaround_days()) == (Decimal(32), 3)

    job.set_agreed_turnaround_days(None)

    assert job.agreed_turnaround_days is None
    assert job.turnaround_days() == 4


def test_a_job_that_is_no_longer_rush_uses_the_calculated_turnaround_and_keeps_the_agreed_one() -> None:
    """RF-19, RF-38: 5 days, and 10 for changes, not 3 and 6; marking it again brings back 3 and 0."""
    job = _rush_with_agreed_days(3)

    job.set_rush(False)
    assert (job.turnaround_days(), job.revision_days()) == (5, 10)
    assert job.agreed_turnaround_days == 3

    job.set_rush(True)
    assert (job.turnaround_days(), job.revision_days()) == (3, 0)


@pytest.mark.parametrize("days", [4, None, 0], ids=["put", "take off", "out of range"])
def test_a_job_that_is_not_rush_does_not_take_a_change_of_the_agreed_turnaround(days: int | None) -> None:
    """RF-38: neither a new one nor taking off the one it keeps."""
    job = _rush_with_agreed_days(3)
    job.set_rush(False)

    with pytest.raises(JobNotRushError):
        job.set_agreed_turnaround_days(days)

    assert job.agreed_turnaround_days == 3


@pytest.mark.parametrize(
    ("days", "message"),
    [(0, "1 o más"), (-1, "1 o más"), (10000, "como mucho 9999")],
)
def test_an_agreed_turnaround_out_of_range_is_rejected(days: int, message: str) -> None:
    """RF-38: the job keeps the one it had."""
    job = _rush_with_agreed_days(3)

    with pytest.raises(InvalidDaysError, match=message):
        job.set_agreed_turnaround_days(days)

    assert job.agreed_turnaround_days == 3


@pytest.mark.parametrize("is_rush", [True, False], ids=["rush", "not rush"])
@pytest.mark.parametrize("days", [4, None], ids=["put", "take off"])
def test_the_agreed_turnaround_of_a_job_with_its_pdf_cannot_be_changed(days: int | None, is_rush: bool) -> None:
    """RF-38, RF-40."""
    job = Job(
        ContractNumber(2026, 31),
        status=JobStatus.PDF_GENERATED,
        last_pdf=SOME_PDF,
        is_rush=is_rush,
        agreed_turnaround_days=3,
    )

    with pytest.raises(JobLockedError):
        job.set_agreed_turnaround_days(days)

    assert job.agreed_turnaround_days == 3


def _with_agreed_revision_days(days: int) -> Job:
    job = job_20240024()
    job.set_agreed_revision_days(days)
    return job


def test_a_new_job_has_no_agreed_revision_days() -> None:
    """RF-20: until the designer agrees them, the revision days come from the turnaround."""
    job = job_20240024()
    assert job.agreed_revision_days is None
    assert job.revision_days() == 10


def test_agreed_revision_days_replace_the_calculated_ones() -> None:
    """RF-20: 7 days instead of 10, with the same turnaround and total."""
    job = _with_agreed_revision_days(7)

    assert job.agreed_revision_days == 7
    assert (job.turnaround_days(), job.revision_days()) == (5, 7)
    assert str(job.total()) == "448.18"


@pytest.mark.parametrize("days", [1, 30, 9999])
def test_agreed_revision_days_may_be_below_the_turnaround_or_above_the_calculated_ones(days: int) -> None:
    """RF-20: any whole number of days from 1 to 9999."""
    assert _with_agreed_revision_days(days).revision_days() == days


def test_agreed_revision_days_do_not_follow_the_hours() -> None:
    """RF-20: at 32 hours the turnaround is 4 days, and the revision days stay at 7."""
    job = _with_agreed_revision_days(7)

    job.set_hours(job.deliverables[1], "140-110", Decimal("6.8"))

    assert (job.total_hours(), job.turnaround_days(), job.revision_days()) == (Decimal(32), 4, 7)


def test_taking_off_the_agreed_revision_days_brings_back_the_calculated_ones() -> None:
    """RF-20: the 8 days of 32 hours."""
    job = _with_agreed_revision_days(7)
    job.set_hours(job.deliverables[1], "140-110", Decimal("6.8"))

    job.set_agreed_revision_days(None)

    assert job.agreed_revision_days is None
    assert job.revision_days() == 8


def test_a_rush_job_has_no_revision_days_and_keeps_the_agreed_ones() -> None:
    """RF-19, RF-20: 0 while it is rush, and 7 again when it is unmarked."""
    job = _with_agreed_revision_days(7)

    job.set_rush(True)
    assert job.revision_days() == 0
    assert job.agreed_revision_days == 7

    job.set_rush(False)
    assert job.revision_days() == 7


@pytest.mark.parametrize("days", [4, None, 0], ids=["put", "take off", "out of range"])
def test_a_rush_job_does_not_take_a_change_of_the_agreed_revision_days(days: int | None) -> None:
    """RF-20: neither new ones nor taking off the ones it keeps."""
    job = _with_agreed_revision_days(7)
    job.set_rush(True)

    with pytest.raises(JobRushError):
        job.set_agreed_revision_days(days)

    assert job.agreed_revision_days == 7


@pytest.mark.parametrize(
    ("days", "message"),
    [(0, "1 o más"), (-1, "1 o más"), (10000, "como mucho 9999")],
)
def test_agreed_revision_days_out_of_range_are_rejected(days: int, message: str) -> None:
    """RF-20: the job keeps the ones it had."""
    job = _with_agreed_revision_days(7)

    with pytest.raises(InvalidDaysError, match=message):
        job.set_agreed_revision_days(days)

    assert job.agreed_revision_days == 7


@pytest.mark.parametrize("is_rush", [True, False], ids=["rush", "not rush"])
@pytest.mark.parametrize("days", [4, None], ids=["put", "take off"])
def test_the_agreed_revision_days_of_a_job_with_its_pdf_cannot_be_changed(days: int | None, is_rush: bool) -> None:
    """RF-20, RF-40."""
    job = Job(
        ContractNumber(2026, 31),
        status=JobStatus.PDF_GENERATED,
        last_pdf=SOME_PDF,
        is_rush=is_rush,
        agreed_revision_days=7,
    )

    with pytest.raises(JobLockedError):
        job.set_agreed_revision_days(days)

    assert job.agreed_revision_days == 7


def test_a_rush_job_keeps_its_mark_with_its_pdf_and_back_in_preparation() -> None:
    """RF-13, RF-40, CA-14, CA-16: with "PDF generado" it cannot be unmarked; back "en preparación" it is still rush and
    it can."""
    job = _rush(job_20240024())
    job.mark_pdf_generated(SOME_PDF)
    with pytest.raises(JobLockedError):
        job.set_rush(False)
    assert job.is_rush is True

    job.reopen()

    assert job.is_rush is True
    job.set_rush(False)
    assert job.is_rush is False


PDF = GeneratedPdf(date(2027, 2, 1), "20260025 - Interiorismos García.pdf")
NEWER_PDF = GeneratedPdf(date(2027, 3, 8), "20260025 - Interiorismos García e Hijos.pdf")


def test_marking_a_job_locks_it_with_the_date_and_the_name_of_its_pdf() -> None:
    """RF-5, RF-40: the job is "PDF generado" with the date and the file name of that PDF."""
    job = Job(ContractNumber(2026, 25))
    assert not job.is_locked

    job.mark_pdf_generated(PDF)

    assert job.is_locked
    assert job.status is JobStatus.PDF_GENERATED
    assert job.last_pdf == PDF
    assert job.last_pdf_date == date(2027, 2, 1)


def test_a_locked_job_cannot_be_marked_again() -> None:
    """RF-40: a PDF cannot be generated again over a job that already has one."""
    job = Job(ContractNumber(2026, 25))
    job.mark_pdf_generated(PDF)

    with pytest.raises(JobLockedError):
        job.mark_pdf_generated(NEWER_PDF)

    assert job.last_pdf == PDF


@pytest.mark.parametrize("previous", [None, PDF])
def test_undoing_a_generated_pdf_leaves_the_job_as_it_was(previous: GeneratedPdf | None) -> None:
    """RF-40: if the job cannot be saved, it is "en preparación" again with the last PDF it had, or none."""
    job = Job(ContractNumber(2026, 25), last_pdf=previous)
    job.mark_pdf_generated(NEWER_PDF)

    job.undo_pdf_generated(previous)

    assert not job.is_locked
    assert job.status is JobStatus.DRAFT
    assert job.last_pdf == previous


def test_the_lock_message_does_not_ask_to_put_the_job_back_in_preparation() -> None:
    """RF-40: that cannot be done yet, so the message only says why the job does not change."""
    with pytest.raises(JobLockedError) as error:
        _locked_job().set_client_name("Otro")

    assert str(error.value) == "El encargo 20260025 tiene el PDF generado y no se puede cambiar."


CONTRACT_DATE = date(2027, 2, 1)
FREE_WORK = WorkOrder("150-100", "Reunión", Decimal("0.00"), 20)


def _complete_job(
    client_name: str = "Interiorismos García",
    project_name: str = "Reforma para baño estrecho",
    start_date: date | None = date(2027, 2, 5),
    deliverables: int = 3,
    documents: int = 2,
) -> Job:
    """A job with everything its contract needs, unless told otherwise; each deliverable with hours."""
    job = Job(ContractNumber(2026, 31), client_name, project_name, start_date=start_date)
    for _ in range(deliverables):
        job.set_hours(job.add_deliverable(INTERIOR), CREATIVE_DIRECTION.code, Decimal(1))
    for document_type in (PLAN, ELEVATION)[:documents]:
        job.add_required_document(document_type)
    return job


def test_a_complete_job_has_nothing_against_its_contract() -> None:
    """RF-22: with client, project, start date, deliverables with hours and documentation, it can be generated."""
    assert _complete_job().contract_obstacles(CONTRACT_DATE) == ()


@pytest.mark.parametrize(
    ("job", "reason"),
    [
        (_complete_job(client_name=" "), ObstacleReason.MISSING_CLIENT),
        (_complete_job(project_name=""), ObstacleReason.MISSING_PROJECT),
        (_complete_job(start_date=None), ObstacleReason.MISSING_START_DATE),
        (_complete_job(deliverables=0), ObstacleReason.MISSING_DELIVERABLES),
        (_complete_job(documents=0), ObstacleReason.MISSING_DOCUMENTS),
    ],
    ids=["client", "project", "start date", "deliverables", "documentation"],
)
def test_each_thing_a_job_lacks_is_said(job: Job, reason: ObstacleReason) -> None:
    """RF-22: only what is missing is named."""
    assert job.contract_obstacles(CONTRACT_DATE) == (ContractObstacle(reason),)


def test_a_deliverable_without_hours_is_said_with_the_deliverable() -> None:
    """RF-22: the obstacle carries the deliverable, so that it can be named."""
    job = _complete_job()
    second = job.deliverables[1]
    job.set_hours(second, CREATIVE_DIRECTION.code, Decimal(0))

    assert job.contract_obstacles(CONTRACT_DATE) == (ContractObstacle(ObstacleReason.MISSING_HOURS, second),)


def test_a_deliverable_without_work_orders_has_no_hours() -> None:
    """RF-22: work orders at 0 hours and no work orders at all are both a deliverable without hours."""
    job = _complete_job()
    first, _, third = job.deliverables
    job.set_hours(first, CREATIVE_DIRECTION.code, Decimal(0))
    job.remove_work_order(third, CREATIVE_DIRECTION.code)

    assert job.contract_obstacles(CONTRACT_DATE) == (
        ContractObstacle(ObstacleReason.MISSING_HOURS, first),
        ContractObstacle(ObstacleReason.MISSING_HOURS, third),
    )


def test_hours_of_a_free_work_order_are_hours() -> None:
    """RF-22, RF-21: hours at 0,00 €/h count."""
    job = _complete_job(deliverables=1)
    [deliverable] = job.deliverables
    job.remove_work_order(deliverable, CREATIVE_DIRECTION.code)
    job.add_work_order(deliverable, FREE_WORK)
    job.set_hours(deliverable, FREE_WORK.code, Decimal(2))

    assert job.contract_obstacles(CONTRACT_DATE) == ()


@pytest.mark.parametrize(
    ("start_date", "expected"),
    [
        (date(2027, 1, 31), (ContractObstacle(ObstacleReason.START_DATE_BEFORE_CONTRACT),)),
        (date(2027, 2, 1), ()),
    ],
)
def test_the_start_date_is_not_before_that_of_the_contract(
    start_date: date, expected: tuple[ContractObstacle, ...]
) -> None:
    """RF-22: the same day is accepted."""
    assert _complete_job(start_date=start_date).contract_obstacles(CONTRACT_DATE) == expected


def test_everything_missing_is_said_at_once_in_the_order_of_the_page() -> None:
    """RF-22: client, project, date, deliverables and documentation."""
    job = _complete_job(client_name="", project_name="", start_date=date(2027, 1, 31), documents=0)
    second = job.deliverables[1]
    job.set_hours(second, CREATIVE_DIRECTION.code, Decimal(0))

    assert job.contract_obstacles(CONTRACT_DATE) == (
        ContractObstacle(ObstacleReason.MISSING_CLIENT),
        ContractObstacle(ObstacleReason.MISSING_PROJECT),
        ContractObstacle(ObstacleReason.START_DATE_BEFORE_CONTRACT),
        ContractObstacle(ObstacleReason.MISSING_HOURS, second),
        ContractObstacle(ObstacleReason.MISSING_DOCUMENTS),
    )


def _rates(job: Job, code: str) -> list[Decimal]:
    return [
        line.work_order.rate
        for deliverable in job.deliverables
        for line in deliverable.estimate_lines
        if line.work_order.code == code
    ]


def test_setting_a_rate_changes_it_in_every_deliverable_and_keeps_hours_and_order() -> None:
    """RF-16, RF-35, RF-39: the agreed rate is of the job, so all its deliverables take it; nothing else of the work
    order, not even its place among the others, changes, nor do the hours."""
    job = Job(ContractNumber(2026, 31))
    first, second = job.add_deliverable(FULL), job.add_deliverable(FULL)
    job.set_hours(first, "140-100", Decimal("1"))
    job.set_hours(second, "140-100", Decimal("0.5"))
    job.set_hours(second, "140-110", Decimal("8"))
    before = [each.estimate_lines for each in job.deliverables]

    # Not the first of the deliverable, so that losing its place would move it.
    job.set_rate("140-110", Decimal("30"))

    assert [each.estimate_lines for each in job.deliverables] == [
        tuple(
            replace(line, work_order=replace(line.work_order, rate=Decimal("30")))
            if line.work_order.code == "140-110"
            else line
            for line in lines
        )
        for lines in before
    ]
    assert str(job.subtotal()) == "273.00"


def test_a_rate_of_zero_is_accepted() -> None:
    """RF-16, RF-18: a work order can be given away; its amount is 0,00 € and its hours still count."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(INTERIOR)
    job.set_hours(added, "140-100", Decimal("8"))
    days = job.turnaround_days()

    job.set_rate("140-100", Decimal("0"))

    assert str(added.amount()) == "0.00"
    assert (job.total_hours(), job.turnaround_days()) == (Decimal("8"), days)


def test_setting_a_rate_does_not_change_another_job() -> None:
    """RF-16, RF-39: what a job keeps is its own."""
    job, other = Job(ContractNumber(2026, 31)), Job(ContractNumber(2026, 32))
    job.add_deliverable(INTERIOR)
    other.add_deliverable(INTERIOR)

    job.set_rate("140-100", Decimal("30"))

    assert _rates(other, "140-100") == [Decimal("22.00")]


def test_what_comes_in_later_takes_the_agreed_rate() -> None:
    """RF-16, RF-39: a new deliverable, and a work order added back to one, take the agreed rate and not the one of the
    catalog."""
    job = Job(ContractNumber(2026, 31))
    first = job.add_deliverable(INTERIOR)
    job.add_deliverable(INTERIOR)
    job.set_rate("140-100", Decimal("30"))
    job.remove_work_order(first, "140-100")

    job.add_work_order(first, CREATIVE_DIRECTION)
    job.add_deliverable(INTERIOR)

    assert _rates(job, "140-100") == [Decimal("30")] * 3


def test_an_agreed_rate_is_forgotten_when_no_deliverable_has_the_work_order() -> None:
    """RF-16, RF-39: once the work order leaves the whole job, it comes back with the rate of the catalog."""
    job = Job(ContractNumber(2026, 31))
    added = job.add_deliverable(INTERIOR)
    job.set_rate("140-100", Decimal("30"))
    job.remove_deliverable(added)

    job.add_deliverable(INTERIOR)

    assert _rates(job, "140-100") == [Decimal("22.00")]


@pytest.mark.parametrize("rate", ["-1", "22.505", "NaN"])
def test_a_rate_that_is_not_valid_does_not_change_the_work_order(rate: str) -> None:
    """RF-16, ADR-0012: a rate is not negative and has 2 decimals at most."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(INTERIOR)

    with pytest.raises(InvalidQuantityError):
        job.set_rate("140-100", Decimal(rate))

    assert _rates(job, "140-100") == [Decimal("22.00")]


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_a_rate_that_only_fits_while_the_job_is_not_rush_changes_nothing(is_rush: bool) -> None:
    """RF-16, RF-37, RNF-3: 7 hours at 10^25 €/h have a total without the rush surcharge but not with it, so the rate is
    rejected in all the deliverables, marked or not."""
    job = Job(ContractNumber(2026, 31), is_rush=is_rush)
    job.set_hours(job.add_deliverable(AT_ONE_EURO), "140-100", Decimal(7))
    job.add_deliverable(AT_ONE_EURO)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        job.set_rate("140-100", Decimal("1" + "0" * 25))

    assert _rates(job, "140-100") == [Decimal("1.00"), Decimal("1.00")]
    assert str(job.subtotal()) == "7.00"


def test_the_rate_of_a_job_with_generated_pdf_cannot_be_set() -> None:
    """RF-16, RF-40: a locked job stays as it went out."""
    job = _locked_job()

    with pytest.raises(JobLockedError):
        job.set_rate("140-100", Decimal("30"))

    assert _rates(job, "140-100") == [Decimal("22.00")]


def test_setting_the_rate_of_a_work_order_the_job_does_not_have_is_an_error() -> None:
    """RF-16: only a work order of one of its deliverables has a rate to agree."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(INTERIOR)

    with pytest.raises(UnknownWorkOrderError, match="140-110"):
        job.set_rate("140-110", Decimal("30"))


@pytest.mark.parametrize(("agreed", "obstacles"), [(4, 1), (5, 0), (6, 0)])
def test_fewer_revision_days_than_the_turnaround_keep_the_contract_from_being_generated(
    agreed: int, obstacles: int
) -> None:
    """RF-22, RF-20: CA-12 of E6-H2, the reference job takes 5 days: 4 are too few and the same are enough."""
    job = reference_job()
    job.set_agreed_revision_days(agreed)

    expected = (ContractObstacle(ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND),) * obstacles
    assert job.contract_obstacles(CONTRACT_DATE) == expected


def test_revision_days_agreed_before_the_hours_grew_are_compared_with_the_new_turnaround() -> None:
    """RF-22, RF-20: CA-13 of E6-H2."""
    job = reference_job()
    job.set_agreed_revision_days(7)

    job.set_hours(job.deliverables[1], "140-110", Decimal(32))

    assert (job.turnaround_days(), job.revision_days()) == (8, 7)
    assert job.contract_obstacles(CONTRACT_DATE) == (ContractObstacle(ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND),)


def test_the_agreed_revision_days_of_a_rush_job_are_not_checked() -> None:
    """RF-22, RF-20, RF-19: CA-14 of E6-H2."""
    job = reference_job()
    job.set_agreed_revision_days(4)

    job.set_rush(True)

    assert job.contract_obstacles(CONTRACT_DATE) == ()


def test_too_few_revision_days_are_said_after_the_documentation() -> None:
    """RF-22: in the order of the page, where the deadlines go after the documentation."""
    job = _complete_job(documents=0)
    job.set_hours(job.deliverables[0], CREATIVE_DIRECTION.code, Decimal(32))
    job.set_agreed_revision_days(1)

    assert job.contract_obstacles(CONTRACT_DATE) == (
        ContractObstacle(ObstacleReason.MISSING_DOCUMENTS),
        ContractObstacle(ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND),
    )
