"""Vista del encargo: se compone juntando componentes, sin pintar la pantalla entera
en un script (ADR-0003). Coordina dominio, guardado y PDF.
"""
from __future__ import annotations

import time
from pathlib import Path

from nicegui import run, ui

from . import pdf
from .domain import Encargo
from .store import EncargoStore
from .ui_components import PanelTotales, TarjetaEntregable


class VistaEncargo:
    def __init__(self, encargo: Encargo, store: EncargoStore, salida: Path) -> None:
        self.encargo = encargo
        self.store = store
        self.salida = salida
        with ui.column().classes("w-full max-w-5xl mx-auto"):
            with ui.row().classes("w-full items-center"):
                ui.label(f"Encargo {encargo.numero} · {encargo.cliente}").classes("text-xl grow")
                ui.button("Generar PDF", on_click=self.generar_pdf).mark("generar")
            self.totales = PanelTotales()
            self.estado_pdf = ui.label().mark("estado-pdf")
            for i, entregable in enumerate(encargo.entregables):
                TarjetaEntregable(entregable, i, self.cambio_confirmado)
        self.totales.pintar(encargo.totales())

    def cambio_confirmado(self) -> None:
        inicio = time.perf_counter()
        self.store.guardar(self.encargo)
        self.totales.pintar(self.encargo.totales(), (time.perf_counter() - inicio) * 1000)

    async def generar_pdf(self) -> None:
        self.estado_pdf.text = "Generando PDF…"
        destino = self.salida / f"{self.encargo.numero} - {self.encargo.cliente}.pdf"
        r = await run.io_bound(pdf.generar, self.encargo, destino)
        defectos = "; ".join(r.defectos) or "sin defectos detectados"
        self.estado_pdf.text = (f"PDF generado en {r.segundos:.2f} s, {r.paginas} páginas, "
                                f"{defectos}: {r.ruta.name}")
