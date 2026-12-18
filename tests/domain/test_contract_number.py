"""The contract number: its year, its sequence, the number that follows and its 8-digit integer (RF-2)."""

import pytest

from contractmaker.domain.contract_number import ContractNumber


@pytest.mark.parametrize(
    ("last", "year", "expected"),
    [
        (None, 2026, ContractNumber(2026, 25)),
        (ContractNumber(2026, 25), 2026, ContractNumber(2026, 26)),
        (ContractNumber(2026, 26), 2027, ContractNumber(2027, 27)),
        (ContractNumber(2026, 31), 2026, ContractNumber(2026, 32)),
        (ContractNumber(2026, 32), 2027, ContractNumber(2027, 33)),
    ],
)
def test_next_contract_number(last: ContractNumber | None, year: int, expected: ContractNumber) -> None:
    """RF-2: the year plus a sequence that starts at 25 and does not restart with the year (CA-6, CA-7)."""
    assert ContractNumber.following(last, year) == expected


def test_the_integer_splits_into_year_and_sequence_and_back() -> None:
    """RF-2: 20260025 is the number 25 of 2026."""
    number = ContractNumber.from_int(20260025)
    assert number == ContractNumber(2026, 25)
    assert (number.year, number.sequence) == (2026, 25)
    assert int(number) == 20260025


def test_the_number_is_written_with_its_8_digits() -> None:
    """RF-2: the designer reads «20260025»."""
    assert str(ContractNumber(2026, 25)) == "20260025"


def test_numbers_are_ordered_by_year_and_then_sequence() -> None:
    """RF-2: the same order as the 8-digit integer."""
    assert ContractNumber(2026, 25) < ContractNumber(2027, 1)
    assert ContractNumber(2026, 25) < ContractNumber(2026, 26)


@pytest.mark.parametrize(("year", "sequence"), [(1000, 1), (9999, 9999)])
def test_the_limits_of_4_digits_are_accepted(year: int, sequence: int) -> None:
    """RF-2: the year and the sequence have 4 digits."""
    assert int(ContractNumber(year, sequence)) == year * 10_000 + sequence


@pytest.mark.parametrize(("year", "sequence"), [(999, 25), (10000, 25), (2026, 0), (2026, 10000)])
def test_a_year_or_a_sequence_out_of_4_digits_is_rejected(year: int, sequence: int) -> None:
    """RF-2: the year and the sequence have 4 digits."""
    with pytest.raises(ValueError, match="4 digits"):
        ContractNumber(year, sequence)


def test_no_number_follows_the_sequence_9999() -> None:
    """RF-2: the sequence has 4 digits, so there is no next number rather than a wrong one."""
    with pytest.raises(ValueError, match="4 digits"):
        ContractNumber.following(ContractNumber(2026, 9999), 2026)
