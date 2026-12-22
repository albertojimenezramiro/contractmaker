"""The only place of the application that rounds and applies the calculation rules (ADR-0012).

Quantities are Decimal. Importing this module makes building one from a float, or ordering one
against a float, an error.
"""

from collections.abc import Iterable
from datetime import date, datetime
from decimal import (
    ROUND_HALF_UP,
    Decimal,
    DefaultContext,
    FloatOperation,
    Inexact,
    InvalidOperation,
    getcontext,
    localcontext,
)
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

if TYPE_CHECKING:
    # Only for the annotations: job.py imports this module.
    from contractmaker.domain.job import Job

# DefaultContext covers the contexts created from now on; getcontext(), the one already in use.
DefaultContext.traps[FloatOperation] = True
getcontext().traps[FloatOperation] = True

VAT_RATE = Decimal("0.21")
RUSH_SURCHARGE_RATE = Decimal("0.50")
DEPOSIT_RATE = Decimal("0.50")
CENT = Decimal("0.01")

CONTRACT_TIME_ZONE = ZoneInfo("Europe/Madrid")


_TOO_BIG = "es demasiado grande"


class InvalidQuantityError(ValueError):
    """Hours or a rate that cannot be accepted. The message is in Spanish: the designer reads it."""


def round_to_cent(value: Decimal) -> Decimal:
    """Round to the cent, with half a cent going up."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def work_order_amount(hours: Decimal, rate: Decimal) -> Decimal:
    """Amount of a work order: hours by rate, rounded to the cent.

    Raises InvalidQuantityError if the amount cannot be calculated exactly: the product has more digits than a Decimal
    keeps, so rounding it would round twice, or the rounded amount does not fit with its cents.
    """
    return _rounded_product(hours, rate)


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


def job_total(job: Job) -> Decimal:
    """Total of a job, VAT included, calculated every time it is asked for and never stored (ADR-0014).

    Until the subtotal, the VAT and the payments exist, it is always 0,00 €.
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
        raise InvalidQuantityError(_TOO_BIG) from None
    # Not normalize(): it rounds to the context precision first, and would hide decimals beyond it.
    if value != rounded:
        raise InvalidQuantityError("admite como mucho 2 decimales")


def contract_date(instant: datetime) -> date:
    """Day in Spain at the given instant, whatever time zone the instant is expressed in (RF-29)."""
    if instant.utcoffset() is None:
        raise ValueError("the instant needs a time zone")
    return instant.astimezone(CONTRACT_TIME_ZONE).date()
