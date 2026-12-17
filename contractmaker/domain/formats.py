"""Dates as the designer writes and reads them, "dd/mm/aaaa" (RNF-10). The UI and the PDF both use them."""

import re
from datetime import date

# [0-9] and not \d, which in Python also matches the digits of other scripts.
_DATE_PATTERN = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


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
