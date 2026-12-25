"""What a job puts in its contract."""

import unicodedata
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from contractmaker.domain.calculation import contract_date
from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract import (
    Contract,
    ContractDeliverable,
    ContractNotReadyError,
    ContractObstacle,
    ObstacleReason,
    QuoteLine,
    QuoteSummary,
    contract_file_name,
)
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import JobLockedError
from tests.reference_jobs import (
    ELEVATION_PLAN,
    FLOOR_PLAN,
    SOME_PDF,
    WORK_ORDERS,
    job_of_no_amount,
    reference_job,
)

NUMBER = ContractNumber(2026, 31)


@pytest.mark.parametrize(
    ("client_name", "expected"),
    [
        ("Interiorismos García", "20260031 - Interiorismos García.pdf"),
        ("Pérez/Hijos", "20260031 - Pérez-Hijos.pdf"),
        ("Estudio: Norte?", "20260031 - Estudio- Norte-.pdf"),
        ("García & <Hijos>", "20260031 - García & -Hijos-.pdf"),
    ],
)
def test_the_file_has_the_number_and_the_client(client_name: str, expected: str) -> None:
    """RF-23: "<number> - <client>.pdf", valid as a file name on any computer."""
    assert contract_file_name(NUMBER, client_name) == expected


@pytest.mark.parametrize("character", list('/\\:*?"<>|'))
def test_each_character_not_valid_in_a_file_name_is_replaced(character: str) -> None:
    """RF-23: each of the nine characters becomes "-"."""
    assert contract_file_name(NUMBER, f"a{character}b{character}") == "20260031 - a-b-.pdf"


@pytest.mark.parametrize("client_name", ["é" * 300, "a" + "é" * 299, "ab€" * 100, "🏠" * 300])
def test_a_client_too_long_is_cut_without_splitting_a_character(client_name: str) -> None:
    """RF-23: the name takes 255 bytes at most, and as much of the client as fits in them."""
    file_name = contract_file_name(NUMBER, client_name)

    assert file_name.startswith("20260031 - ")
    assert file_name.endswith(".pdf")
    kept = file_name.removeprefix("20260031 - ").removesuffix(".pdf")
    assert client_name.startswith(kept)
    assert len(file_name.encode()) <= 255
    assert len((file_name + client_name[len(kept)]).encode()) > 255


def test_a_name_of_exactly_255_bytes_is_not_cut() -> None:
    """RF-23: the limit is 255 bytes, included."""
    client_name = "a" * (255 - len("20260031 - .pdf"))

    assert contract_file_name(NUMBER, client_name) == f"20260031 - {client_name}.pdf"


def test_the_contract_has_the_data_of_the_job() -> None:
    """RF-24, RF-28, RF-29: the data of the reference job, with its amounts and deadlines already calculated. It is not
    rush, so it has no surcharge, which is not one of 0,00 €."""
    job = reference_job()

    contract = job.contract(date(2027, 2, 1))

    assert contract == Contract(
        number=NUMBER,
        client_name="Interiorismos García",
        project_name="Reforma para baño estrecho",
        contract_date=date(2027, 2, 1),
        valid_until=date(2027, 3, 3),
        start_date=date(2027, 2, 5),
        quote_summary=QuoteSummary(
            lines=(
                QuoteLine("Perspectiva frontal desde la puerta 4K", "", Decimal("159.40")),
                QuoteLine("Perspectiva baño 4K", "", Decimal("117.60")),
                QuoteLine("Perspectiva inodoro 4K", "", Decimal("93.40")),
            ),
            subtotal=Decimal("370.40"),
            rush_surcharge=None,
            vat=Decimal("77.78"),
            total=Decimal("448.18"),
            deposit=Decimal("224.09"),
            final_payment=Decimal("224.09"),
            turnaround_days=5,
            revision_days=10,
        ),
        deliverables=tuple(ContractDeliverable(each.description, "") for each in job.deliverables),
        required_documents=(FLOOR_PLAN.description, ELEVATION_PLAN.description),
    )
    assert contract.file_name == "20260031 - Interiorismos García.pdf"


def test_the_deliverables_go_in_their_order_with_their_notes() -> None:
    """RF-25, RF-9: one per deliverable, in the order in which they were added."""
    job = reference_job()
    first, second, third = job.deliverables
    job.set_deliverable_note(second, "Vista de zona de baño")
    job.set_deliverable_note(third, "Vista de zona privada")

    deliverables = job.contract(date(2027, 2, 1)).deliverables

    assert deliverables == (
        ContractDeliverable(first.description, ""),
        ContractDeliverable(second.description, "Vista de zona de baño"),
        ContractDeliverable(third.description, "Vista de zona privada"),
    )


def test_the_documentation_goes_in_the_order_of_the_catalog() -> None:
    """RF-26, RF-12: whatever the order in which it was added."""
    job = reference_job()
    job.remove_required_document(FLOOR_PLAN.description)
    job.add_required_document(FLOOR_PLAN)

    contract = job.contract(date(2027, 2, 1))

    assert contract.required_documents == (FLOOR_PLAN.description, ELEVATION_PLAN.description)


