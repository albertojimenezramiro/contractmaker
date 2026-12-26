"""Dates, "dd/mm/aaaa" and back, amounts, "1.234,56 €", hours, "0,7", and agreed days, "3", as the designer reads them (RF-38, RF-43, RNF-10)."""

from datetime import date
from decimal import Decimal

import pytest

from contractmaker.domain.calculation import InvalidDaysError, InvalidQuantityError
from contractmaker.domain.formats import (
    InvalidDateError,
    InvalidHoursError,
    InvalidRateError,
    format_amount,
    format_date,
    format_hours,
    format_rate,
    format_rate_field,
    format_total_hours,
    format_working_days,
    parse_date,
    parse_days,
    parse_hours,
    parse_rate,
)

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


@pytest.mark.parametrize(
    ("text", "hours"),
    [("0,7", "0.7"), ("8", "8"), ("0,25", "0.25"), (" 8 ", "8"), ("12,5", "12.5"), ("0", "0")],
)
def test_hours_are_read_with_a_decimal_comma(text: str, hours: str) -> None:
    """RF-14, RNF-10: digits with a comma and up to 2 decimals, and the spaces at the ends do not matter."""
    parsed = parse_hours(text)

    assert isinstance(parsed, Decimal)
    assert parsed == Decimal(hours)


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_hours_are_zero(text: str) -> None:
    """RF-41: a work order whose field is emptied is left without hours."""
    assert parse_hours(text) == Decimal(0)


@pytest.mark.parametrize(
    "text", ["0,333", "-1", "abc", "0.5", "1.000", ",5", "1,", "1,5,5", "٣", "1 000", "1e2", "NaN"]
)
def test_hours_written_any_other_way_are_rejected_with_how_to_write_them(text: str) -> None:
    """RF-14, RNF-10, CA-8: more than 2 decimals, a sign, letters, a dot and a missing integer part have one error,
    in Spanish, that says how to write them."""
    with pytest.raises(InvalidHoursError, match="coma") as error:
        parse_hours(text)

    assert str(error.value) == "Escribe las horas con coma y como mucho 2 decimales, por ejemplo 0,5"


def test_hours_that_are_too_big_are_rejected_with_the_message_of_the_quantities() -> None:
    """RF-14: they pass the format but do not fit in a Decimal, and say what validate_quantity says."""
    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        parse_hours("1" + "0" * 40)


@pytest.mark.parametrize(
    ("hours", "text"),
    [("8", "8"), ("0.7", "0,7"), ("0.25", "0,25"), ("0", ""), ("8.00", "8"), ("12.50", "12,5"), ("100", "100")],
)
def test_hours_are_written_with_a_comma_and_no_needless_zeros(hours: str, text: str) -> None:
    """RF-14, RNF-10: 8, 0,7 and 0,25, and nothing for no hours."""
    assert format_hours(Decimal(hours)) == text


@pytest.mark.parametrize("text", ["8", "0,7", "0,25", "12,5", "100"])
def test_written_hours_read_back_the_same(text: str) -> None:
    """RF-14: what the field shows is accepted again as it is."""
    assert format_hours(parse_hours(text)) == text


@pytest.mark.parametrize(
    ("rate", "text"),
    [("7.00", "7,00 €/h"), ("22.5", "22,50 €/h"), ("1234.56", "1.234,56 €/h"), ("0", "0,00 €/h")],
)
def test_a_rate_is_written_as_an_amount_per_hour(rate: str, text: str) -> None:
    """RF-16, RNF-10: the rate of a work order is read as "7,00 €/h"."""
    assert format_rate(Decimal(rate)) == text


@pytest.mark.parametrize(
    ("hours", "text"),
    [
        ("1", "1 hora"),
        ("1.00", "1 hora"),
        ("0.5", "0,5 horas"),
        ("1.5", "1,5 horas"),
        ("33.2", "33,2 horas"),
        ("26.85", "26,85 horas"),
        ("33.0", "33 horas"),
        ("0", "0 horas"),
    ],
)
def test_the_total_of_hours_is_written_with_its_singular_and_plural(hours: str, text: str) -> None:
    """RF-18, RF-21, RNF-10: a decimal comma, no needless zeros, and 0 is written, unlike in the field of hours."""
    assert format_total_hours(Decimal(hours)) == text


