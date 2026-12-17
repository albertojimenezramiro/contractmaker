"""Base pieces of the interface: Notice and DateField (docs/interfaz.md, ADR-0017)."""

import pytest
from nicegui import ui
from nicegui.testing import User

from contractmaker.ui.base import Notice

NOT_SAVED = "No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos."


@pytest.mark.parametrize("tone", ["negative", "warning", "positive"])
async def test_a_notice_shows_its_text_with_its_tone(user: User, tone: str) -> None:
    """RNF-2: a notice is a strip with the color of its tone and always a text, so the color is never alone."""

    @ui.page("/notice-check")
    def page() -> None:
        Notice(NOT_SAVED, tone)

    await user.open("/notice-check")
    await user.should_see(NOT_SAVED)
    [notice] = user.find(Notice).elements
    assert f"bg-{tone}" in notice.classes


async def test_a_notice_can_be_hidden_and_shown_again(user: User) -> None:
    """RNF-2: a notice stays while its cause lasts, so it hides when the cause goes and shows when it comes back."""
    notices: list[Notice] = []

    @ui.page("/notice-check")
    def page() -> None:
        notices.append(Notice(NOT_SAVED, "negative"))

    await user.open("/notice-check")
    [notice] = notices
    notice.set_visibility(False)
    await user.should_not_see(NOT_SAVED)
    notice.set_visibility(True)
    await user.should_see(NOT_SAVED)
