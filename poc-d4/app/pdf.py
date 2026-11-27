"""Pregunta 3 de la POC: plantilla HTML con Jinja2 → PDF con WeasyPrint (D-11).

`comprobar_maquetacion` revisa de forma automática dos defectos de RNF-4 sobre la
maquetación ya calculada: el presupuesto partido entre páginas y un título de cláusula
solo al final de una página. La revisión visual sigue siendo la medida del PRD.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

from .domain import Encargo
from .ui_components import eur, num

PLANTILLAS = Path(__file__).parent / "templates"
_env = Environment(loader=FileSystemLoader(PLANTILLAS), autoescape=select_autoescape())
_env.filters["eur"] = eur
_env.filters["num"] = num


@dataclass
class Resultado:
    ruta: Path
    paginas: int
    segundos: float
    defectos: list[str]


def html_contrato(encargo: Encargo, notas: dict[int, str] | None = None) -> str:
    return _env.get_template("contrato.html.j2").render(
        encargo=encargo, t=encargo.totales(), notas=notas or {},
    )


def generar(encargo: Encargo, destino: Path, notas: dict[int, str] | None = None) -> Resultado:
    inicio = time.perf_counter()
    documento = HTML(string=html_contrato(encargo, notas), base_url=str(PLANTILLAS)).render()
    destino.parent.mkdir(parents=True, exist_ok=True)
    documento.write_pdf(destino)
    segundos = time.perf_counter() - inicio
    return Resultado(destino, len(documento.pages), segundos, comprobar_maquetacion(documento))


def _recorrer(caja, pagina, encontrados):
    elemento = getattr(caja, "element", None)
    if elemento is not None:
        encontrados.append((pagina, caja, elemento))
    for hija in getattr(caja, "children", []) or []:
        _recorrer(hija, pagina, encontrados)


def comprobar_maquetacion(documento) -> list[str]:
    cajas = []
    for n, pagina in enumerate(documento.pages, start=1):
        _recorrer(pagina._page_box, n, cajas)  # API interna de WeasyPrint: válida para la POC

    defectos = []
    paginas_presupuesto = {n for n, _, el in cajas if el.get("id") == "presupuesto"}
    if len(paginas_presupuesto) > 1:
        defectos.append(f"Presupuesto partido entre las páginas {sorted(paginas_presupuesto)}")
    paginas_titulo = {n for n, _, el in cajas if el.get("id") == "titulo-presupuesto"}
    if paginas_presupuesto and paginas_titulo and min(paginas_presupuesto) not in paginas_titulo:
        defectos.append(f"Título del presupuesto en la página {min(paginas_titulo)} "
                        f"y la tabla en la {min(paginas_presupuesto)}")

    # Un título es huérfano si es lo último con contenido en su página.
    ultimo_por_pagina: dict[int, str] = {}
    for n, _, el in cajas:
        if el.tag in ("h2", "p", "li", "table", "div", "img"):
            ultimo_por_pagina[n] = el.tag if el.tag != "h2" else f"h2:{el.text}"
    for n, ultimo in ultimo_por_pagina.items():
        if ultimo.startswith("h2:") and n < len(documento.pages):
            defectos.append(f"Título solo al final de la página {n}: {ultimo[3:]}")
    return defectos