def test_the_contract_date_is_that_of_spain() -> None:
    """RF-29: at 00:30 of the 2nd in Spain, the contract is of the 2nd and holds until 30 days later."""
    day = contract_date(datetime(2027, 2, 1, 23, 30, tzinfo=UTC))

    contract = reference_job().contract(day)

    assert (contract.contract_date, contract.valid_until) == (date(2027, 2, 2), date(2027, 3, 4))


def test_an_incomplete_job_has_no_contract() -> None:
    """RF-22: the error says everything that is missing."""
    job = reference_job()
    job.set_client_name("")
    job.set_project_name("")

    with pytest.raises(ContractNotReadyError) as error:
        job.contract(date(2027, 2, 1))

    assert error.value.obstacles == (
        ContractObstacle(ObstacleReason.MISSING_CLIENT),
        ContractObstacle(ObstacleReason.MISSING_PROJECT),
    )


def test_a_locked_job_has_no_new_contract() -> None:
    """RF-40: its PDF cannot be generated again."""
    job = reference_job()
    job.mark_pdf_generated(SOME_PDF)

    with pytest.raises(JobLockedError):
        job.contract(date(2027, 2, 1))


def test_the_deposit_and_the_final_payment_are_not_swapped() -> None:
    """RF-17, RF-24: with a total of an odd number of cents, the two payments differ by one."""
    job = reference_job()
    job.set_hours(job.deliverables[0], "140-100", Decimal("1.01"))

    quote = job.contract(date(2027, 2, 1)).quote_summary

    assert (quote.total, quote.deposit, quote.final_payment) == (
        Decimal("448.45"),
        Decimal("224.23"),
        Decimal("224.22"),
    )


def test_a_deliverable_goes_with_its_full_description() -> None:
    """RF-25: the description of its type, not its short name."""
    job = reference_job()
    deliverable_type = DeliverableType(
        "Perspectiva peatonal interior",
        "Perspectiva peatonal interior a una resolución de 2160 px de alto",
        (WORK_ORDERS["140-100"],),
    )
    added = job.add_deliverable(deliverable_type)
    job.set_hours(added, "140-100", Decimal(1))

    *_, last = job.contract(date(2027, 2, 1)).deliverables

    assert last == ContractDeliverable("Perspectiva peatonal interior a una resolución de 2160 px de alto", "")


def test_a_cut_does_not_take_the_accent_off_a_decomposed_letter() -> None:
    """RF-23: a name whose accents come apart from their letters is cut between whole characters too."""
    client_name = unicodedata.normalize("NFD", "a" + "é" * 299)

    file_name = contract_file_name(NUMBER, client_name)

    assert file_name == "20260031 - a" + "é" * 119 + ".pdf"


def test_a_line_of_the_quote_has_the_short_name_and_the_note_of_its_deliverable() -> None:
    """RF-28: the short name of the type, not its description, and the note apart."""
    job = reference_job()
    deliverable_type = DeliverableType(
        "Perspectiva peatonal interior",
        "Perspectiva peatonal interior a una resolución de 2160 px de alto",
        (WORK_ORDERS["140-100"],),
    )
    added = job.add_deliverable(deliverable_type)
    job.set_deliverable_note(added, "Vista de zona de baño")
    job.set_hours(added, "140-100", Decimal(1))

    *_, last = job.contract(date(2027, 2, 1)).quote_summary.lines

    assert last == QuoteLine("Perspectiva peatonal interior", "Vista de zona de baño", Decimal("22.00"))


def test_a_deliverable_of_no_amount_has_its_line() -> None:
    """RF-28, RF-17: with hours only in a work order at 0,00 €/h, the line is there with 0,00 €."""
    job = reference_job()
    free = WorkOrder("140-107", "Sin coste", Decimal("0.00"), 11)
    added = job.add_deliverable(DeliverableType("Sin coste", "Sin coste.", (free,)))
    job.set_hours(added, "140-107", Decimal(1))

    quote = job.contract(date(2027, 2, 1)).quote_summary

    assert quote.lines[-1] == QuoteLine("Sin coste", "", Decimal("0.00"))
    assert len(quote.lines) == 4
    assert quote.subtotal == sum(line.amount for line in quote.lines)


def test_the_quote_of_a_rush_job_has_its_surcharge_and_the_amounts_that_count_it() -> None:
    """RF-28, RF-17, RF-37: CA-3 and CA-4, the reference job marked as rush."""
    job = reference_job()
    job.set_rush(True)

    quote = job.contract(date(2027, 2, 1)).quote_summary

    assert (quote.subtotal, quote.rush_surcharge, quote.vat, quote.total) == (
        Decimal("370.40"),
        Decimal("185.20"),
        Decimal("116.68"),
        Decimal("672.28"),
    )
    assert (quote.deposit, quote.final_payment) == (Decimal("336.14"), Decimal("336.14"))


def test_the_quote_of_a_rush_job_of_no_amount_has_a_surcharge_of_zero() -> None:
    """RF-28, RF-37: CA-3, the surcharge is there because of the mark of the job, not because of its amount."""
    job = job_of_no_amount()
    job.set_rush(True)

    quote = job.contract(date(2027, 2, 1)).quote_summary

    # None would not be equal to it.
    assert quote.rush_surcharge == Decimal("0.00")
