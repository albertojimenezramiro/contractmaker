"""The job: its client, project and dates, its deliverables and required documents, its contract number and status."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from enum import StrEnum

from contractmaker.domain.calculation import (
    InvalidQuantityError,
    sum_amounts,
    validate_agreed_days,
    validate_quantity,
    work_order_amount,
)
from contractmaker.domain.calculation import deposit as deposit_of
from contractmaker.domain.calculation import revision_days as revision_days_of
from contractmaker.domain.calculation import rush_surcharge as rush_surcharge_of
from contractmaker.domain.calculation import turnaround_days as turnaround_days_of
from contractmaker.domain.calculation import valid_until as valid_until_of
from contractmaker.domain.calculation import vat as vat_of
from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract import (
    Contract,
    ContractDeliverable,
    ContractNotReadyError,
    ContractObstacle,
    GeneratedPdf,
    ObstacleReason,
    QuoteLine,
    QuoteSummary,
)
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


class JobNotRushError(Exception):
    """A change to the agreed turnaround of a job that is not rush, for example because it was unmarked in another
    tab."""


class JobRushError(Exception):
    """A change to the agreed revision days of a rush job, for example because it was marked in another tab."""


class UnknownDeliverableError(Exception):
    """The deliverable is not in the job, for example because it was removed in another tab."""


class UnknownWorkOrderError(Exception):
    """The deliverable does not have that work order."""


class DuplicateWorkOrderError(Exception):
    """The deliverable already has that work order, for example because it was added in another tab."""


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


@dataclass(frozen=True)
class EstimateLine:
    """The hours of one work order in one deliverable. Without hours, they are 0.

    Nothing in it changes: other hours are another line, put in its place by the job.
    """

    work_order: WorkOrder
    hours: Decimal

    def amount(self) -> Decimal:
        """Its amount, rounded to the cent (RF-15)."""
        return work_order_amount(self.hours, self.work_order.rate)


def _catalog_order(line: EstimateLine) -> tuple[int, str]:
    """The place of a work order in the catalog and, if two have the same, its code (RF-41)."""
    return line.work_order.position, line.work_order.code


def _taxable_base(subtotal: Decimal, is_rush: bool) -> Decimal:
    """What the VAT is calculated on: the subtotal and, in a rush job, its surcharge too (RF-17, RF-37)."""
    return sum_amounts((subtotal, rush_surcharge_of(subtotal))) if is_rush else subtotal


def _total_of(subtotal: Decimal, is_rush: bool) -> Decimal:
    """The total of a job with that subtotal, rush or not: its taxable base plus its VAT, which is not rounded again
    (RF-17)."""
    base = _taxable_base(subtotal, is_rush)
    return sum_amounts((base, vat_of(base)))


def _final_payment_of(total: Decimal) -> Decimal:
    """What is left of a total after its deposit, exact (RF-17)."""
    return sum_amounts((total, -deposit_of(total)))


class Deliverable:
    """One of the things the job delivers. It keeps the texts its type had in the catalog when it was added (RF-39).

    Its attributes are read-only: it is changed only through its job, which checks the lock. Two deliverables with the
    same data are different ones, so they are compared by identity.
    """

    def __init__(
        self, short_name: str, description: str, note: str = "", estimate_lines: Iterable[EstimateLine] = ()
    ) -> None:
        """`note` and `estimate_lines` are the ones it already had, if it is read from where it is kept. Raises
        NoteTooLongError, and ValueError if two lines have the same work order (RF-14)."""
        self._short_name = short_name
        self._description = description
        self._set_note(note)
        self._estimate_lines = sorted(estimate_lines, key=_catalog_order)
        codes = [line.work_order.code for line in self._estimate_lines]
        for code in codes:
            if codes.count(code) > 1:
                raise ValueError(f"the work order {code} is twice in the deliverable")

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

    @property
    def estimate_lines(self) -> tuple[EstimateLine, ...]:
        """Its work orders with their hours, in the order of the catalog (by position and, if they tie, by code) (RF-41)."""
        return tuple(self._estimate_lines)

    @property
    def has_hours(self) -> bool:
        """Whether any of its work orders has hours."""
        return any(line.hours for line in self._estimate_lines)

    def amount(self) -> Decimal:
        """The sum of the amounts of its work orders, each one already rounded to the cent: the sum is not rounded
        again (RF-17)."""
        return sum_amounts(line.amount() for line in self._estimate_lines)

    def _check_has_work_order(self, code: str) -> None:
        """For its job only. Raises UnknownWorkOrderError."""
        if all(line.work_order.code != code for line in self._estimate_lines):
            raise UnknownWorkOrderError(code)

    def _replace_work_order(self, work_order: WorkOrder) -> None:
        """For its job only: the lines with the code of that work order take it, and keep their hours. The lines stay
        in the order of the catalog."""
        self._estimate_lines = sorted(
            (
                EstimateLine(work_order, line.hours) if line.work_order.code == work_order.code else line
                for line in self._estimate_lines
            ),
            key=_catalog_order,
        )

    def _add_line(self, line: EstimateLine) -> None:
        """For its job only: puts the line in its place in the order of the catalog."""
        self._estimate_lines = sorted([*self._estimate_lines, line], key=_catalog_order)

    def _remove_line(self, code: str) -> None:
        """For its job only: takes out the line with that code, with its hours."""
        self._estimate_lines = [line for line in self._estimate_lines if line.work_order.code != code]

    def _set_hours(self, code: str, hours: Decimal) -> None:
        """For its job only: puts in the place of the line with that code another with those hours. Raises
        InvalidQuantityError, and changes nothing, if the amount of the line or of the deliverable cannot be
        calculated with them."""
        lines = [
            EstimateLine(line.work_order, hours) if line.work_order.code == code else line
            for line in self._estimate_lines
        ]
        sum_amounts(line.amount() for line in lines)
        self._estimate_lines = lines

    def _restore_lines(self, lines: Iterable[EstimateLine]) -> None:
        """For its job only: puts back the lines it had, in the order of the catalog."""
        self._estimate_lines = sorted(lines, key=_catalog_order)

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
        last_pdf: GeneratedPdf | None = None,
        deliverables: Iterable[Deliverable] = (),
        required_documents: Iterable[RequiredDocument] = (),
        is_rush: bool = False,
        agreed_turnaround_days: int | None = None,
        agreed_revision_days: int | None = None,
    ) -> None:
        """`deliverables` and `required_documents` are those it already had, whatever its status; new ones go in
        add_deliverable and add_required_document. The deliverables come in order, and so do the documents that have
        the same position in the catalog. Raises DuplicateRequiredDocumentError, and ValueError if two of its deliverables
        have the same work order with another description, rate or place in the catalog, or if its status is "PDF
        generado" and it has no last PDF."""
        if status is JobStatus.PDF_GENERATED and last_pdf is None:
            raise ValueError(f"the job {contract_number} has its PDF generated without its PDF")
        self._contract_number = contract_number
        self._client_name = client_name.strip()
        self._project_name = project_name.strip()
        self._start_date = start_date
        self._is_rush = is_rush
        self._agreed_turnaround_days = agreed_turnaround_days
        self._agreed_revision_days = agreed_revision_days
        self._status = status
        self._last_pdf = last_pdf
        self._deliverables = list(deliverables)
        self._pinned_work_orders()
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
    def is_rush(self) -> bool:
        """Whether the client needs it sooner than the designer proposes, so that it has a surcharge and no time for
        changes (RF-13)."""
        return self._is_rush

    @property
    def agreed_turnaround_days(self) -> int | None:
        """The turnaround agreed with the client, or None. It only counts while the job is rush (RF-38)."""
        return self._agreed_turnaround_days

    @property
    def agreed_revision_days(self) -> int | None:
        """The revision days agreed with the client, or None. They only count while the job is not rush (RF-20)."""
        return self._agreed_revision_days

    @property
    def status(self) -> JobStatus:
        return self._status

    @property
    def is_locked(self) -> bool:
        """Whether it has a generated PDF, so that it cannot be changed (RF-40)."""
        return self._status is JobStatus.PDF_GENERATED

    @property
    def last_pdf(self) -> GeneratedPdf | None:
        """The last PDF of the job, or None."""
        return self._last_pdf

    @property
    def last_pdf_date(self) -> date | None:
        """Day the last PDF of the job was generated, or None."""
        return None if self._last_pdf is None else self._last_pdf.day

    @property
    def deliverables(self) -> tuple[Deliverable, ...]:
        """The deliverables, in the order in which they were added (RF-9)."""
        return tuple(self._deliverables)

    @property
    def required_documents(self) -> tuple[RequiredDocument, ...]:
        """The documentation, in the order of the catalog when each one was added; with the same position, the one added
        first goes first (RF-12)."""
        return tuple(sorted(self._required_documents, key=lambda document: document.catalog_position))

    def total_hours(self) -> Decimal:
        """The hours of all the work orders of all its deliverables, also of those at 0,00 €/h (RF-18, RF-21). Not
        rounded on purpose, and exact up to the 28 digits of a Decimal, far beyond the hours of any job."""
        lines = (line for deliverable in self._deliverables for line in deliverable.estimate_lines)
        return sum((line.hours for line in lines), Decimal(0))

    def turnaround_days(self) -> int:
        """Working days to do it: in a rush job, those agreed with the client if there are any (RF-38). Otherwise, from
        its total hours, calculated every time and never kept (RF-18, ADR-0014)."""
        if self._is_rush and self._agreed_turnaround_days is not None:
            return self._agreed_turnaround_days
        return turnaround_days_of(self.total_hours())

    def revision_days(self) -> int:
        """Working days in which the client can ask for changes: a rush job has none (RF-19). Otherwise, those agreed
        with the client if there are any (RF-20) and, if not, those calculated from its turnaround."""
        if self._is_rush:
            return 0
        if self._agreed_revision_days is not None:
            return self._agreed_revision_days
        return revision_days_of(self.turnaround_days())

    def subtotal(self) -> Decimal:
        """The sum of the amounts of its deliverables, each one already rounded to the cent: the sum is not rounded
        again. It is 0,00 € while it has no deliverables or they have no hours (RF-17)."""
        return sum_amounts(deliverable.amount() for deliverable in self._deliverables)

    def rush_surcharge(self) -> Decimal | None:
        """The surcharge of a rush job, rounded to the cent, or None if it is not one. A rush job without hours has a
        surcharge of 0,00 €, which is not the same as having none (RF-37)."""
        return rush_surcharge_of(self.subtotal()) if self._is_rush else None

    def vat(self) -> Decimal:
        """The VAT of its subtotal and, in a rush job, of its surcharge too, rounded to the cent (RF-17, RF-37)."""
        return vat_of(_taxable_base(self.subtotal(), self._is_rush))

    def total(self) -> Decimal:
        """Its subtotal, plus its surcharge if it is a rush job, plus its VAT, which is not rounded again. Calculated
        every time and never kept (RF-17, RF-37, ADR-0014)."""
        return _total_of(self.subtotal(), self._is_rush)

    def deposit(self) -> Decimal:
        """The part of its total paid first, rounded to the cent (RF-17)."""
        return deposit_of(self.total())

    def final_payment(self) -> Decimal:
        """What is left of its total after the deposit, exact: the two payments always add up to the total (RF-17)."""
        return _final_payment_of(self.total())

    def contract_obstacles(self, contract_date: date) -> tuple[ContractObstacle, ...]:
        """Everything that keeps its contract of that date from being generated, in the order of the page: client,
        project, start date, deliverables or their hours, documentation and agreed revision days that fall short of the
        turnaround. Empty if it can be generated (RF-22)."""
        obstacles = []
        if not self._client_name:
            obstacles.append(ContractObstacle(ObstacleReason.MISSING_CLIENT))
        if not self._project_name:
            obstacles.append(ContractObstacle(ObstacleReason.MISSING_PROJECT))
        if self._start_date is None:
            obstacles.append(ContractObstacle(ObstacleReason.MISSING_START_DATE))
        elif self._start_date < contract_date:
            obstacles.append(ContractObstacle(ObstacleReason.START_DATE_BEFORE_CONTRACT))
        if not self._deliverables:
            obstacles.append(ContractObstacle(ObstacleReason.MISSING_DELIVERABLES))
        obstacles.extend(
            ContractObstacle(ObstacleReason.MISSING_HOURS, deliverable)
            for deliverable in self._deliverables
            if not deliverable.has_hours
        )
        if not self._required_documents:
            obstacles.append(ContractObstacle(ObstacleReason.MISSING_DOCUMENTS))
        # Only agreed ones can fall short: those calculated are twice the turnaround, and a rush job has none (RF-20).
        if (
            not self._is_rush
            and self._agreed_revision_days is not None
            and self._agreed_revision_days < self.turnaround_days()
        ):
            obstacles.append(ContractObstacle(ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND))
        return tuple(obstacles)

    def contract(self, contract_date: date) -> Contract:
        """What its contract of that date says. Raises JobLockedError if it already has its PDF, and
        ContractNotReadyError if anything keeps it from being generated."""
        self._check_unlocked()
        obstacles = self.contract_obstacles(contract_date)
        if obstacles:
            raise ContractNotReadyError(obstacles)
        return Contract(
            number=self._contract_number,
            client_name=self._client_name,
            project_name=self._project_name,
            contract_date=contract_date,
            valid_until=valid_until_of(contract_date),
            start_date=self._start_date,
            quote_summary=self._quote_summary(),
            deliverables=tuple(ContractDeliverable(each.description, each.note) for each in self._deliverables),
            required_documents=tuple(each.description for each in self.required_documents),
        )

    def _quote_summary(self) -> QuoteSummary:
        return QuoteSummary(
            lines=tuple(QuoteLine(each.short_name, each.note, each.amount()) for each in self._deliverables),
            subtotal=self.subtotal(),
            rush_surcharge=self.rush_surcharge(),
            vat=self.vat(),
            total=self.total(),
            deposit=self.deposit(),
            final_payment=self.final_payment(),
            turnaround_days=self.turnaround_days(),
            revision_days=self.revision_days(),
        )

    def set_client_name(self, client_name: str) -> None:
        self._check_unlocked()
        self._client_name = client_name.strip()

    def set_project_name(self, project_name: str) -> None:
        self._check_unlocked()
        self._project_name = project_name.strip()

    def set_start_date(self, start_date: date | None) -> None:
        self._check_unlocked()
        self._start_date = start_date

    def set_rush(self, is_rush: bool) -> None:
        """Mark the job as rush, or unmark it. Giving it the mark it already has is not an error: another tab may have
        given it before (RF-13)."""
        self._check_unlocked()
        self._is_rush = is_rush

    def set_agreed_turnaround_days(self, days: int | None) -> None:
        """Agree the turnaround of a rush job, or go back to the calculated one with None. Raises JobNotRushError if
        the job is not rush, which keeps the one it had, and InvalidDaysError if the days cannot be agreed (RF-38)."""
        self._check_unlocked()
        if not self._is_rush:
            raise JobNotRushError(f"the job {self._contract_number} is not rush")
        if days is not None:
            validate_agreed_days(days)
        self._agreed_turnaround_days = days

    def set_agreed_revision_days(self, days: int | None) -> None:
        """Agree the revision days of a job that is not rush, or go back to the calculated ones with None. Raises
        JobRushError if the job is rush, which keeps the ones it had, and InvalidDaysError if the days cannot be agreed
        (RF-20)."""
        self._check_unlocked()
        if self._is_rush:
            raise JobRushError(f"the job {self._contract_number} is rush")
        if days is not None:
            validate_agreed_days(days)
        self._agreed_revision_days = days

    def add_deliverable(self, deliverable_type: DeliverableType) -> Deliverable:
        """Add at the end a new deliverable of that type, without a note and with the default work orders of the type,
        without hours. The same type can be added several times.

        A work order the job already has keeps its description and its rate (RF-39), but takes the place the catalog
        gives it now, in all the deliverables that have it and without touching their hours, so that they all follow
        the order of the current catalog (RF-41). The ones the type does not bring keep theirs.
        """
        self._check_unlocked()
        work_orders = self._as_the_job_keeps(deliverable_type.default_work_orders)
        lines = [EstimateLine(work_order, Decimal(0)) for work_order in work_orders]
        deliverable = Deliverable(deliverable_type.short_name, deliverable_type.description, estimate_lines=lines)
        self._replace_in_all(work_orders)
        self._deliverables.append(deliverable)
        return deliverable

    def add_work_order(self, deliverable: Deliverable, work_order: WorkOrder) -> EstimateLine:
        """Add that work order, without hours, to that deliverable and to no other, in its place in the order of the
        catalog. Raises UnknownDeliverableError if the deliverable is not in the job, and DuplicateWorkOrderError, and
        changes nothing, if it already has that work order.

        As in add_deliverable, a work order the job already has keeps its description and its rate (RF-39), and its
        place is brought up to date in all the deliverables that have it, without touching their hours (RF-41).
        """
        self._check_unlocked()
        self._check_contains(deliverable)
        if any(line.work_order.code == work_order.code for line in deliverable.estimate_lines):
            raise DuplicateWorkOrderError(work_order.code)
        [kept] = self._as_the_job_keeps([work_order])
        self._replace_in_all([kept])
        line = EstimateLine(kept, Decimal(0))
        deliverable._add_line(line)
        return line

    def set_deliverable_note(self, deliverable: Deliverable, note: str) -> None:
        """Change the note of that deliverable and of no other. Raises UnknownDeliverableError if it is not in the job,
        and NoteTooLongError if the note is too long."""
        self._check_unlocked()
        self._check_contains(deliverable)
        deliverable._set_note(note)

    def set_hours(self, deliverable: Deliverable, code: str, hours: Decimal) -> None:
        """Change the hours of the work order with that code in that deliverable and in no other; 0 leaves it without
        hours. Raises UnknownDeliverableError if the deliverable is not in the job, UnknownWorkOrderError if it does not
        have that work order, and InvalidQuantityError, changing nothing, if the hours are negative, have more than 2
        decimals or leave an amount that cannot be calculated: that of the work order, that of the deliverable, or any
        of those of the job, both as a rush job and as one that is not, so that no hours leave it without a price,
        marked or not (RF-37). Taking out a deliverable or a work order is not checked: with hours of the order of
        10^24, a smaller subtotal can have amounts that are not exact."""
        self._check_unlocked()
        self._check_contains(deliverable)
        deliverable._check_has_work_order(code)
        validate_quantity(hours)
        previous = deliverable.estimate_lines
        deliverable._set_hours(code, hours)
        try:
            self._check_can_be_priced()
        except InvalidQuantityError:
            deliverable._restore_lines(previous)
            raise

    def set_rate(self, code: str, rate: Decimal) -> None:
        """Agree the rate of the work order with that code: all the deliverables that have it take it, and keep their
        hours (RF-16). The job keeps it as long as one has it, and what comes in later takes it (RF-39).

        Raises UnknownWorkOrderError if no deliverable has that work order, and InvalidQuantityError, changing nothing,
        if the rate is negative, has more than 2 decimals or leaves an amount that cannot be calculated, as a rush job
        or as one that is not (RF-37).
        """
        self._check_unlocked()
        validate_quantity(rate)
        pinned = self._pinned_work_orders()
        if code not in pinned:
            raise UnknownWorkOrderError(code)
        previous = [(deliverable, deliverable.estimate_lines) for deliverable in self._deliverables]
        self._replace_in_all([replace(pinned[code], rate=rate)])
        try:
            self._check_can_be_priced()
        except InvalidQuantityError:
            for deliverable, lines in previous:
                deliverable._restore_lines(lines)
            raise

    def remove_work_order(self, deliverable: Deliverable, code: str) -> None:
        """Remove the work order with that code, with its hours, from that deliverable and from no other. Raises
        UnknownDeliverableError if the deliverable is not in the job, and UnknownWorkOrderError if it does not have that
        work order.

        The deliverable can be left without any. The job forgets a work order no deliverable has (RF-39), so one that
        comes back later takes the description and the rate of the catalog.
        """
        self._check_unlocked()
        self._check_contains(deliverable)
        deliverable._check_has_work_order(code)
        deliverable._remove_line(code)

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

    def mark_pdf_generated(self, pdf: GeneratedPdf) -> None:
        """Lock the job: it stays as it went out in that PDF (RF-40). Raises JobLockedError if it is already locked."""
        self._check_unlocked()
        self._status = JobStatus.PDF_GENERATED
        self._last_pdf = pdf

    def undo_pdf_generated(self, previous: GeneratedPdf | None) -> None:
        """Take back mark_pdf_generated, with the last PDF the job had before it. Only for OpenJobs, when the locked job
        cannot be saved."""
        self._status = JobStatus.DRAFT
        self._last_pdf = previous

    def reopen(self) -> None:
        """Put the job back "en preparación" so that it can be changed."""
        self._status = JobStatus.DRAFT

    def _pinned_work_orders(self) -> dict[str, WorkOrder]:
        """The work orders the job keeps, by code: those of its deliverables, with the description the catalog had when
        each one came in and its rate, or the one agreed since (RF-16, RF-39). Raises ValueError if a code has two
        versions."""
        pinned: dict[str, WorkOrder] = {}
        for deliverable in self._deliverables:
            for line in deliverable.estimate_lines:
                if pinned.setdefault(line.work_order.code, line.work_order) != line.work_order:
                    raise ValueError(f"the work order {line.work_order.code} has two versions in the job")
        return pinned

    def _as_the_job_keeps(self, work_orders: Iterable[WorkOrder]) -> list[WorkOrder]:
        """Those work orders as they go into a deliverable: one the job already has keeps its description and its rate
        (RF-39) but takes the place the catalog gives it now (RF-41); the others come as they are given."""
        pinned = self._pinned_work_orders()
        return [
            replace(pinned[work_order.code], position=work_order.position) if work_order.code in pinned else work_order
            for work_order in work_orders
        ]

    def _replace_in_all(self, work_orders: Iterable[WorkOrder]) -> None:
        """Puts those work orders in all the deliverables that have them, without touching their hours."""
        for work_order in work_orders:
            for each in self._deliverables:
                each._replace_work_order(work_order)

    def _check_unlocked(self) -> None:
        if self.is_locked:
            raise JobLockedError(f"El encargo {self._contract_number} tiene el PDF generado y no se puede cambiar.")

    def _check_can_be_priced(self) -> None:
        """Raises InvalidQuantityError if any of its amounts cannot be calculated, as a rush job or as one that is not.
        Neither covers the other: the surcharge makes the amounts larger, but it is rounded, and an amount can be exact
        with it and not without it."""
        subtotal = self.subtotal()
        for is_rush in (False, True):
            # The last of the amounts of the job: it calculates the others on the way.
            _final_payment_of(_total_of(subtotal, is_rush))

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
