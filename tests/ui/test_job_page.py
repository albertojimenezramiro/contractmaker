"""The page of a job: its data, and the way back to the list."""

from datetime import date
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.base import EmptyState

FIELDS = ("Cliente", "Proyecto", "Fecha de comienzo")


def _store(data_dir: Path, *jobs: Job) -> None:
    repository = SqliteJobRepository(data_dir)
    for job in jobs:
        repository.add(job)
    repository.close()


def _field(user: User, label: str) -> ui.input:
    [field] = user.find(kind=ui.input, content=label).elements
    return field


async def test_the_page_of_a_job_shows_its_number_its_data_and_its_status(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: CA-1, the number, the client, the project and the start date empty, and "en preparación"."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))

    await user.open("/encargo/20260031")

    await user.should_see("Encargo 20260031")
    await user.should_see("en preparación")
    await user.should_see("← Encargos")
    assert [_field(user, label).value for label in FIELDS] == ["Interiorismos García", "", ""]


async def test_the_page_of_a_job_shows_its_project_and_its_start_date(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: the stored project is shown, and the start date written "dd/mm/aaaa"."""
    _store(
        data_dir,
        Job(ContractNumber(2026, 31), project_name="Reforma para baño estrecho", start_date=date(2027, 2, 5)),
    )

    await user.open("/encargo/20260031")

    assert [_field(user, label).value for label in FIELDS] == ["", "Reforma para baño estrecho", "05/02/2027"]


async def test_the_data_of_a_job_are_read_only(user: User, data_dir: Path) -> None:
    """RF-7: no field takes a change that would not be kept, and the calendar, which would write one, is not there."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    assert [_field(user, label).props.get("readonly") for label in FIELDS] == [True, True, True]
    await user.should_not_see(kind=ui.date)


async def test_the_contract_number_is_text_and_is_in_no_field(user: User, data_dir: Path) -> None:
    """RF-7, RF-2: CA-8, the number is in the title of the page and there is no field to change it."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))
    await user.open("/encargo/20260031")

    await user.should_see("Encargo 20260031")
    fields = user.find(kind=ui.input).elements
    assert len(fields) == 3
    assert not [field for field in fields if "20260031" in field.value]


@pytest.mark.parametrize("number", ["20269999", "abc", "31", "2026_0031", "020260031", "+20260031"])
async def test_a_number_that_does_not_exist_says_so_with_the_way_back(user: User, data_dir: Path, number: str) -> None:
    """RF-7, RNF-10: a number with no job, a text, a number that is not a contract number and one written otherwise
    than its 8 digits say in Spanish that the job does not exist, with no fields and with the link to the list."""
    _store(data_dir, Job(ContractNumber(2026, 31), "Interiorismos García"))

    await user.open(f"/encargo/{number}")

    await user.should_see(f"No existe el encargo {number}.")
    assert len(user.find(EmptyState).elements) == 1
    await user.should_not_see(kind=ui.input)
    user.find("← Encargos").trigger("click")
    await user.should_see("Preparación de ofertas y contratos")


async def test_the_way_back_of_a_job_goes_to_the_list(user: User, data_dir: Path) -> None:
    """RF-7: "← Encargos" shows the list of jobs."""
    _store(data_dir, Job(ContractNumber(2026, 31)))
    await user.open("/encargo/20260031")

    user.find("← Encargos").trigger("click")

    await user.should_see("Preparación de ofertas y contratos")


async def test_the_page_of_a_job_with_a_pdf_says_so(user: User, data_dir: Path) -> None:
    """RF-7, RNF-10: the status shown is that of the job."""
    generated = Job(ContractNumber(2026, 31))
    generated.mark_pdf_generated()
    _store(data_dir, generated)

    await user.open("/encargo/20260031")

    await user.should_see("PDF generado")
    await user.should_not_see("en preparación")
