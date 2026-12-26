"""What a job puts in its contract, and what is known of the PDF made with it."""

import unicodedata
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum, auto
from typing import TYPE_CHECKING

from contractmaker.domain.contract_number import ContractNumber

if TYPE_CHECKING:
    # Only for the annotations: job imports this module.
    from contractmaker.domain.job import Deliverable

# The most a file name takes in the usual file systems, in bytes of UTF-8 and not in characters.
_FILE_NAME_MAX_BYTES = 255
# The characters that some computer does not accept in a file name.
_NOT_IN_FILE_NAMES = str.maketrans(dict.fromkeys('/\\:*?"<>|', "-"))


def contract_file_name(number: ContractNumber, client_name: str) -> str:
    """The name of the file of a contract, "<number> - <client>.pdf", with the client cleaned and, if the name does not
    fit, cut at its end (RF-23)."""
    start, extension = f"{number} - ", ".pdf"
    room = _FILE_NAME_MAX_BYTES - len((start + extension).encode())
    # "ignore" drops the bytes of a character that the cut has left unfinished.
    # NFC first: an accent apart from its letter would be a character of its own, and the cut could take it off.
    composed = unicodedata.normalize("NFC", client_name)
    client = composed.translate(_NOT_IN_FILE_NAMES).encode()[:room].decode(errors="ignore")
    return f"{start}{client}{extension}"


@dataclass(frozen=True)
class GeneratedPdf:
    """The last PDF of a job: the day it was generated and the name of its file, which always go together (RF-5)."""

    day: date
    file_name: str


class ObstacleReason(Enum):
    """Why the contract of a job cannot be generated (RF-22)."""

    MISSING_CLIENT = auto()
    MISSING_PROJECT = auto()
    MISSING_START_DATE = auto()
    START_DATE_BEFORE_CONTRACT = auto()
    MISSING_DELIVERABLES = auto()
    MISSING_HOURS = auto()
    MISSING_DOCUMENTS = auto()
    REVISION_DAYS_BELOW_TURNAROUND = auto()
    MISSING_SIGNATURE = auto()
    INVALID_SIGNATURE = auto()
    TOO_LARGE_SIGNATURE = auto()
    SIXTEEN_BIT_GRAYSCALE_SIGNATURE = auto()


@dataclass(frozen=True)
class ContractObstacle:
    """One thing that keeps a contract from being generated."""

    reason: ObstacleReason
    # The one without hours, only for MISSING_HOURS.
    deliverable: Deliverable | None = None


class ContractNotReadyError(Exception):
    """The job or the designer lacks something the contract needs. The interface says what, from the obstacles."""

    def __init__(self, obstacles: tuple[ContractObstacle, ...]) -> None:
        super().__init__(obstacles)
        self.obstacles = obstacles


class ContractNotSavedError(Exception):
    """The PDF of a contract could not be left in the output directory: no write permission, a full disk, a failing disk.

    Like JobNotSavedError, without the technical detail, which stays in the chained exception for the log.
    """


@dataclass(frozen=True)
class ContractDeliverable:
    """A deliverable as its contract says it (RF-25)."""

    description: str
    note: str


@dataclass(frozen=True)
class QuoteLine:
    """The line of a deliverable in the quote of its contract (RF-28)."""

    # The one its type had in the catalog when the deliverable was added.
    short_name: str
    note: str
    # Without VAT.
    amount: Decimal


@dataclass(frozen=True)
class QuoteSummary:
    """The price as the client sees it: nothing of the estimate, neither work orders nor hours nor rates (RF-28)."""

    lines: tuple[QuoteLine, ...]
    subtotal: Decimal
    # None if the job is not rush, which is what tells the two contracts apart: one of 0,00 € is shown (RF-28).
    rush_surcharge: Decimal | None
    vat: Decimal
    total: Decimal
    deposit: Decimal
    final_payment: Decimal
    turnaround_days: int
    revision_days: int


@dataclass(frozen=True)
class Contract:
    """Everything the PDF says of a job, already calculated. They are data, not texts: the template gives them their
    format."""

    number: ContractNumber
    client_name: str
    project_name: str
    contract_date: date
    valid_until: date
    start_date: date
    quote_summary: QuoteSummary
    deliverables: tuple[ContractDeliverable, ...]
    # The descriptions of the documents, in the order of the catalog.
    required_documents: tuple[str, ...]

    @property
    def file_name(self) -> str:
        return contract_file_name(self.number, self.client_name)
