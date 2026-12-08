"""Home page of the application."""

from nicegui.testing import User


async def test_home_page_shows_title_in_spanish(user: User) -> None:
    """ADR-0003, RNF-10: the home page opens and shows the product name and a Spanish text."""
    await user.open("/")
    await user.should_see("ContractMaker")
    await user.should_see("Preparación de ofertas y contratos")
