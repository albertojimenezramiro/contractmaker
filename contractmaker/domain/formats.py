"""Dates, "dd/mm/aaaa", amounts, "1.234,56 €", hours, "0,7", rates, "22,50", and working days, "3" or "3 días laborables", as
the designer reads them (RNF-10).
For the UI and the PDF."""

import re
from datetime import date
from decimal import Decimal, InvalidOperation

from contractmaker.domain.calculation import (
    MAX_AGREED_DAYS,
    NOT_WHOLE_DAYS,
    InvalidDaysError,
    round_to_cent,
    validate_agreed_days,
    validate_quantity,
)

# [0-9] and not \d, which in Python also matches the digits of other scripts.
_DATE_PATTERN = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")
# Hours and rates, as they are typed in their fields.
_QUANTITY_PATTERN = re.compile(r"[0-9]+(?:,[0-9]{1,2})?")
_DAYS_PATTERN = re.compile(r"[0-9]+")
# Python groups the thousands with a comma and marks the decimals with a dot: Spanish does the opposite.
_SPANISH_SEPARATORS = str.maketrans(",.", ".,")


class InvalidDateError(ValueError):
    """A date that does not exist or is not written as "dd/mm/aaaa". The message is in Spanish: the designer reads it."""

    def __init__(self) -> None:
        super().__init__("La fecha no existe. Escríbela como dd/mm/aaaa")


class InvalidHoursError(ValueError):
    """Hours not written with a decimal comma and 2 decimals at most. The message is in Spanish: the designer reads it."""

    def __init__(self) -> None:
        super().__init__("Escribe las horas con coma y como mucho 2 decimales, por ejemplo 0,5")


class InvalidRateError(ValueError):
    """A rate left empty, or not written with a decimal comma and 2 decimals at most. The message is in Spanish: the
    designer reads it."""

    def __init__(self) -> None:
        super().__init__("Escribe la tarifa con coma y como mucho 2 decimales, por ejemplo 22,50")


def parse_date(text: str) -> date | None:
    """The date written as "dd/mm/aaaa", day first, or None if the text is empty or only spaces (RF-43)."""
    stripped = text.strip()
    if not stripped:
        return None
    match = _DATE_PATTERN.fullmatch(stripped)
    if match is None:
        raise InvalidDateError
    day, month, year = (int(part) for part in match.groups())
    try:
        return date(year, month, day)
    except ValueError:
        raise InvalidDateError from None


def format_date(value: date) -> str:
    """The date as "dd/mm/aaaa"."""
    # Not strftime: on Linux %Y does not pad years below 1000 to 4 digits.
    return f"{value.day:02d}/{value.month:02d}/{value.year:04d}"


def format_amount(value: Decimal) -> str:
    """The amount as "1.234,56 €", and a negative zero as "0,00 €".

    It does not round (ADR-0012): an amount that is not finite, is too big to round or has a fraction of a cent is a
    ValueError, not something to hide.
    """
    try:
        rounded = round_to_cent(value)
    except InvalidOperation:
        raise ValueError(f"the amount {value} is not a finite number that can be rounded to the cent") from None
    # NaN is not equal to itself, so it is rejected here too.
    if value != rounded:
        raise ValueError(f"the amount {value} is not rounded to the cent")
    if not value:
        # -0 compares equal to 0 but would be written with its sign.
        value = Decimal(0)
    # Not the locale module: it depends on the system where the application runs.
    return f"{value:,.2f}".translate(_SPANISH_SEPARATORS) + " €"


def parse_hours(text: str) -> Decimal:
    """The hours written with a decimal comma and 2 decimals at most, "0,7", or 0 if the text is empty or only spaces
    (RF-14, RF-41).

    The format is checked before converting, so that a dot or a sign never goes through Decimal. Raises
    InvalidHoursError, and InvalidQuantityError if the hours do not fit in a Decimal.
    """
    stripped = text.strip()
    if not stripped:
        return Decimal(0)
    if _QUANTITY_PATTERN.fullmatch(stripped) is None:
        raise InvalidHoursError
    hours = Decimal(stripped.replace(",", "."))
    validate_quantity(hours)
    return hours


def parse_rate(text: str) -> Decimal:
    """The rate written with a decimal comma and 2 decimals at most, "22,50" (RF-16). Unlike hours, it cannot be empty.

    Raises InvalidRateError, and InvalidQuantityError if the rate does not fit in a Decimal.
    """
    stripped = text.strip()
    if _QUANTITY_PATTERN.fullmatch(stripped) is None:
        raise InvalidRateError
    rate = Decimal(stripped.replace(",", "."))
    validate_quantity(rate)
    return rate


def format_rate_field(rate: Decimal) -> str:
    """The rate as its field shows it, "1234,50": 2 decimals and no separator of thousands, so that parse_rate reads it
    back. Like format_amount, it does not round."""
    return format_amount(rate).removesuffix(" €").replace(".", "")


def format_rate(rate: Decimal) -> str:
    """The rate of a work order as "7,00 €/h". Like format_amount, it does not round."""
    return f"{format_amount(rate)}/h"


def format_hours(hours: Decimal) -> str:
    """The hours as "0,7", with no needless zeros and nothing for no hours, so that parse_hours reads them back."""
    if not hours:
        return ""
    text = f"{hours:f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",")


def format_total_hours(hours: Decimal) -> str:
    """The total of hours as "33,2 horas" or "1 hora". Unlike format_hours, the text of a field, it writes 0."""
    unit = "hora" if hours == 1 else "horas"
    return f"{format_hours(hours) or '0'} {unit}"


def parse_days(text: str) -> int | None:
    """The working days agreed with a client, written as a whole number, or None if the text is empty or only spaces
    (RF-38).

    Raises InvalidDaysError if it is not a whole number from 1 to MAX_AGREED_DAYS.
    """
    stripped = text.strip()
    if not stripped:
        return None
    if _DAYS_PATTERN.fullmatch(stripped) is None:
        raise InvalidDaysError(NOT_WHOLE_DAYS)
    # int() refuses a very long text. One digit more than the maximum is already too many days, whatever follows.
    digits = stripped.lstrip("0")[: len(str(MAX_AGREED_DAYS)) + 1]
    days = int(digits or "0")
    validate_agreed_days(days)
    return days


def format_working_days(days: int) -> str:
    """A number of working days as "5 días laborables" or "1 día laborable"."""
    unit = "día laborable" if days == 1 else "días laborables"
    return f"{days} {unit}"
