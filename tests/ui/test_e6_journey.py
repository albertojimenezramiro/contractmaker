"""The journey that ends epic E6, from the home page to the jobs on disk: a rate is lowered in one job and the revision
days are agreed for it, and then it is marked and unmarked as rush."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.job_deadlines import JobDeadlines
from tests.reference_jobs import job_20240024
from tests.ui.conftest import set_clock
from tests.ui.estimate_steps import (
    add_deliverable,
    add_work_order,
    press_rush_mark,
    rates_of,
    rows,
    texts,
    total,
    write_hours,
    write_rate,
)

INTERIOR = "Perspectiva peatonal interior"
REVISION_DAYS_LABEL = "Plazo de cambios acordado (días laborables)"
TODAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)


def _deadlines(user: User) -> list[str]:
    """Total of hours, turnaround and time for revisions."""
    [block] = user.find(JobDeadlines).elements
    return texts(block)[2:7:2]


def _create_job(user: User, client: str) -> None:
    """From the home page to a new job."""
    [field] = user.find(kind=ui.input, content="Cliente").elements
    field.value = client
    user.find(kind=ui.button, content="Crear encargo").click()


def _stored(data_dir: Path) -> dict[str, Job]:
    """What a tool started again would read: a new repository on the same directory. By client."""
    repository = SqliteJobRepository(data_dir)
    jobs = {job.client_name: job for job in repository.list_jobs()}
    repository.close()
    return jobs


def _rates(job: Job, code: str) -> list[Decimal]:
    return [
        line.work_order.rate
        for deliverable in job.deliverables
        for line in deliverable.estimate_lines
        if line.work_order.code == code
    ]


def _state(job: Job) -> tuple[object, ...]:
    return (_rates(job, "140-100"), job.total(), job.is_rush, job.agreed_revision_days, job.revision_days())


async def test_the_designer_adjusts_a_job_to_what_was_negotiated(
    user: User, data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """N-FUN-3, RF-16, RF-20: the end of E6. The rate of a work order is lowered in a job, and all its deliverables are
    calculated again without any other job changing; its revision days are agreed at 7, are 0 while it is rush and 7
    again once it is not."""
    set_clock(monkeypatch, TODAY)
    await user.open("/")
    _create_job(user, "Otro cliente")
    await user.should_see("← Encargos")
    add_deliverable(user, INTERIOR)
    write_hours(user, 0, "140-100", Decimal(10))
    other = _state(_stored(data_dir)["Otro cliente"])

    await user.open("/")
    _create_job(user, "Interiorismos García")
    await user.should_see("← Encargos")
    for position, deliverable in enumerate(job_20240024().deliverables):
        add_deliverable(user, INTERIOR)
        for line in deliverable.estimate_lines:
            code = line.work_order.code
            if code not in rows(user, position):
                add_work_order(user, position, code)
            write_hours(user, position, code, line.hours)
    assert (rates_of(user, "140-100"), total(user)) == (["22,00 €/h"] * 3, "448,18 €")

    write_rate(user, 0, "140-100", "20")

    assert (rates_of(user, "140-100"), total(user)) == (["20,00 €/h"] * 3, "444,07 €")
    assert _state(_stored(data_dir)["Otro cliente"]) == other
    assert _deadlines(user) == ["33,2 horas", "5 días laborables", "10 días laborables"]

    [field] = user.find(kind=ui.input, content=REVISION_DAYS_LABEL).elements
    field.value = "7"
    UserInteraction(user, {field}, None).trigger("blur")

    assert _deadlines(user) == ["33,2 horas", "5 días laborables", "7 días laborables"]

    press_rush_mark(user)

    assert _deadlines(user) == ["33,2 horas", "5 días laborables", "0 días laborables"]

    press_rush_mark(user)

    assert _deadlines(user) == ["33,2 horas", "5 días laborables", "7 días laborables"]
    assert total(user) == "444,07 €"
    stored = _stored(data_dir)
    assert _state(stored["Interiorismos García"]) == ([Decimal("20.00")] * 3, Decimal("444.07"), False, 7, 7)
    assert _state(stored["Otro cliente"]) == other
