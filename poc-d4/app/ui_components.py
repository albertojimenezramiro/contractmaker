"""Componentes de interfaz reutilizables (ADR-0003): cada clase pinta una pieza aislada y
avisa hacia arriba de los cambios confirmados. No calculan ni guardan nada.
"""
from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal

from nicegui import ui

from .domain import Entregable, Orden, Totales, parse_decimal


def eur(valor: Decimal) -> str:
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{texto} €"


def num(valor: Decimal) -> str:
    return f"{valor:.2f}".replace(".", ",")


class FilaOrden(ui.row):
    """Una orden de un entregable: horas editables, importe calculado."""

    def __init__(self, orden: Orden, marca: str, al_confirmar: Callable[[], None]) -> None:
        super().__init__(wrap=False)
        self.orden = orden
        self._al_confirmar = al_confirmar
        self.classes("items-center gap-3 w-full")
        with self:
            ui.label(orden.codigo).classes("w-16 font-mono")
            ui.label(orden.descripcion).classes("grow")
            ui.label(f"{eur(orden.tarifa)}/h").classes("w-24 text-right")
            self.horas = (ui.input(value=num(orden.horas)).props("dense outlined")
                          .classes("w-20").mark(f"horas-{marca}"))
            self.horas.on("blur", self._confirmar)
            self.importe = ui.label(eur(orden.importe)).classes("w-24 text-right") \
                .mark(f"importe-{marca}")

    def _confirmar(self) -> None:
        try:
            nuevas = parse_decimal(self.horas.value or "")
        except ValueError as exc:
            ui.notify(str(exc), type="negative")
            self.horas.value = num(self.orden.horas)
            return
        if nuevas == self.orden.horas:
            return
        self.orden.horas = nuevas
        self.horas.value = num(nuevas)
        self.importe.text = eur(self.orden.importe)
        self._al_confirmar()


class TarjetaEntregable(ui.card):
    """Un entregable: cabecera con sus horas e importe, y una FilaOrden por orden."""

    def __init__(self, entregable: Entregable, indice: int,
                 al_confirmar: Callable[[], None]) -> None:
        super().__init__()
        self.entregable = entregable
        self._al_confirmar = al_confirmar
        self.classes("w-full")
        with self:
            with ui.row().classes("w-full items-baseline"):
                ui.label(entregable.nombre).classes("text-lg font-bold grow")
                self.resumen = ui.label().mark(f"resumen-{indice}")
            for orden in entregable.ordenes:
                FilaOrden(orden, f"{indice}-{orden.codigo}", self._fila_confirmada)
        self._pintar_resumen()

    def _pintar_resumen(self) -> None:
        self.resumen.text = f"{num(self.entregable.horas)} h · {eur(self.entregable.importe)}"

    def _fila_confirmada(self) -> None:
        self._pintar_resumen()
        self._al_confirmar()


class PanelTotales(ui.card):
    """Totales del encargo (RF-17, RF-18)."""

    def __init__(self) -> None:
        super().__init__()
        self.classes("w-full sticky top-0 z-10")
        with self, ui.row().classes("gap-6"):
            self.subtotal = ui.label().mark("subtotal")
            self.iva = ui.label().mark("iva")
            self.total = ui.label().mark("total").classes("font-bold")
            self.anticipo = ui.label().mark("anticipo")
            self.plazo = ui.label().mark("plazo")
            self.medida = ui.label().classes("text-gray-500").mark("medida")

    def pintar(self, t: Totales, ms: float | None = None) -> None:
        self.subtotal.text = f"Subtotal {eur(t.subtotal)}"
        self.iva.text = f"IVA {eur(t.iva)}"
        self.total.text = f"Total {eur(t.total)}"
        self.anticipo.text = f"Anticipo {eur(t.anticipo)} · Último pago {eur(t.ultimo_pago)}"
        self.plazo.text = f"{num(t.horas)} h · {t.plazo_dias} días laborables"
        if ms is not None:
            self.medida.text = f"(servidor: {ms:.1f} ms en recalcular y guardar)"
