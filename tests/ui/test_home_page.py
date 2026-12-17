"""Home page of the application."""

from nicegui import app
from nicegui.testing import User


async def test_home_page_shows_title_in_spanish(user: User) -> None:
    """ADR-0003, RNF-10: the home page opens and shows the product name and a Spanish text."""
    await user.open("/")
    await user.should_see("ContractMaker")
    await user.should_see("Preparación de ofertas y contratos")


async def test_the_tool_has_the_colors_of_the_theme(user: User) -> None:
    """ADR-0017: the tool applies the theme of the interface guide, as the state catalog does."""
    await user.open("/")
    brand = app.config.quasar_config["brand"]
    assert (brand["primary"], brand["negative"], brand["warning"]) == ("#1f5f8b", "#b3261e", "#8a5a00")
