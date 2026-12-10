"""Home page component."""

from nicegui import ui

DEMO_MODE_NOTICE = "Modo de demostración: los datos no se conservan al parar la herramienta."


class HomePage(ui.column):
    """Landing page of the tool."""

    def __init__(self, demo_mode: bool) -> None:
        super().__init__()
        with self:
            ui.label("ContractMaker").classes("text-h4")
            ui.label("Preparación de ofertas y contratos de 3DMagister")
            if demo_mode:
                ui.label(DEMO_MODE_NOTICE).classes("text-negative text-weight-bold")
