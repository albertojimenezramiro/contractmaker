"""Choosing the documentation of a job with a checkbox for each kind, with its whole description in sight."""

from datetime import UTC, datetime
from pathlib import Path

from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import RequiredDocumentType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, RequiredDocument
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.required_document_list import RequiredDocumentList
from tests.reference_jobs import DESIGNER

NO_REQUIRED_DOCUMENTS = "Este encargo aún no pide documentación. Marca la que debe aportar el cliente."
# Neither in alphabetical order nor in the reverse one.
PLAN = RequiredDocumentType("Plano de planta a escala conocida, con todos los elementos constructivos del espacio.", 1)
ELEVATION = RequiredDocumentType("Alzado a escala conocida, con todos los elementos constructivos del espacio.", 2)
OPENINGS = RequiredDocumentType("Esquemas acotados de puertas y ventanas.", 3)
TYPES = (PLAN, ELEVATION, OPENINGS)


class _CountingRepository(InMemoryJobRepository):
    def __init__(self) -> None:
        super().__init__()
        self.saves = 0

    def save(self, job: Job) -> None:
        self.saves += 1
        super().save(job)


def _job(*documents: RequiredDocument) -> Job:
    return Job(ContractNumber(2026, 31), required_documents=documents)


def _asking_for(*document_types: RequiredDocumentType) -> Job:
    return _job(*(RequiredDocument(each.description, each.position) for each in document_types))


async def _open_list(user: User, job: Job, types: tuple[RequiredDocumentType, ...] = TYPES) -> _CountingRepository:
    """The list of the job on its own page. Returns where the job is saved."""
    repository = _CountingRepository()
    repository.add(job)
    open_jobs = OpenJobs(repository, lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path("unused")), DESIGNER)

    @ui.page("/required-document-list-check")
    def page() -> None:
        RequiredDocumentList(job, types, JobSaver(open_jobs, job))

    await user.open("/required-document-list-check")
    return repository


def _checkboxes(user: User) -> list[ui.checkbox]:
    [shown] = user.find(RequiredDocumentList).elements
    return [each for each in shown.descendants() if isinstance(each, ui.checkbox)]


def _shown(user: User) -> list[tuple[str, bool]]:
    """The description of each checkbox and whether it is checked, from top to bottom."""
    return [(box.text, box.value) for box in _checkboxes(user)]


def _press(user: User, description: str) -> None:
    [box] = [each for each in _checkboxes(user) if each.text == description]
    UserInteraction(user, {box}, None).click()


def _stored(repository: _CountingRepository) -> list[str]:
    return [each.description for each in repository.get(ContractNumber(2026, 31)).required_documents]


async def test_there_is_a_checkbox_for_each_kind_with_its_whole_description(user: User) -> None:
    """RF-12, RNF-2: in the order of the catalog, the description whole as its label, under the title of the section."""
    await _open_list(user, _job())

    await user.should_see("Documentación requerida")
    assert _shown(user) == [(each.description, False) for each in TYPES]


async def test_the_documents_the_job_asks_for_are_checked(user: User) -> None:
    """RF-12: each kind the job asks for is checked and the others are not; nothing is saved by showing them."""
    repository = await _open_list(user, _asking_for(PLAN, OPENINGS))

    assert _shown(user) == [(PLAN.description, True), (ELEVATION.description, False), (OPENINGS.description, True)]
    await user.should_not_see(NO_REQUIRED_DOCUMENTS)
    assert repository.saves == 0


async def test_a_job_without_documentation_says_so_until_one_is_checked(user: User) -> None:
    """RF-12, RNF-2: what is missing and what to do, above the checkboxes; again when the last one is unchecked."""
    await _open_list(user, _job())
    await user.should_see(NO_REQUIRED_DOCUMENTS)

    _press(user, ELEVATION.description)
    await user.should_not_see(NO_REQUIRED_DOCUMENTS)

    _press(user, ELEVATION.description)
    await user.should_see(NO_REQUIRED_DOCUMENTS)


async def test_each_press_adds_or_removes_the_document_and_saves_once(user: User) -> None:
    """RF-12, RNF-7: checking adds it, in the order of the catalog, and unchecking removes it; each press is one save."""
    job = _job()
    repository = await _open_list(user, job)

    _press(user, OPENINGS.description)
    assert (_stored(repository), repository.saves) == ([OPENINGS.description], 1)

    _press(user, PLAN.description)
    assert (_stored(repository), repository.saves) == ([PLAN.description, OPENINGS.description], 2)

    _press(user, OPENINGS.description)
    assert (_stored(repository), repository.saves) == ([PLAN.description], 3)
    assert _shown(user) == [(PLAN.description, True), (ELEVATION.description, False), (OPENINGS.description, False)]
    assert job.required_documents == (RequiredDocument(PLAN.description, 1),)


async def test_a_document_that_is_no_longer_in_the_catalog_is_shown_checked_in_its_place(user: User) -> None:
    """RF-12, RF-39: the job asked for the elevation, which the catalog no longer has: it is shown with the text it had,
    in its position, and unchecking it takes it away, because only what the catalog has can be added."""
    repository = await _open_list(user, _asking_for(ELEVATION), types=(PLAN, OPENINGS))
    assert _shown(user) == [(PLAN.description, False), (ELEVATION.description, True), (OPENINGS.description, False)]

    _press(user, ELEVATION.description)

    assert _shown(user) == [(PLAN.description, False), (OPENINGS.description, False)]
    assert (_stored(repository), repository.saves) == ([], 1)
    await user.should_see(NO_REQUIRED_DOCUMENTS)


async def test_a_corrected_description_shows_the_document_and_the_kind(user: User) -> None:
    """RF-12, RF-39: the catalog has the text corrected since it was added: the one of the job stays, checked, and the
    corrected kind is offered beside it, unchecked; both have the same position, and the one of the job goes first."""
    corrected = RequiredDocumentType("Plano de planta a escala.", 1)

    await _open_list(user, _asking_for(PLAN), types=(corrected, ELEVATION))

    assert _shown(user) == [(PLAN.description, True), (corrected.description, False), (ELEVATION.description, False)]


async def test_the_rows_follow_the_position_each_document_had_when_added(user: User) -> None:
    """RF-12, RF-39: the catalog now has the elevation first; what the job asks for stays where it was."""
    reordered = (RequiredDocumentType(ELEVATION.description, 1), RequiredDocumentType(PLAN.description, 2))

    await _open_list(user, _asking_for(PLAN, ELEVATION), types=reordered)

    assert _shown(user) == [(PLAN.description, True), (ELEVATION.description, True)]
