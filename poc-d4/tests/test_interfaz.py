"""Pregunta 2 de la POC: la interfaz se prueba sin navegador con el fixture User."""
import json
import os
from pathlib import Path

from nicegui import ui
from nicegui.testing import User


def _guardado() -> dict:
    return json.loads((Path(os.environ["DATA_DIR"]) / "encargo.json").read_text())


async def test_cambiar_horas_guarda_al_salir_y_recalcula(user: User):
    await user.open("/")
    # Entregable 0, orden 140-100: 0,25 h a 22 €/h = 5,50 €.
    await user.should_see(marker="importe-0-140-100", content="5,50 €")
    resumen = user.find(marker="resumen-0").elements.pop()
    antes = resumen.text
    horas = user.find(kind=ui.input, marker="horas-0-140-100")
    horas.clear().type("2")
    # Mientras no se sale del campo, no se confirma nada (RNF-7).
    assert not (Path(os.environ["DATA_DIR"]) / "encargo.json").exists()
    horas.trigger("blur")
    await user.should_see(marker="importe-0-140-100", content="44,00 €")
    assert _guardado()["entregables"][0]["ordenes"][0]["horas"] == "2"
    # El entregable sube 1,75 h y 38,50 €.
    assert antes.startswith("24,00 h · 534,28 €") and resumen.text == "25,75 h · 572,78 €"
    await user.should_see(marker="medida", content="ms en recalcular")


async def test_horas_no_validas_no_se_guardan(user: User):
    await user.open("/")
    horas = user.find(kind=ui.input, marker="horas-0-140-101")
    horas.clear().type("-3").trigger("blur")
    await user.should_see("Número no válido")
    assert not (Path(os.environ["DATA_DIR"]) / "encargo.json").exists()


async def test_generar_pdf_desde_la_interfaz(user: User):
    await user.open("/")
    user.find(marker="generar").click()
    await user.should_see(marker="estado-pdf", content="sin defectos detectados", retries=200)
