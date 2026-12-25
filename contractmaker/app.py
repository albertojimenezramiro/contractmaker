"""Builds the application: the Host filter, the theme and the pages."""

from nicegui import app, ui
from starlette.middleware.trustedhost import TrustedHostMiddleware

from contractmaker.configuration.loader import Configuration
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import job_path
from contractmaker.ui.error_page import register_error_pages
from contractmaker.ui.home_page import HomePage
from contractmaker.ui.job_page import JobPage
from contractmaker.ui.theme import apply_theme

# Fixed on purpose, with no setting to change it: the tool is only reachable from the computer itself (ADR-0013).
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]


def setup(configuration: Configuration, open_jobs: OpenJobs, demo_mode: bool) -> None:
    """Add the Host filter, apply the theme of the interface guide and register the pages of the application and those
    of its errors."""
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
    apply_theme()
    register_error_pages()

    @ui.page("/")
    def home() -> None:
        HomePage(open_jobs, demo_mode)

    # The number comes as text: declared as an int, "/encargo/abc" would answer with a technical error in English.
    @ui.page(job_path("{number}"))
    def job(number: str) -> None:
        JobPage(open_jobs, configuration.catalog, number)
