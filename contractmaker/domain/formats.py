"""Dates, "dd/mm/aaaa", and amounts, "1.234,56 €", as the designer reads them (RNF-10). For the UI and the PDF."""

import re
from datetime import date
from decimal import Decimal, InvalidOperation

from contractmaker.domain.calculation import round_to_cent

# [0-9] and not \d, which in Python also matches the digits of other scripts.
_DATE_PATTERN = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")
# Python groups the thousands with a comma and marks the decimals with a dot: Spanish does the opposite.
_SPANISH_SEPARATORS = str.maketrans(",.", ".,")


class InvalidDateError(ValueError):
    """A date that does not exist or is not written as "dd/mm/aaaa". The message is in Spanish: the designer reads it."""

    def __init__(self) -> None:
        super().__init__("La fecha no existe. Escríbela como dd/mm/aaaa")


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
