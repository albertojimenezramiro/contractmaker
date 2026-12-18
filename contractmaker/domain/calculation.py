"""The only place of the application that rounds and applies the calculation rules (ADR-0012).

Quantities are Decimal. Importing this module makes building one from a float, or ordering one
against a float, an error.
"""

from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, DefaultContext, FloatOperation, InvalidOperation, getcontext
from zoneinfo import ZoneInfo

from contractmaker.domain.job import Job

# DefaultContext covers the contexts created from now on; getcontext(), the one already in use.
DefaultContext.traps[FloatOperation] = True
getcontext().traps[FloatOperation] = True

VAT_RATE = Decimal("0.21")
RUSH_SURCHARGE_RATE = Decimal("0.50")
DEPOSIT_RATE = Decimal("0.50")
CENT = Decimal("0.01")

CONTRACT_TIME_ZONE = ZoneInfo("Europe/Madrid")
FIRST_SEQUENCE_NUMBER = 25


class InvalidQuantityError(ValueError):
    """Hours or a rate that cannot be accepted. The message is in Spanish: the designer reads it."""


def round_to_cent(value: Decimal) -> Decimal:
    """Round to the cent, with half a cent going up."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def work_order_amount(hours: Decimal, rate: Decimal) -> Decimal:
    """Amount of a work order: hours by rate, rounded to the cent."""
    return round_to_cent(hours * rate)


def job_total(job: Job) -> Decimal:
    """Total of a job, VAT included, calculated every time it is asked for and never stored (ADR-0014).

    A job has no deliverables yet, so there is nothing to add up.
    """
    return round_to_cent(Decimal(0))


def validate_quantity(value: Decimal) -> None:
    """Check hours or a rate, wherever they come from: not negative and with 2 decimals at most."""
    if not value.is_finite():
        raise InvalidQuantityError("tiene que ser un número")
    if value < 0:
        raise InvalidQuantityError("no puede ser negativa")
    try:
        rounded = round_to_cent(value)
    except InvalidOperation:
        raise InvalidQuantityError("es demasiado grande") from None
    # Not normalize(): it rounds to the context precision first, and would hide decimals beyond it.
    if value != rounded:
        raise InvalidQuantityError("admite como mucho 2 decimales")


def next_contract_number(last: int | None, year: int) -> int:
    """Contract number of a new job: the year and a 4-digit sequence that continues across years (RF-2)."""
    sequence = FIRST_SEQUENCE_NUMBER if last is None else last % 10_000 + 1
    return year * 10_000 + sequence


def contract_date(instant: datetime) -> date:
    """Day in Spain at the given instant, whatever time zone the instant is expressed in (RF-29)."""
    if instant.utcoffset() is None:
        raise ValueError("the instant needs a time zone")
    return instant.astimezone(CONTRACT_TIME_ZONE).date()
