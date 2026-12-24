"""The pages of an address that does not exist and of a page that cannot be shown."""

import re

import pytest
from nicegui import Client, ui
from nicegui.testing import User

NO_SUCH_PAGE = "Esta página no existe."
BACK = "← Encargos"


async def _open_with_status(user: User, path: str, status: int) -> None:
    """`user.open` takes only a page that answers 200; this one takes the status that is expected."""
    response = await user.http_client.get(path)
    assert response.status_code == status
    match = re.search(r"'client_id': '([0-9a-f-]+)'", response.text)
    assert match is not None
    user.client = Client.instances[match[1]]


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
