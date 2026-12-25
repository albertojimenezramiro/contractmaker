"""Calculation rules of the domain: rounding, quantities and contract date (ADR-0012)."""

import threading
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal, FloatOperation

import pytest

from contractmaker.domain.calculation import (
    DEPOSIT_RATE,
    RUSH_SURCHARGE_RATE,
    VAT_RATE,
    InvalidQuantityError,
    contract_date,
    deposit,
    revision_days,
    round_to_cent,
    rush_surcharge,
    sum_amounts,
    turnaround_days,
    valid_until,
    validate_quantity,
    vat,
    work_order_amount,
)
from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, EstimateLine, Job


def test_rates_are_the_exact_ones() -> None:
    """ADR-0012: VAT is 21 %, the rush surcharge 50 % and the deposit 50 %."""
    assert Decimal("0.21") == VAT_RATE
    assert Decimal("0.50") == RUSH_SURCHARGE_RATE
    assert Decimal("0.50") == DEPOSIT_RATE


@pytest.mark.parametrize(
    ("hours", "rate", "amount"),
    [("0.03", "22.50", "0.68"), ("0.02", "33.25", "0.67"), ("8", "7", "56.00")],
)
def test_work_order_amount_rounds_half_up_to_the_cent(hours: str, rate: str, amount: str) -> None:
    """RF-15, ADR-0012: hours by rate, rounded to the cent with half a cent going up."""
    assert str(work_order_amount(Decimal(hours), Decimal(rate))) == amount


def test_round_to_cent_rounds_half_up_and_not_to_even() -> None:
    """RF-15: 0.665 becomes 0.67; banker's rounding would give 0.66."""
    assert round_to_cent(Decimal("0.665")) == Decimal("0.67")


def test_building_a_quantity_from_a_float_is_an_error() -> None:
    """ADR-0012: with the domain imported, a float never becomes an inexact Decimal."""
    with pytest.raises(FloatOperation):
        Decimal(0.1)  # noqa: RUF032 - the float is what is under test


def test_ordering_a_quantity_against_a_float_is_an_error() -> None:
    """ADR-0012: comparing with a float by order is rejected too."""
    with pytest.raises(FloatOperation):
        _ = Decimal("0.5") < 0.6


def test_float_trap_is_active_in_new_threads() -> None:
    """ADR-0012: the contexts created after importing the domain also trap floats."""
    raised: list[bool] = []

    def build_from_float() -> None:
        try:
            Decimal(0.1)  # noqa: RUF032 - the float is what is under test
            raised.append(False)
        except FloatOperation:
            raised.append(True)

    thread = threading.Thread(target=build_from_float)
    thread.start()
    thread.join()
    assert raised == [True]


@pytest.mark.parametrize("quantity", ["0", "0.25", "22.50", "22.500", "7"])
def test_valid_quantities_are_accepted(quantity: str) -> None:
    """ADR-0012: not negative and with 2 decimals at most; trailing zeros do not count."""
    validate_quantity(Decimal(quantity))


@pytest.mark.parametrize(
    ("quantity", "reason"),
    [
        ("0.125", "como mucho 2 decimales"),
        ("22.00000000000000000000000000001", "como mucho 2 decimales"),  # more digits than the context keeps
        ("1e999999999", "es demasiado grande"),  # cannot be rounded to the cent
        ("-0.01", "no puede ser negativa"),
        ("-1", "no puede ser negativa"),
        ("NaN", "tiene que ser un número"),
        ("Infinity", "tiene que ser un número"),
    ],
)
def test_invalid_quantities_say_why(quantity: str, reason: str) -> None:
    """ADR-0012, RNF-10: a rejected quantity explains the reason in Spanish."""
    with pytest.raises(InvalidQuantityError, match=reason):
        validate_quantity(Decimal(quantity))


@pytest.mark.parametrize(
    ("instant", "expected"),
    [
        (datetime(2026, 12, 8, 22, 59, tzinfo=UTC), date(2026, 12, 8)),
        (datetime(2026, 12, 8, 23, 30, tzinfo=UTC), date(2026, 12, 9)),
        (datetime(2026, 6, 30, 21, 59, tzinfo=UTC), date(2026, 6, 30)),
        (datetime(2026, 6, 30, 22, 30, tzinfo=UTC), date(2026, 7, 1)),
    ],
)
def test_contract_date_is_the_day_in_spain(instant: datetime, expected: date) -> None:
    """RF-29, ADR-0015: in winter and in summer, at 23:59 in Madrid it is still that day and at 00:30 it is already
    the next."""
    assert contract_date(instant) == expected


def test_contract_date_rejects_an_instant_without_time_zone() -> None:
    """RF-29: a naive datetime would make the date depend on the process time zone."""
    with pytest.raises(ValueError, match="time zone"):
        contract_date(datetime(2026, 12, 9, 0, 30))


def test_the_total_of_a_job_without_deliverables_is_zero() -> None:
    """RF-5, ADR-0014: the domain calculates the total, an exact quantity to the cent."""
    total = Job(ContractNumber(2026, 31)).total()
    assert isinstance(total, Decimal)
    assert str(total) == "0.00"


