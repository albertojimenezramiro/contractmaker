"""Home page component."""

from nicegui import ui


class HomePage(ui.column):
    """Landing page of the tool. A placeholder until E1 adds the list of orders."""

    def __init__(self) -> None:
        super().__init__()
        with self:
            ui.label("ContractMaker").classes("text-h4")
            ui.label("Preparación de ofertas y contratos de 3DMagister")
