"""The theme of the interface: the only place that writes color values (ADR-0017, docs/interfaz.md §3).

Components use the semantic names (primary, negative, warning, positive, muted), never the values.
"""

from nicegui import app, ui

# Palette: each value written once. Every color used on text has a contrast of at least 4.5:1 with white.
STEEL_BLUE = "#1f5f8b"
BRICK_RED = "#b3261e"
DARK_OCHRE = "#8a5a00"
DARK_GREEN = "#2e7d32"
SLATE_GREY = "#5f6b76"
# The background of a fixed table header, so that the rows are not seen through it.
WHITE = "#ffffff"

FIELD_PROPS = "outlined dense"
BUTTON_PROPS = "no-caps unelevated"
TABLE_PROPS = "flat bordered dense"

# A table with this class keeps its header in place while its rows scroll (docs/interfaz.md, §5). The height is a
# maximum: a short list takes only what it needs.
STICKY_HEADER_CSS = f"""
.sticky-header {{ max-height: 70vh; }}
.sticky-header thead tr th {{ position: sticky; top: 0; z-index: 1; background-color: {WHITE}; }}
"""

# NiceGUI paints its links with a fixed blue: a link, also one written in a table cell, takes the primary color.
LINK_CSS = ".nicegui-link { color: var(--q-primary); }"


# A checkbox of a job that cannot be changed: Quasar has no read only state for it, and the disabled one lowers its
# contrast (docs/interfaz.md, §5). The pointer does not reach it; its "tabindex" keeps the keyboard out.
READ_ONLY_CLASS = "read-only"
READ_ONLY_CSS = f".{READ_ONLY_CLASS} {{ pointer-events: none; }}"


def apply_theme() -> None:
    """Set the semantic colors and the default look of fields, buttons and tables, for the whole application."""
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
    ui.add_css(STICKY_HEADER_CSS, shared=True)
    ui.add_css(LINK_CSS, shared=True)
    ui.add_css(READ_ONLY_CSS, shared=True)
