"""Demo mode: without a data directory the application works and warns that nothing is kept (ADR-0016)."""

import pytest
from nicegui.testing import User

from contractmaker.ui.base import Notice


@pytest.fixture(params=["unset", "empty"])
def data_dir(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Replaces the data directory of the other UI tests: here there is none, or the variable is empty."""
    if request.param == "unset":
        monkeypatch.delenv("CONTRACTMAKER_DATA_DIR", raising=False)
    else:
        monkeypatch.setenv("CONTRACTMAKER_DATA_DIR", "")


async def test_demo_mode_warns_that_data_is_not_kept(user: User) -> None:
    """RNF-7, RNF-10: the home page works and says in Spanish, in a warning notice, that the data is lost on
    stopping."""
    await user.open("/")
    await user.should_see("ContractMaker")
    await user.should_see("Modo de demostración: los datos no se conservan al parar la herramienta.")
    [notice] = user.find(Notice).elements
    assert "bg-warning" in notice.classes
