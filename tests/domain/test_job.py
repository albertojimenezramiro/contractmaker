"""The minimal job and its lock while it has a generated PDF (ADR-0016)."""

from collections.abc import Callable
from datetime import date

import pytest

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobLockedError, JobStatus


def _locked_job() -> Job:
    job = Job(
        ContractNumber(2026, 25), client_name="Interiorismos García", project_name="Baño", start_date=date(2027, 2, 5)
    )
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
    ],
    ids=["client", "project", "start_date"],
)
def test_job_with_generated_pdf_rejects_changes(change: Callable[[Job], None]) -> None:
    """RF-40: with "PDF generado" any change is an error and nothing changes."""
    job = _locked_job()
    with pytest.raises(JobLockedError, match="20260025"):
        change(job)
    assert (job.client_name, job.project_name, job.start_date) == ("Interiorismos García", "Baño", date(2027, 2, 5))
    assert job.status is JobStatus.PDF_GENERATED


@pytest.mark.parametrize("attribute", ["contract_number", "client_name", "project_name", "start_date", "status"])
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
