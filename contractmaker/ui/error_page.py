"""What is seen instead of a page, when the address does not exist. It takes the place of the page of NiceGUI, which is
in English (RNF-10)."""

from fastapi import Request, Response
from nicegui import Client, app, ui
from nicegui.page import page

from contractmaker.ui.base import PageHeader

NO_SUCH_PAGE = "Esta página no existe."


class ErrorPage(ui.element):
    """The title of what has happened and the way back to the list of jobs (docs/interfaz.md, §2).

    States (in the state catalog): "dirección que no existe".
    """

    def __init__(self) -> None:
        super().__init__()
        with self:
            PageHeader(NO_SUCH_PAGE, back=True)


async def _no_such_page(request: Request, exception: Exception) -> Response:
    with Client(page(""), request=request) as client:
        ErrorPage()
    return client.build_response(request, 404)


def register_error_pages() -> None:
    """Put these pages in the place of those of NiceGUI, for the whole application."""
    app.add_exception_handler(404, _no_such_page)
