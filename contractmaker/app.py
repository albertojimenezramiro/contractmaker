"""Builds the application: the Host filter and the pages."""

from nicegui import app, ui
from starlette.middleware.trustedhost import TrustedHostMiddleware

from contractmaker.ui.home_page import HomePage

# Fixed on purpose, with no setting to change it: the tool is only reachable from the computer itself (ADR-0013).
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


def setup() -> None:
    """Add the Host filter and register the pages of the application."""
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)

    @ui.page("/")
    def home() -> None:
        HomePage()
