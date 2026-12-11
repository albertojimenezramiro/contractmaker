"""Throwaway proof of concept for I0-T3 (RNF-10, ADR-0010): Spanish formats with a browser in English.

Not part of the product and never merged. Run from the repository root with the project's venv:
    .venv/bin/python poc-i0-t3/formats.py
and open http://localhost:8090 in a browser set to English.
"""

import json
import re
from datetime import date, datetime
from decimal import Decimal

from nicegui import ui

SPANISH_LOCALE = {
    "days": ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"],
    "daysShort": ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"],
    "months": [
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    ],
    "monthsShort": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    "firstDayOfWeek": 1,
}


def parse_hours(text: str) -> Decimal:
    """Spanish decimal comma, at most 2 decimals; the browser's language plays no part."""
    if not re.fullmatch(r"\d+(,\d{1,2})?", text.strip()):
        raise ValueError("escribe un número con coma decimal, por ejemplo 0,2")
    return Decimal(text.strip().replace(",", "."))


def parse_date(text: str) -> date:
    return datetime.strptime(text.strip(), "%d/%m/%Y").date()


def show(label: ui.label, parse: object, text: str) -> None:
    try:
        label.text = f"Interpretado: {parse(text)!r}"  # type: ignore[operator]
    except ValueError as error:
        label.text = f"Error: {error}"


@ui.page("/")
def page() -> None:
    ui.label("Prueba de concepto de formatos (I0-T3, RNF-10)").classes("text-h6")

    hours_result = ui.label("Interpretado: —").props("id=hours-result")
    ui.input("Horas", on_change=lambda e: show(hours_result, parse_hours, e.value or "")).props("id=hours")

    date_result = ui.label("Interpretado: —").props("id=date-result")
    ui.input("Fecha (dd/mm/aaaa)", on_change=lambda e: show(date_result, parse_date, e.value or "")).props(
        "id=date-text"
    )

    ui.label("Calendario con el idioma de la aplicación (language='es', como el producto)")
    ui.date(value="25/12/2026", mask="DD/MM/YYYY").props("id=calendar-app-language")

    ui.label("Calendario con locale pasado con .props()")
    calendar = ui.date(value="25/12/2026", mask="DD/MM/YYYY").props("id=calendar-props-locale")
    calendar.props(f":locale='{json.dumps(SPANISH_LOCALE)}'")


ui.run(port=8090, reload=False, show=False, title="POC I0-T3", language="es")
