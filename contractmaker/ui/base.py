"""Base pieces of the interface, reused by the components (docs/interfaz.md, §4).

They create the NiceGUI elements they need instead of inheriting from them: the theme sets the default look of each
element class when the tool starts, and a subclass defined before, when this module is imported, would keep the old one.
"""

from typing import Literal

from nicegui import ui

NoticeTone = Literal["negative", "warning", "positive"]

_NOTICE_ICONS: dict[NoticeTone, str] = {"negative": "error", "warning": "warning", "positive": "check_circle"}


class Notice(ui.element):
    """A strip in the page that stays while its cause lasts, in the color of its tone and always with a text (RNF-2).

    It is hidden and shown again with set_visibility().

    States (in the state catalog): "negative", "warning", "positive", "texto largo".
    """

    def __init__(self, text: str, tone: NoticeTone) -> None:
        super().__init__("q-banner")
        # The tone colors of the theme are dark: "dark" makes Quasar write the text in a light color on them.
        self.props("dense rounded dark")
        self.classes(f"bg-{tone}")
        with self.add_slot("avatar"):
            ui.icon(_NOTICE_ICONS[tone])
        with self:
            ui.label(text)
