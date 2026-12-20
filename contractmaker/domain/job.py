"""The job: its client, project and dates, its deliverables and required documents, its contract number and status."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType
from contractmaker.domain.contract_number import ContractNumber

# The note goes in each line of the budget of the contract, which has to fit in a page (RF-10).
NOTE_MAX_LENGTH = 140


class JobStatus(StrEnum):
    """Where a job stands with respect to its PDF."""

    DRAFT = "draft"
    PDF_GENERATED = "pdf_generated"


class JobLockedError(Exception):
    """A change to a job with a generated PDF. The message is in Spanish: the designer reads it."""


class JobNotSavedError(Exception):
    """The job could not be written where it is kept: no write permission, a full disk, a failing disk.

    The repository raises it without the technical detail, which stays in the chained exception for the log.
    """


class UnknownDeliverableError(Exception):
    """The deliverable is not in the job, for example because it was removed in another tab."""


class NoteTooLongError(ValueError):
    """A note with more than NOTE_MAX_LENGTH characters."""


class DuplicateRequiredDocumentError(Exception):
    """The job already asks for a document with that description, for example because it was added in another tab."""


class UnknownRequiredDocumentError(Exception):
    """The job does not ask for that document, for example because it was removed in another tab."""


@dataclass(frozen=True)
class RequiredDocument:
    """A thing the client has to hand over before the work starts. It keeps what its type had in the catalog when it
    was added (RF-39).

    Nothing in it changes, so two with the same data are the same.
    """

    description: str
    # The place its type had in the catalog, which gives the order of the documentation of the job (RF-12).
    catalog_position: int


class Deliverable:
    """One of the things the job delivers. It keeps the texts its type had in the catalog when it was added (RF-39).

    Its attributes are read-only: it is changed only through its job, which checks the lock. Two deliverables with the
    same data are different ones, so they are compared by identity.
    """

    def __init__(self, short_name: str, description: str, note: str = "") -> None:
        """`note` is the one it already had, if it is read from where it is kept. Raises NoteTooLongError."""
        self._short_name = short_name
        self._description = description
        self._set_note(note)

    @property
    def short_name(self) -> str:
        return self._short_name

    @property
    def description(self) -> str:
        return self._description

    @property
    def note(self) -> str:
        """What tells it from others of its type, or empty."""
        return self._note

    def _set_note(self, note: str) -> None:
        """For its constructor and its job only. The note loses the spaces at its ends, so one made only of spaces is
        empty."""
        note = note.strip()
        if len(note) > NOTE_MAX_LENGTH:
            raise NoteTooLongError(f"{len(note)} characters, and the most is {NOTE_MAX_LENGTH}")
        self._note = note


class Job:
    """A job of a client. Its attributes are read-only: every change goes through a method that checks the lock.

    The client and the project lose the spaces at their ends, so text made only of spaces is empty (RF-1).
    """

    def __init__(
        self,
        contract_number: ContractNumber,
        client_name: str = "",
        project_name: str = "",
        status: JobStatus = JobStatus.DRAFT,
        start_date: date | None = None,
        last_pdf_date: date | None = None,
        deliverables: Iterable[Deliverable] = (),
        required_documents: Iterable[RequiredDocument] = (),
    ) -> None:
        """`deliverables` and `required_documents` are those it already had, whatever its status; new ones go in
        add_deliverable and add_required_document. The deliverables come in order, and so do the documents that have
        the same position in the catalog. Raises DuplicateRequiredDocumentError."""
        self._contract_number = contract_number
        self._client_name = client_name.strip()
        self._project_name = project_name.strip()
        self._start_date = start_date
        self._status = status
        self._last_pdf_date = last_pdf_date
        self._deliverables = list(deliverables)
        # In the order in which they were added, which breaks the ties between equal positions.
        self._required_documents: list[RequiredDocument] = []
        for document in required_documents:
            self._append_required_document(document)

    @property
    def contract_number(self) -> ContractNumber:
        return self._contract_number

    @property
    def client_name(self) -> str:
        return self._client_name

    @property
    def project_name(self) -> str:
        return self._project_name

    @property
    def start_date(self) -> date | None:
        return self._start_date

    @property
    def status(self) -> JobStatus:
        return self._status

    @property
    def last_pdf_date(self) -> date | None:
        """Day the last PDF of the job was generated, or None. The repositories do not keep it until PDFs exist."""
        return self._last_pdf_date

    @property
    def deliverables(self) -> tuple[Deliverable, ...]:
        """The deliverables, in the order in which they were added (RF-9)."""
        return tuple(self._deliverables)

    @property
    def required_documents(self) -> tuple[RequiredDocument, ...]:
        """The documentation, in the order of the catalog when each one was added; with the same position, the one added
        first goes first (RF-12)."""
        return tuple(sorted(self._required_documents, key=lambda document: document.catalog_position))

    def set_client_name(self, client_name: str) -> None:
        self._check_unlocked()
        self._client_name = client_name.strip()

    def set_project_name(self, project_name: str) -> None:
        self._check_unlocked()
        self._project_name = project_name.strip()

    def set_start_date(self, start_date: date | None) -> None:
        self._check_unlocked()
        self._start_date = start_date

    def add_deliverable(self, deliverable_type: DeliverableType) -> Deliverable:
        """Add at the end a new deliverable of that type, without a note. The same type can be added several times."""
        self._check_unlocked()
        deliverable = Deliverable(deliverable_type.short_name, deliverable_type.description)
        self._deliverables.append(deliverable)
        return deliverable

    def set_deliverable_note(self, deliverable: Deliverable, note: str) -> None:
        """Change the note of that deliverable and of no other. Raises UnknownDeliverableError if it is not in the job,
        and NoteTooLongError if the note is too long."""
        self._check_unlocked()
        self._check_contains(deliverable)
        deliverable._set_note(note)

    def remove_deliverable(self, deliverable: Deliverable) -> None:
        """Remove that deliverable and no other. Raises UnknownDeliverableError if it is not in the job."""
        self._check_unlocked()
        self._check_contains(deliverable)
        self._deliverables.remove(deliverable)

    def add_required_document(self, document_type: RequiredDocumentType) -> RequiredDocument:
        """Ask the client for a document of that type. Raises DuplicateRequiredDocumentError if the job already asks for
        one with that description."""
        self._check_unlocked()
        document = RequiredDocument(document_type.description, document_type.position)
        self._append_required_document(document)
        return document

    def remove_required_document(self, description: str) -> None:
        """Stop asking for the document with that description. Raises UnknownRequiredDocumentError if the job does not
        ask for it."""
        self._check_unlocked()
        document = self._find_required_document(description)
        if document is None:
            raise UnknownRequiredDocumentError(description)
        self._required_documents.remove(document)

    def mark_pdf_generated(self) -> None:
        """Lock the job: it stays as it went out in the PDF (RF-40)."""
        self._status = JobStatus.PDF_GENERATED

    def reopen(self) -> None:
        """Put the job back "en preparación" so that it can be changed."""
        self._status = JobStatus.DRAFT

    def _check_unlocked(self) -> None:
        if self._status is JobStatus.PDF_GENERATED:
            raise JobLockedError(
                f"El encargo {self._contract_number} tiene el PDF generado: "
                "vuelve a ponerlo en preparación para cambiarlo."
            )

    def _check_contains(self, deliverable: Deliverable) -> None:
        if deliverable not in self._deliverables:
            raise UnknownDeliverableError(deliverable.short_name)

    def _append_required_document(self, document: RequiredDocument) -> None:
        """For its constructor and add_required_document only. Raises DuplicateRequiredDocumentError."""
        if self._find_required_document(document.description) is not None:
            raise DuplicateRequiredDocumentError(document.description)
        self._required_documents.append(document)

    def _find_required_document(self, description: str) -> RequiredDocument | None:
        return next((each for each in self._required_documents if each.description == description), None)
