"""Dominio de la POC: sin dependencias de interfaz ni de guardado (ADR-0003).

Cálculos de RF-15, RF-17 y RF-18 con Decimal y ROUND_HALF_UP.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

CENTIMO = Decimal("0.01")
IVA = Decimal("0.21")
ANTICIPO = Decimal("0.50")
HORAS_DIA = Decimal("8")


def redondear(importe: Decimal) -> Decimal:
    return importe.quantize(CENTIMO, rounding=ROUND_HALF_UP)


def parse_decimal(texto: str) -> Decimal:
    """Acepta coma o punto decimal. Lanza ValueError si no es válido o es negativo."""
    try:
        valor = Decimal(texto.strip().replace(",", "."))
    except Exception as exc:  # decimal.InvalidOperation
        raise ValueError(f"No es un número: {texto!r}") from exc
    if not valor.is_finite() or valor < 0:
        raise ValueError(f"Número no válido: {texto!r}")
    if valor != valor.quantize(CENTIMO):
        raise ValueError(f"Más de 2 decimales: {texto!r}")
    return valor


@dataclass
class Orden:
    codigo: str
    descripcion: str
    horas: Decimal
    tarifa: Decimal

    @property
    def importe(self) -> Decimal:
        return redondear(self.horas * self.tarifa)


@dataclass
class Entregable:
    nombre: str
    ordenes: list[Orden] = field(default_factory=list)

    @property
    def importe(self) -> Decimal:
        return sum((o.importe for o in self.ordenes), Decimal("0"))

    @property
    def horas(self) -> Decimal:
        return sum((o.horas for o in self.ordenes), Decimal("0"))


@dataclass(frozen=True)
class Totales:
    subtotal: Decimal
    iva: Decimal
    total: Decimal
    anticipo: Decimal
    ultimo_pago: Decimal
    horas: Decimal
    plazo_dias: int


@dataclass
class Encargo:
    numero: str
    cliente: str
    entregables: list[Entregable] = field(default_factory=list)

    def totales(self) -> Totales:
        subtotal = sum((e.importe for e in self.entregables), Decimal("0"))
        iva = redondear(subtotal * IVA)
        total = subtotal + iva
        anticipo = redondear(total * ANTICIPO)
        horas = sum((e.horas for e in self.entregables), Decimal("0"))
        plazo = int((horas / HORAS_DIA).to_integral_value(rounding=ROUND_CEILING))
        return Totales(subtotal, iva, total, anticipo, total - anticipo, horas, plazo)
