"""Demo mode: without a data directory the application works and warns that nothing is kept (ADR-0014)."""

import pytest
from nicegui.testing import User


@pytest.fixture
def data_dir(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replaces the data directory of the other UI tests: here there is none."""
    monkeypatch.delenv("CONTRACTMAKER_DATA_DIR", raising=False)


async def test_demo_mode_warns_that_data_is_not_kept(user: User) -> None:
    """RNF-7, RNF-10: the home page works and says in Spanish that the data is lost on stopping."""
    await user.open("/")
    await user.should_see("ContractMaker")
    await user.should_see("Modo de demostración: los datos no se conservan al parar la herramienta.")
