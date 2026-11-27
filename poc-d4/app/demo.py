"""Encargo de demostración: 10 entregables × 12 órdenes (condición de RNF-5)."""
from __future__ import annotations

from decimal import Decimal

from .domain import Encargo, Entregable, Orden

ENTREGABLES = ["Planta", "Alzado norte", "Alzado sur", "Sección A", "Sección B",
               "Perspectiva salón", "Perspectiva cocina", "Perspectiva dormitorio",
               "Vista aérea", "Maqueta 3D"]


def encargo_demo(n_entregables: int = 10, n_ordenes: int = 12) -> Encargo:
    entregables = []
    for i, nombre in enumerate(ENTREGABLES[:n_entregables]):
        ordenes = [
            Orden(
                codigo=f"140-{100 + j}",
                descripcion=f"Orden de trabajo {100 + j}",
                horas=Decimal(f"{(i + j) % 5 + 0.25:.2f}"),
                tarifa=Decimal("22.50") if j % 2 else Decimal("22"),
            )
            for j in range(n_ordenes)
        ]
        entregables.append(Entregable(nombre, ordenes))
    return Encargo("20260099", "Leocadio Fernández Farias", entregables)
