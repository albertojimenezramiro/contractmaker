"""Builds the application: registers its pages."""

from nicegui import ui

from contractmaker.ui.home_page import HomePage


def setup() -> None:
    """Register the pages of the application."""

    @ui.page("/")
    def home() -> None:
        HomePage()