@pytest.mark.parametrize(("days", "text"), [(1, "1 día laborable"), (5, "5 días laborables"), (0, "0 días laborables")])
def test_working_days_are_written_with_their_singular_and_plural(days: int, text: str) -> None:
    """RF-18, RF-19, RNF-10: the turnaround and the time for revisions, in working days."""
    assert format_working_days(days) == text


@pytest.mark.parametrize(
    ("text", "rate"), [("22,50", "22.50"), ("0", "0"), ("30", "30"), (" 22 ", "22"), ("1234,5", "1234.5")]
)
def test_a_rate_is_read_with_a_decimal_comma(text: str, rate: str) -> None:
    """RF-16, RNF-10: digits with a comma and up to 2 decimals, and the spaces at the ends do not matter."""
    parsed = parse_rate(text)

    assert isinstance(parsed, Decimal)
    assert parsed == Decimal(rate)


@pytest.mark.parametrize("text", ["", "   ", "-1", "22,505", "abc", "22.5", "1.000", ",5", "22,", "1e2", "NaN"])
def test_a_rate_written_any_other_way_or_left_empty_is_rejected_with_how_to_write_it(text: str) -> None:
    """RF-16, RNF-10: unlike hours, a rate cannot be left empty."""
    with pytest.raises(InvalidRateError) as error:
        parse_rate(text)

    assert str(error.value) == "Escribe la tarifa con coma y como mucho 2 decimales, por ejemplo 22,50"


def test_a_rate_that_is_too_big_is_rejected_with_the_message_of_the_quantities() -> None:
    """RF-16: it passes the format but does not fit in a Decimal."""
    with pytest.raises(InvalidQuantityError, match="demasiado grande"):
        parse_rate("1" + "0" * 40)


@pytest.mark.parametrize(
    ("rate", "text"),
    [("22.00", "22,00"), ("22.5", "22,50"), ("30", "30,00"), ("0", "0,00"), ("-0", "0,00"), ("1234.56", "1234,56")],
)
def test_the_field_of_a_rate_shows_two_decimals_and_reads_back(rate: str, text: str) -> None:
    """RF-16, RNF-10: no separator of thousands, so that what the field shows is accepted again."""
    written = format_rate_field(Decimal(rate))

    assert written == text
    assert parse_rate(written) == Decimal(rate)


def test_the_field_of_a_rate_does_not_round() -> None:
    """RF-16, ADR-0012: writing a rate never rounds it."""
    with pytest.raises(ValueError, match="cent"):
        format_rate_field(Decimal("22.505"))


@pytest.mark.parametrize(("text", "days"), [("1", 1), ("3", 3), (" 12 ", 12), ("007", 7), ("9999", 9999)])
def test_agreed_days_are_read_as_a_whole_number(text: str, days: int) -> None:
    """RF-38: from 1 to 9999, without minding the spaces around it or the zeros before it."""
    assert parse_days(text) == days


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_agreed_days_are_none(text: str) -> None:
    """RF-38: an empty field agrees no turnaround, so that the calculated one counts."""
    assert parse_days(text) is None


@pytest.mark.parametrize("text", ["0", "000", "-1", "+3", "2,5", "2.5", "tres", "1 0", "1_0", "٣"])
def test_agreed_days_that_are_not_a_whole_number_of_days_are_rejected(text: str) -> None:
    """RF-38, RNF-10: with what is expected, in Spanish."""
    with pytest.raises(InvalidDaysError) as error:
        parse_days(text)
    assert str(error.value) == "Escribe un número entero de días, 1 o más"


@pytest.mark.parametrize("text", ["10000", "100000", "9" * 5000], ids=["10000", "100000", "5000 digits"])
def test_too_many_agreed_days_are_rejected_with_the_maximum(text: str) -> None:
    """RF-38, RNF-10: however long the text is."""
    with pytest.raises(InvalidDaysError) as error:
        parse_days(text)
    assert str(error.value) == "Escribe como mucho 9999 días"
