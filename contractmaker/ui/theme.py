"""The theme of the interface: the only place that writes color values (ADR-0017, docs/interfaz.md §3).

Components use the semantic names (primary, negative, warning, positive, muted), never the values.
"""

from nicegui import app, ui

# Palette: each value written once. Every color has a contrast of at least 4.5:1 with white.
STEEL_BLUE = "#1f5f8b"
BRICK_RED = "#b3261e"
DARK_OCHRE = "#8a5a00"
DARK_GREEN = "#2e7d32"
SLATE_GREY = "#5f6b76"

FIELD_PROPS = "outlined dense"
BUTTON_PROPS = "no-caps unelevated"
TABLE_PROPS = "flat bordered dense"


def apply_theme() -> None:
    """Set the semantic colors and the default look of fields, buttons and tables for the whole application."""
    app.colors(
        primary=STEEL_BLUE,
        negative=BRICK_RED,
        warning=DARK_OCHRE,
        positive=DARK_GREEN,
        muted=SLATE_GREY,
    )
    # Default props are per class and not inherited by subclasses created earlier, so each field is set on its own.
    for field in (ui.input, ui.number, ui.select, ui.textarea):
        field.default_props(FIELD_PROPS)
    ui.button.default_props(BUTTON_PROPS)
    ui.table.default_props(TABLE_PROPS)
