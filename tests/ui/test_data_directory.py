"""Where the application keeps the data when it has a data directory (ADR-0016)."""

from pathlib import Path

from nicegui.testing import User


async def test_database_is_in_the_data_directory_and_there_is_no_demo_notice(user: User, data_dir: Path) -> None:
    """RF-4, RNF-7: with a data directory the database goes there and nothing warns about losing data."""
    await user.open("/")
    await user.should_see("ContractMaker")
    await user.should_not_see("Modo de demostración")
    assert (data_dir / "contractmaker.sqlite3").is_file()
