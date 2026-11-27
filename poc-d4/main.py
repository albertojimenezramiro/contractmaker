"""Arranque de la POC de D-4. Desechable: no se fusiona con el producto."""
import os
from pathlib import Path

from nicegui import ui

from app.demo import encargo_demo
from app.store import JsonStore
from app.vista import VistaEncargo

DATOS = Path(os.environ.get("DATA_DIR", "datos"))
SALIDA = Path(os.environ.get("OUT_DIR", "salida"))
store = JsonStore(DATOS / "encargo.json")
encargo = store.cargar() or encargo_demo()


@ui.page("/")
def index() -> None:
    VistaEncargo(encargo, store, SALIDA)


if __name__ in {"__main__", "__mp_main__"}:
    # 0.0.0.0 dentro del contenedor; Docker solo lo publica en 127.0.0.1 del equipo.
    ui.run(host="0.0.0.0", port=8080, reload=False, show=False, title="POC D-4")
