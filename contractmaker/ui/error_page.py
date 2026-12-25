"""What is seen instead of a page, when the address does not exist or the page fails while it is drawn. It takes the
place of the pages of NiceGUI, which are in English (RNF-10)."""

import logging

from fastapi import Request, Response
from nicegui import Client, app, ui
from nicegui.page import page

from contractmaker.ui.base import PageHeader

logger = logging.getLogger(__name__)

NO_SUCH_PAGE = "Esta página no existe."
PAGE_FAILED = "No se ha podido mostrar la página"
WHAT_TO_DO = "Vuelve a intentarlo. Si vuelve a pasar, el detalle está en el terminal."


class ErrorPage(ui.element):
    """The title of what has happened, what to do about it if there is something, and the way back to the list of jobs
    (docs/interfaz.md, §2). It never shows the detail of an error, which goes to the log only (RNF-7).

    States (in the state catalog): "dirección que no existe", "página que falla".
    """

    def __init__(self, *, failed: bool = False) -> None:
        super().__init__()
        with self:
            PageHeader(PAGE_FAILED if failed else NO_SUCH_PAGE, back=True)
            if failed:
                ui.label(WHAT_TO_DO)


async def _no_such_page(request: Request, exception: Exception) -> Response:
    # The page does not say which address it was, and it can be a file that the interface itself asks for.
    logger.warning("%s not found", request.url)
    with Client(page(""), request=request) as client:
        ErrorPage()
    return client.build_response(request, 404)


def _page_failed() -> None:
    """NiceGUI logs the error and answers 500 with what is drawn here."""
    ErrorPage(failed=True)


def register_error_pages() -> None:
    """Put these pages in the place of those of NiceGUI, for the whole application."""
    app.add_exception_handler(404, _no_such_page)
    app.on_page_exception(_page_failed)
