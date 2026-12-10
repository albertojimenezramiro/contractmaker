"""The minimal job and its lock while it has a generated PDF (ADR-0014)."""

from collections.abc import Callable

import pytest

from contractmaker.domain.job import Job, JobLockedError, JobStatus


def _locked_job() -> Job:
    job = Job(20260025, client_name="Interiorismos García", project_name="Baño")
    job.mark_pdf_generated()
    return job


def test_new_job_is_a_draft() -> None:
    """RF-40: a new job is "en preparación"."""
    job = Job(20260025)
    assert (job.contract_number, job.client_name, job.project_name) == (20260025, "", "")
    assert job.status is JobStatus.DRAFT


def test_draft_job_accepts_changes() -> None:
    """RF-40: while "en preparación", the client and the project can be changed."""
    job = Job(20260025)
    job.set_client_name("Interiorismos García")
    job.set_project_name("Baño")
    assert (job.client_name, job.project_name) == ("Interiorismos García", "Baño")


@pytest.mark.parametrize(
    "change",
    [lambda job: job.set_client_name("Otro"), lambda job: job.set_project_name("Otro")],
    ids=["client", "project"],
)
def test_job_with_generated_pdf_rejects_changes(change: Callable[[Job], None]) -> None:
    """RF-40: with "PDF generado" any change is an error and nothing changes."""
    job = _locked_job()
    with pytest.raises(JobLockedError, match="20260025"):
        change(job)
    assert (job.client_name, job.project_name) == ("Interiorismos García", "Baño")
    assert job.status is JobStatus.PDF_GENERATED


@pytest.mark.parametrize("attribute", ["contract_number", "client_name", "project_name", "status"])
def test_job_attributes_cannot_be_assigned_around_the_lock(attribute: str) -> None:
    """RF-40: the lock holds wherever the order comes from, so there is no direct assignment."""
    with pytest.raises(AttributeError):
        setattr(_locked_job(), attribute, None)


def test_reopened_job_accepts_changes_again() -> None:
    """RF-40: after going back to "en preparación", the change is accepted."""
    job = _locked_job()
    job.reopen()
    job.set_client_name("Óscar Armendía Pérez")
    assert job.client_name == "Óscar Armendía Pérez"
    assert job.status is JobStatus.DRAFT
