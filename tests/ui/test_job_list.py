"""Creating jobs and listing them on the home page."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository


def _first_number_of_this_year() -> int:
    return datetime.now(ZoneInfo("Europe/Madrid")).year * 10_000 + 25


def _rows(user: User) -> list[tuple[int, str, str]]:
    [table] = user.find(ui.table).elements
    return [(row["contract_number"], row["client"], row["status"]) for row in table.rows]


def _create(user: User, client_name: str) -> None:
    user.find(ui.input).type(client_name)
    user.find("Crear encargo").click()


def _store(data_dir: Path, *jobs: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    for job in jobs:
        repository.add(job)
    repository.close()


async def test_created_job_appears_in_the_list_without_reloading(user: User, data_dir: Path) -> None:
    """RF-1, RF-2, RF-5: a new job shows its number, its client and "en preparación", and is saved."""
    await user.open("/")
    assert _rows(user) == []

    _create(user, "Interiorismos García")

    number = _first_number_of_this_year()
    assert _rows(user) == [(number, "Interiorismos García", "en preparación")]
    repository = SqliteJobRepository(data_dir)
    assert repository.get(number).client_name == "Interiorismos García"
    repository.close()


async def test_the_client_field_is_empty_after_creating(user: User) -> None:
    """RF-1: the next job does not take the previous client by accident."""
    await user.open("/")

    _create(user, "Interiorismos García")
    user.find("Crear encargo").click()

    assert [client for _, client, _ in _rows(user)] == ["", "Interiorismos García"]


async def test_job_can_be_created_without_a_client(user: User) -> None:
    """RF-1: the client may be left empty."""
    await user.open("/")

    user.find("Crear encargo").click()

    assert _rows(user) == [(_first_number_of_this_year(), "", "en preparación")]


async def test_jobs_are_listed_from_the_highest_number_with_their_status(user: User, data_dir: Path) -> None:
    """RF-5, RNF-10: the stored jobs are shown in descending order with their status in Spanish."""
    sent = Job(20260026, client_name="Óscar Armendía Pérez")
    sent.mark_pdf_generated()
    _store(data_dir, Job(20260025, client_name="Interiorismos García"), Job(20260027), sent)

    await user.open("/")

    assert _rows(user) == [
        (20260027, "", "en preparación"),
        (20260026, "Óscar Armendía Pérez", "PDF generado"),
        (20260025, "Interiorismos García", "en preparación"),
    ]
    [table] = user.find(ui.table).elements
    assert [column["label"] for column in table.columns] == ["Número", "Cliente", "Estado"]


async def test_two_users_get_different_consecutive_numbers(
    user: User, create_user: Callable[[], User], data_dir: Path
) -> None:
    """RF-2, RNF-7: two tabs creating one job each do not repeat the number, and both jobs are listed (CA-11)."""
    existing = _first_number_of_this_year() - 25 + 40
    _store(data_dir, Job(existing, client_name="Interiorismos García"))
    other = create_user()
    other.http_client.base_url = "http://localhost"
    await user.open("/")
    await other.open("/")

    _create(user, "Primera pestaña")
    _create(other, "Segunda pestaña")

    expected = [
        (existing + 2, "Segunda pestaña", "en preparación"),
        (existing + 1, "Primera pestaña", "en preparación"),
        (existing, "Interiorismos García", "en preparación"),
    ]
    assert _rows(other) == expected
    await user.open("/")
    assert _rows(user) == expected
