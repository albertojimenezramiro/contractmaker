"""Saving a job from its page, and telling what depends on the job that it may have changed."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobLockedError, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.ui.job_saver import JobSaver
from tests.reference_jobs import DESIGNER


class _Repository(InMemoryJobRepository):
    """Counts the saves and, while `refusing`, lets none go well."""

    def __init__(self) -> None:
        super().__init__()
        self.saves = 0
        self.refusing = False

    def save(self, job: Job) -> None:
        if self.refusing:
            raise JobNotSavedError
        self.saves += 1
        super().save(job)


async def _saver(user: User) -> tuple[JobSaver, _Repository, list[str]]:
    """A saver on its own page, where it is saved, and what its two callbacks have been called, in order."""
    repository = _Repository()
    job = Job(ContractNumber(2026, 31))
    repository.add(job)
    open_jobs = OpenJobs(repository, lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path("unused")), DESIGNER)
    savers: list[JobSaver] = []
    calls: list[str] = []

    @ui.page("/job-saver-check")
    def page() -> None:
        saver = JobSaver(open_jobs, job)
        saver.on_save(lambda: calls.append("first"))
        saver.on_save(lambda: calls.append("second"))
        savers.append(saver)

    await user.open("/job-saver-check")
    return savers[0], repository, calls


async def test_a_save_tells_after_saving(user: User) -> None:
    """RF-17, RNF-7, E2-H3.T3 AR-3: what the page calculates is told after each save, so that a failure while showing it
    cannot leave the change unsaved."""
    saver, repository, calls = await _saver(user)
    saves_when_told: list[int] = []
    saver.on_save(lambda: saves_when_told.append(repository.saves))

    saver.save()

    assert (saves_when_told, calls) == ([1], ["first", "second"])


async def test_a_save_that_fails_tells_too(user: User) -> None:
    """RF-17, RNF-7: the change is in the job although it is not on disk, and what is calculated has to show it."""
    saver, repository, calls = await _saver(user)
    repository.refusing = True

    saver.save()

    assert (repository.saves, calls) == (0, ["first", "second"])


async def test_a_retry_with_nothing_to_save_tells_without_saving(user: User) -> None:
    """RF-17, RNF-7: on leaving a field unchanged the page may show what another tab confirmed, so it is told too."""
    saver, repository, calls = await _saver(user)

    saver.retry()

    assert (repository.saves, calls) == (0, ["first", "second"])


async def test_a_retry_after_a_failed_save_saves_and_tells_once(user: User) -> None:
    """RNF-7: the retry that saves tells once, not once for saving and again for retrying."""
    saver, repository, calls = await _saver(user)
    repository.refusing = True
    saver.save()
    repository.refusing = False
    calls.clear()

    saver.retry()

    assert (repository.saves, calls) == (1, ["first", "second"])


async def test_without_a_page_to_draw_again_a_locked_job_is_not_hidden(user: User) -> None:
    """RF-40: a saver that cannot show the job as it has been left does not swallow that it refuses a change."""
    saver, _, _ = await _saver(user)

    with pytest.raises(JobLockedError), saver.unless_locked():
        raise JobLockedError
