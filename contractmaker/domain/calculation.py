"""The only place of the application that rounds and applies the calculation rules (ADR-0012).

Quantities are Decimal. Importing this module makes building one from a float, or ordering one
against a float, an error.
"""

from collections.abc import Iterable
from datetime import date, datetime, timedelta
from decimal import (
    ROUND_CEILING,
    ROUND_HALF_UP,
    Decimal,
    DefaultContext,
    FloatOperation,
    Inexact,
    InvalidOperation,
    getcontext,
    localcontext,
)
from zoneinfo import ZoneInfo

# DefaultContext covers the contexts created from now on; getcontext(), the one already in use.
DefaultContext.traps[FloatOperation] = True
getcontext().traps[FloatOperation] = True

VAT_RATE = Decimal("0.21")
RUSH_SURCHARGE_RATE = Decimal("0.50")
DEPOSIT_RATE = Decimal("0.50")
CENT = Decimal("0.01")
HOURS_PER_WORKING_DAY = Decimal(8)
VALIDITY_DAYS = 30
# Far beyond any real deadline, and well within what the database can keep.
MAX_AGREED_DAYS = 9999

CONTRACT_TIME_ZONE = ZoneInfo("Europe/Madrid")


_TOO_BIG = "es demasiado grande"


class InvalidQuantityError(ValueError):
    """A quantity or an amount that cannot be accepted or calculated exactly: hours, a rate or an amount of money.

    The message is in Spanish: the designer reads it.
    """


class InvalidDaysError(ValueError):
    """A number of days that cannot be agreed. The message is in Spanish: the designer reads it."""


NOT_WHOLE_DAYS = "Escribe un número entero de días, 1 o más"


def round_to_cent(value: Decimal) -> Decimal:
    """Round to the cent, with half a cent going up."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def work_order_amount(hours: Decimal, rate: Decimal) -> Decimal:
    """Amount of a work order: hours by rate, rounded to the cent.

    Raises InvalidQuantityError if the amount cannot be calculated exactly: the product has more digits than a Decimal
    keeps, so rounding it would round twice, or the rounded amount does not fit with its cents.
    """
    return _rounded_product(hours, rate)


def rush_surcharge(subtotal: Decimal) -> Decimal:
    """Rush surcharge of a subtotal: its RUSH_SURCHARGE_RATE, rounded to the cent (RF-37).

    Raises InvalidQuantityError if the surcharge cannot be calculated exactly, like work_order_amount.
    """
    return _rounded_product(subtotal, RUSH_SURCHARGE_RATE)


def vat(base: Decimal) -> Decimal:
    """VAT of a base: its VAT_RATE, rounded to the cent (RF-17).

    Raises InvalidQuantityError if the VAT cannot be calculated exactly, like work_order_amount.
    """
    return _rounded_product(base, VAT_RATE)


def deposit(total: Decimal) -> Decimal:
    """Deposit of a total: its DEPOSIT_RATE, rounded to the cent (RF-17). What is left to pay is the total minus it.

    Raises InvalidQuantityError if the deposit cannot be calculated exactly, like work_order_amount.
    """
    return _rounded_product(total, DEPOSIT_RATE)


def _rounded_product(factor: Decimal, other: Decimal) -> Decimal:
    with localcontext() as context:
        context.traps[Inexact] = True
        try:
            product = factor * other
        except Inexact:
            raise InvalidQuantityError(_TOO_BIG) from None
    return _fit_to_cent(product)


def sum_amounts(amounts: Iterable[Decimal]) -> Decimal:
    """Sum of amounts that are already rounded to the cent, which is not rounded again (RF-17).

    Raises InvalidQuantityError if the sum does not fit with its cents, or if adding the amounts would round a partial
    sum and lose a cent, whatever their signs.
    """
    # Outside the context: the amounts may be calculated while they are read, and rounding them is expected.
    values = list(amounts)
    with localcontext() as context:
        context.traps[Inexact] = True
        try:
            total = sum(values, round_to_cent(Decimal(0)))
        except Inexact:
            raise InvalidQuantityError(_TOO_BIG) from None
    return _fit_to_cent(total)


def _fit_to_cent(value: Decimal) -> Decimal:
    try:
        return round_to_cent(value)
    except InvalidOperation:
        raise InvalidQuantityError(_TOO_BIG) from None


def turnaround_days(total_hours: Decimal) -> int:
    """Working days to do a job of those hours: a day is HOURS_PER_WORKING_DAY, and a part of one counts as a whole day
    (RF-18, ADR-0012)."""
    return int((total_hours / HOURS_PER_WORKING_DAY).to_integral_value(rounding=ROUND_CEILING))


def revision_days(turnaround_days: int) -> int:
    """Working days in which the client can ask for changes: twice those of the turnaround (RF-19)."""
    return 2 * turnaround_days


def validate_agreed_days(days: int) -> None:
    """Check the days agreed with a client: from 1 to MAX_AGREED_DAYS (RF-20, RF-38)."""
    if days < 1:
        raise InvalidDaysError(NOT_WHOLE_DAYS)
    if days > MAX_AGREED_DAYS:
        raise InvalidDaysError(f"Escribe como mucho {MAX_AGREED_DAYS} días")


def validate_quantity(value: Decimal) -> None:
    """Check hours or a rate, wherever they come from: not negative and with 2 decimals at most."""
    if not value.is_finite():
        raise InvalidQuantityError("tiene que ser un número")
    if value < 0:
        raise InvalidQuantityError("no puede ser negativa")
    try:
        rounded = round_to_cent(value)
    except InvalidOperation:
        raise InvalidQuantityError(_TOO_BIG) from None
    # Not normalize(): it rounds to the context precision first, and would hide decimals beyond it.
    if value != rounded:
        raise InvalidQuantityError("admite como mucho 2 decimales")


def contract_date(instant: datetime) -> date:
    """Day in Spain at the given instant, whatever time zone the instant is expressed in (RF-29)."""
    if instant.utcoffset() is None:
        raise ValueError("the instant needs a time zone")
    return instant.astimezone(CONTRACT_TIME_ZONE).date()


def valid_until(contract_date: date) -> date:
    """Last day the quote of a contract of that date holds: VALIDITY_DAYS calendar days later (RF-29)."""
    return contract_date + timedelta(days=VALIDITY_DAYS)
