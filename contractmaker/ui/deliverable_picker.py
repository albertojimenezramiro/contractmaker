"""Choosing a deliverable type from the catalog to add it to a job."""

from collections.abc import Callable

from nicegui import ui

from contractmaker.domain.catalog import DeliverableType


class DeliverablePicker(ui.column):
    """The deliverable types of the catalog, the whole description of the chosen one and the button that adds it.

    Choosing adds nothing: `on_add` gets the chosen type each time the button is pressed. The type stays chosen, so that
    pressing again adds another of the same type (RF-9).

    States (in the state catalog): "sin elegir", "tipo elegido".
    """

    def __init__(
        self, deliverable_types: tuple[DeliverableType, ...], on_add: Callable[[DeliverableType], None]
    ) -> None:
        super().__init__()
        self._types = {each.short_name: each for each in deliverable_types}
        self._on_add = on_add
        with self:
            with ui.row().classes("items-center gap-2"):
                # Wide enough for the longest short name of the sample catalog.
                self._select = ui.select(
                    list(self._types), label="Tipo de entregable", on_change=self._show_chosen
                ).classes("w-128")
                self._button = ui.button("Añadir entregable", on_click=self._add).props("flat")
                self._button.disable()
            # The text that goes to the contract, to be read before adding it.
            self._description = ui.label()
            self._description.set_visibility(False)

    def choose(self, short_name: str) -> None:
        """Choose the type of that short name, as the designer does in the list."""
        self._select.value = short_name

    def _show_chosen(self) -> None:
        self._description.text = self._types[self._select.value].description
        self._description.set_visibility(True)
        self._button.enable()

    def _add(self) -> None:
        self._on_add(self._types[self._select.value])