def test_the_total_of_a_job_whose_deliverables_have_no_work_orders_is_zero() -> None:
    """RF-5, ADR-0014: adding a deliverable does not change the total, because it has no work orders yet."""
    job = Job(ContractNumber(2026, 31))
    job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "Perspectiva peatonal interior a…", ()))
    total = job.total()
    assert isinstance(total, Decimal)
    assert str(total) == "0.00"


def _deliverable(*hours_and_rates: tuple[str, str]) -> Deliverable:
    """A deliverable with one work order per pair, with its hours and its rate."""
    lines = [
        EstimateLine(
            WorkOrder(f"140-{100 + position}", f"Orden {position}", Decimal(rate), position + 1), Decimal(hours)
        )
        for position, (hours, rate) in enumerate(hours_and_rates)
    ]
    return Deliverable("Perspectiva peatonal interior", "Perspectiva peatonal interior a…", estimate_lines=lines)


def test_the_amount_of_a_deliverable_adds_up_the_amounts_already_rounded() -> None:
    """RF-15, RF-17, CA-5, CA-6: two work orders of 0,33 h at 22,50 €/h are 7,43 € each (7,425 rounded up), and the
    deliverable 14,86 €, not 14,85 €, which is what rounding the exact sum would give."""
    deliverable = _deliverable(("0.33", "22.50"), ("0.33", "22.50"))

    assert [str(line.amount()) for line in deliverable.estimate_lines] == ["7.43", "7.43"]
    assert str(deliverable.amount()) == "14.86"


def test_the_amount_of_a_deliverable_with_the_hours_of_the_bathroom_4k_perspective() -> None:
    """RF-15, RF-17, CA-7: eight work orders at 22 €/h and the rendering, 8 h at 7 €/h, make 117,60 €."""
    hours = ["0.5", "0.3", "0.2", "0.5", "0.4", "0.2", "0.2", "0.5"]
    deliverable = _deliverable(*((each, "22.00") for each in hours), ("8", "7.00"))

    assert str(deliverable.amount()) == "117.60"


def test_the_amount_of_a_deliverable_without_hours_is_zero() -> None:
    """RF-17, RF-41: its work orders are there, but none has hours, and the zero is an exact quantity."""
    amount = _deliverable(("0", "22.00"), ("0", "7.00")).amount()

    assert isinstance(amount, Decimal)
    assert str(amount) == "0.00"


def test_the_amount_of_a_deliverable_without_work_orders_is_zero() -> None:
    """RF-17, RF-41: a deliverable that has no work orders is worth 0,00 €, an exact quantity."""
    amount = _deliverable().amount()

    assert isinstance(amount, Decimal)
    assert str(amount) == "0.00"


HUGE_HOURS = Decimal("1" + "0" * 25)


def test_the_amount_of_a_work_order_that_does_not_fit_is_a_quantity_error() -> None:
    """RF-15, RNF-3, ADR-0012: 10^25 hours at 22,00 €/h pass the check of the hours but their amount is 2,2 x 10^26,
    which does not fit in a Decimal with the cents. It is the error of the quantities, not one of the arithmetic."""
    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        work_order_amount(HUGE_HOURS, Decimal("22.00"))


def test_the_amount_of_a_work_order_is_never_calculated_from_a_rounded_product() -> None:
    """RF-15, RNF-3, ADR-0012: the exact product of these hours and rate has more digits than a Decimal keeps, so
    rounding it would round twice. It is rejected instead."""
    hours = Decimal("1000000000000000000000000.05")
    validate_quantity(hours)

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        work_order_amount(hours, Decimal("22.05"))


def test_the_largest_amounts_that_fit_are_calculated() -> None:
    """RF-15: there is no maximum of hours: the same hours at 7,00 €/h give an amount that fits, and it is exact."""
    amount = work_order_amount(HUGE_HOURS, Decimal("7.00"))

    assert str(amount) == "70000000000000000000000000.00"


def test_the_amount_of_a_deliverable_that_does_not_fit_is_a_quantity_error() -> None:
    """RF-17, RNF-3: each of two work orders of 7 x 10^25 € fits, but their sum does not, and it is not rounded."""
    deliverable = _deliverable(("1" + "0" * 25, "7.00"), ("1" + "0" * 25, "7.00"))

    assert [str(line.amount()) for line in deliverable.estimate_lines] == ["70000000000000000000000000.00"] * 2
    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        deliverable.amount()


def test_the_sum_of_amounts_is_exact_and_zero_without_amounts() -> None:
    """RF-17, ADR-0012: it adds without rounding again, and nothing to add is a zero with its two decimals."""
    assert str(sum_amounts([Decimal("7.43"), Decimal("7.43")])) == "14.86"
    assert str(sum_amounts([])) == "0.00"


