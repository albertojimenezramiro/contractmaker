"""The pages of an address that does not exist and of a page that cannot be shown."""

import re

import pytest
from nicegui import Client, ui
from nicegui.testing import User

from contractmaker.persistence.sqlite_repository import SqliteJobRepository

NO_SUCH_PAGE = "Esta página no existe."
BACK = "← Encargos"


async def _open_with_status(user: User, path: str, status: int) -> str:
    """`user.open` takes only a page that answers 200; this one takes the status that is expected, and returns
    what the browser receives."""
    response = await user.http_client.get(path)
    assert response.status_code == status
    match = re.search(r"'client_id': '([0-9a-f-]+)'", response.text)
    assert match is not None
    user.client = Client.instances[match[1]]
    return response.text


def _texts(user: User) -> list[str]:
    return [element.text for element in [*user.find(ui.label).elements, *user.find(ui.link).elements]]


@pytest.mark.parametrize("path", ["/encargo", "/noexiste", "/encargo/20260031/noexiste"])
async def test_an_address_that_does_not_exist_is_said_in_spanish(user: User, path: str) -> None:
    """RNF-10: only the text in Spanish and the way back, with no code and no name of an exception."""
    await _open_with_status(user, path, 404)

    assert sorted(_texts(user)) == sorted([NO_SUCH_PAGE, BACK])


async def test_the_page_of_an_address_that_does_not_exist_leads_back_to_the_jobs(user: User) -> None:
    """RNF-10, RNF-2: the link goes to the list of jobs."""
    await _open_with_status(user, "/noexiste", 404)

    user.find(BACK).click()

    await user.should_see("Crear encargo")


async def test_an_address_that_does_not_exist_is_written_in_the_log(
    user: User, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-10: the page does not say which address failed, so the log does, also when it is a file the interface needs."""
    await _open_with_status(user, "/noexiste", 404)

    warnings = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
    assert len(warnings) == 1
    assert "/noexiste" in warnings[0]


async def test_a_page_that_cannot_be_shown_says_so_in_spanish(
    user: User, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """RNF-7, RNF-10: what can be done and the way back are on the page; the detail of the error, only in the log."""

    def fail(repository: SqliteJobRepository) -> None:
        raise RuntimeError("the disk is gone")

    monkeypatch.setattr(SqliteJobRepository, "list_jobs", fail)

    received = await _open_with_status(user, "/", 500)

    assert sorted(_texts(user)) == sorted(
        [
            "No se ha podido mostrar la página",
            "Vuelve a intentarlo. Si vuelve a pasar, el detalle está en el terminal.",
            BACK,
        ]
    )
    assert "the disk is gone" not in received
    assert "the disk is gone" in caplog.text
    caplog.clear()  # The error is the one provoked: NiceGUI's fixture would fail the test because of it.
