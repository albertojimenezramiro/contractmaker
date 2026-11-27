"""Genera en OUT_DIR los 20 PDF de la condición de RNF-4 para revisarlos a mano:
de 1 a 10 entregables, sin notas y con notas de 200 caracteres."""
import os
from pathlib import Path

from . import pdf
from .demo import encargo_demo

NOTA = ("Incluye mobiliario a medida, iluminación nocturna y dos variantes de acabado "
        "en madera de roble y nogal, según las referencias que aporta el cliente en su "
        "correo, con cielo de atardecer.")[:200]

salida = Path(os.environ.get("OUT_DIR", "salida")) / "variantes"
for n in range(1, 11):
    for etiqueta, notas in (("sin-notas", {}), ("con-notas", {i: NOTA for i in range(n)})):
        r = pdf.generar(encargo_demo(n_entregables=n), salida / f"{n:02d}-{etiqueta}.pdf", notas)
        print(f"{r.ruta.name}: {r.paginas} págs, {r.segundos:.2f} s, {r.defectos or 'sin defectos detectados'}")
