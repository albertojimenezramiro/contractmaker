"""Guardado de la POC detrás de una interfaz (ADR-0003).

Es un sustituto: la persistencia real la decide D-5. Aquí solo sirve para comprobar que
cada cambio confirmado llega a disco al salir del campo.
"""
from __future__ import annotations

import json
import os
from decimal import Decimal
from pathlib import Path
from typing import Protocol

from .domain import Encargo, Entregable, Orden


class EncargoStore(Protocol):
    def guardar(self, encargo: Encargo) -> None: ...
    def cargar(self) -> Encargo | None: ...


class JsonStore:
    def __init__(self, ruta: Path) -> None:
        self.ruta = ruta
        self.guardados = 0

    def guardar(self, encargo: Encargo) -> None:
        datos = {
            "numero": encargo.numero,
            "cliente": encargo.cliente,
            "entregables": [
                {
                    "nombre": e.nombre,
                    "ordenes": [
                        {"codigo": o.codigo, "descripcion": o.descripcion,
                         "horas": str(o.horas), "tarifa": str(o.tarifa)}
                        for o in e.ordenes
                    ],
                }
                for e in encargo.entregables
            ],
        }
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.ruta.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.ruta)
        self.guardados += 1

    def cargar(self) -> Encargo | None:
        if not self.ruta.exists():
            return None
        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        return Encargo(
            numero=datos["numero"],
            cliente=datos["cliente"],
            entregables=[
                Entregable(
                    nombre=e["nombre"],
                    ordenes=[Orden(o["codigo"], o["descripcion"], Decimal(o["horas"]),
                                   Decimal(o["tarifa"])) for o in e["ordenes"]],
                )
                for e in datos["entregables"]
            ],
        )


class MemoryStore:
    def __init__(self) -> None:
        self.ultimo: Encargo | None = None
        self.guardados = 0

    def guardar(self, encargo: Encargo) -> None:
        self.ultimo = encargo
        self.guardados += 1

    def cargar(self) -> Encargo | None:
        return self.ultimo