def test_a_sum_that_would_lose_a_cent_is_rejected_even_with_negative_amounts() -> None:
    """RF-17, RNF-3, ADR-0012: the guarantee does not depend on the sign. The exact sum of these amounts is
    99999999999999999999999999,01, and a Decimal that rounded its partial sums would give ...99,00."""
    amounts = [Decimal("99999999999999999999999999.99"), Decimal("0.02"), Decimal("-1.00")]

    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        sum_amounts(amounts)


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        ("370.40", "77.78"),  # 77,784: the contract 20240024
        ("102.50", "21.53"),  # 21,525: half a cent goes up; to even it would be 21,52
        ("455.70", "95.70"),  # 95,697: the contract 20230023
        ("0.00", "0.00"),
    ],
)
def test_vat_is_21_percent_rounded_to_the_cent_with_half_a_cent_going_up(base: str, expected: str) -> None:
    """RF-17, RNF-3, ADR-0012: the VAT of a base is exact and keeps its cents, whatever they are."""
    result = vat(Decimal(base))
    assert isinstance(result, Decimal)
    assert str(result) == expected


@pytest.mark.parametrize(
    ("total", "expected"),
    [
        ("448.18", "224.09"),  # the contract 20240024
        ("124.03", "62.02"),  # 62,015 goes up
        ("0.01", "0.01"),  # 0,005 goes up
        ("0.05", "0.03"),  # 0,025 goes up; to even it would be 0,02
        ("0.00", "0.00"),
    ],
)
def test_deposit_is_half_the_total_rounded_to_the_cent_with_half_a_cent_going_up(total: str, expected: str) -> None:
    """RF-17, RNF-3, ADR-0012: the deposit is exact and keeps its cents, and half a cent goes up and not to even."""
    result = deposit(Decimal(total))
    assert isinstance(result, Decimal)
    assert str(result) == expected


@pytest.mark.parametrize(
    ("subtotal", "expected"),
    [
        ("370.40", "185.20"),  # the contract 20240024
        ("363.40", "181.70"),
        ("99.77", "49.89"),  # 49,885 goes up; to even it would be 49,88
        ("0.00", "0.00"),
    ],
)
def test_the_rush_surcharge_is_half_the_subtotal_rounded_to_the_cent_with_half_a_cent_going_up(
    subtotal: str, expected: str
) -> None:
    """RF-37, RNF-3, ADR-0012: the surcharge is exact and keeps its cents, and half a cent goes up and not to even."""
    result = rush_surcharge(Decimal(subtotal))
    assert isinstance(result, Decimal)
    assert str(result) == expected


@pytest.mark.parametrize("rule", [rush_surcharge, vat, deposit])
def test_an_amount_that_does_not_fit_gives_an_invalid_quantity_and_not_an_invalid_operation(
    rule: Callable[[Decimal], Decimal],
) -> None:
    """RF-17, RF-37, RNF-3: a base with so many digits that its surcharge, its VAT or its deposit cannot keep the cents
    is rejected with the error the designer reads, and not with the one of the arithmetic."""
    with pytest.raises(InvalidQuantityError):
        rule(Decimal("9" * 27 + ".99"))


@pytest.mark.parametrize(
    ("rule", "base"),
    [(rush_surcharge, "9" * 26 + ".99"), (vat, "9" * 25 + ".99"), (deposit, "9" * 26 + ".99")],
)
def test_an_amount_whose_product_would_be_rounded_twice_is_rejected(
    rule: Callable[[Decimal], Decimal], base: str
) -> None:
    """RF-17, RF-37, RNF-3, ADR-0012: the base fits with its cents, but its product by the rate has 29 digits, one more than a
    Decimal keeps, so rounding it to the cent would round twice: it is rejected and not rounded in silence."""
    with pytest.raises(InvalidQuantityError):
        rule(Decimal(base))


@pytest.mark.parametrize(
    ("hours", "expected"),
    [("33.2", 5), ("26.85", 4), ("8", 1), ("8.01", 2), ("32", 4), ("0", 0)],
)
def test_the_turnaround_is_the_hours_in_days_of_8_rounded_up(hours: str, expected: int) -> None:
    """RF-18, RNF-3, ADR-0012, CA-1, CA-2, CA-3, CA-4: 33,2 hours are 4,15 days and give 5, and a hundredth over whole
    days gives one more."""
    result = turnaround_days(Decimal(hours))
    assert isinstance(result, int)
    assert result == expected


@pytest.mark.parametrize(("turnaround", "expected"), [(5, 10), (0, 0)])
def test_the_time_for_revisions_is_twice_the_turnaround(turnaround: int, expected: int) -> None:
    """RF-19, CA-1, CA-4."""
    assert revision_days(turnaround) == expected


@pytest.mark.parametrize(
    ("day", "expected"),
    [(date(2027, 2, 1), date(2027, 3, 3)), (date(2027, 2, 2), date(2027, 3, 4))],
)
def test_a_quote_is_valid_for_30_days(day: date, expected: date) -> None:
    """RF-29: thirty calendar days from the date of the contract."""
    assert valid_until(day) == expected
