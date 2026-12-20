"""The minimal job and its lock while it has a generated PDF (ADR-0016)."""

from collections.abc import Callable
from datetime import date

import pytest

from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import (
    NOTE_MAX_LENGTH,
    Deliverable,
    Job,
    JobLockedError,
    JobStatus,
    NoteTooLongError,
    UnknownDeliverableError,
)

INTERIOR = DeliverableType(
    "Perspectiva peatonal interior",
    "Perspectiva peatonal interior a una resolución de 2160 px de alto",
    ("140-100",),
)
EXTERIOR = DeliverableType(
    "Perspectiva peatonal exterior", "Perspectiva peatonal exterior a una resolución de 2160 px de alto", ("140-100",)
)


def _locked_job() -> Job:
    job = Job(
        ContractNumber(2026, 25), client_name="Interiorismos García", project_name="Baño", start_date=date(2027, 2, 5)
    )
    job.set_deliverable_note(job.add_deliverable(INTERIOR), "Vista de zona de baño")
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
    ],
    ids=["client", "project", "start_date", "add deliverable", "remove deliverable", "note"],
)
def test_job_with_generated_pdf_rejects_changes(change: Callable[[Job], None]) -> None:
    """RF-40: with "PDF generado" any change is an error and nothing changes."""
    job = _locked_job()
    deliverables = job.deliverables
    with pytest.raises(JobLockedError, match="20260025"):
        change(job)
    assert (job.client_name, job.project_name, job.start_date) == ("Interiorismos García", "Baño", date(2027, 2, 5))
    assert job.deliverables == deliverables
    assert [each.note for each in deliverables] == ["Vista de zona de baño"]
    assert job.status is JobStatus.PDF_GENERATED


@pytest.mark.parametrize(
    "attribute", ["contract_number", "client_name", "project_name", "start_date", "status", "deliverables"]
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
