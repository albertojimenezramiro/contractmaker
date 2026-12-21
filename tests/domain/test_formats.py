"""Dates, "dd/mm/aaaa" and back, and amounts, "1.234,56 €", as the designer reads them (RF-43, RNF-10)."""

from datetime import date
from decimal import Decimal

import pytest

from contractmaker.domain.formats import InvalidDateError, format_amount, format_date, parse_date

INVALID_DATE_MESSAGE = "La fecha no existe. Escríbela como dd/mm/aaaa"
# "05/02/2027" in Arabic-Indic digits: Python's \d would accept them.
ARABIC_INDIC_DATE = "\u0660\u0665/\u0660\u0662/\u0662\u0660\u0662\u0667"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("05/02/2027", date(2027, 2, 5)),
        ("13/02/2027", date(2027, 2, 13)),
        ("29/02/2028", date(2028, 2, 29)),
        ("01/12/2026", date(2026, 12, 1)),
    ],
)
def test_the_day_comes_before_the_month(text: str, expected: date) -> None:
    """RF-43: "05/02/2027" is 5 February, never 2 May; a date before today is valid (CA-13)."""
    assert parse_date(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "29/02/2027",
        "31/02/2027",
        "mañana",
        "5/2/2027",
        "2027-02-05",
        "00/01/2027",
        ARABIC_INDIC_DATE,
        "05/02/27",
        "105/02/2027",
        "05/02/20271",
    ],
)
def test_a_date_that_does_not_exist_or_is_not_dd_mm_yyyy_is_rejected(text: str) -> None:
    """RF-43, RNF-10: the date is rejected with a message in Spanish that says how to write it (CA-12)."""
    with pytest.raises(InvalidDateError) as error:
        parse_date(text)
    assert str(error.value) == INVALID_DATE_MESSAGE


@pytest.mark.parametrize("text", ["", "   "])
def test_an_empty_date_is_none(text: str) -> None:
    """RF-1: the start date may be left empty, and one made only of spaces counts as empty (CA-5)."""
    assert parse_date(text) is None


def test_spaces_around_a_date_are_ignored() -> None:
    """RF-43: spaces at the ends do not make a valid date invalid."""
    assert parse_date(" 05/02/2027 ") == date(2027, 2, 5)


@pytest.mark.parametrize("text", ["05/02/2027", "13/02/2027", "29/02/2028", "01/12/2026", "01/01/0005"])
def test_a_formatted_date_reads_back_the_same(text: str) -> None:
    """RNF-10: a date is shown as "dd/mm/aaaa", the same text it is read from."""
    parsed = parse_date(text)
    assert parsed is not None
    assert format_date(parsed) == text


@pytest.mark.parametrize(
    ("value", "text"),
    [("0", "0,00 €"), ("1234.56", "1.234,56 €"), ("1234567.8", "1.234.567,80 €")],
)
def test_an_amount_is_written_the_spanish_way(value: str, text: str) -> None:
    """RNF-10: a dot for the thousands, a comma for the decimals, two decimals and the euro after a space."""
    assert format_amount(Decimal(value)) == text


@pytest.mark.parametrize("value", ["0.674", "0.675"], ids=["would round down", "would round up"])
def test_an_amount_that_is_not_rounded_to_the_cent_is_rejected(value: str) -> None:
    """RNF-10, ADR-0012: writing an amount never rounds it, so more than two decimals is an error."""
    with pytest.raises(ValueError, match="cent"):
        format_amount(Decimal(value))


@pytest.mark.parametrize("value", ["-0", "-0.00"])
def test_a_negative_zero_is_written_as_zero(value: str) -> None:
    """RNF-10: an amount of -0, which a calculation can leave behind, is written "0,00 €", never "-0,00 €"."""
    assert format_amount(Decimal(value)) == "0,00 €"


@pytest.mark.parametrize(
    "value",
    ["Infinity", "-Infinity", "NaN", "sNaN", "1E+30"],
    ids=["infinite", "negative infinite", "not a number", "signalling not a number", "too big to round"],
)
def test_an_amount_that_is_not_a_finite_number_to_the_cent_is_a_value_error(value: str) -> None:
    """RNF-10, ADR-0012: any amount that cannot be written fails with the same ValueError, not with InvalidOperation."""
    with pytest.raises(ValueError, match="cent"):
        format_amount(Decimal(value))
