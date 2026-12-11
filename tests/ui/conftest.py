"""UI test fixtures."""

from pathlib import Path

import pytest
from nicegui.testing import User


@pytest.fixture(autouse=True)
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A data directory of its own for each test, set before the application starts."""
    directory = tmp_path / "data"
    directory.mkdir()
    monkeypatch.setenv("CONTRACTMAKER_DATA_DIR", str(directory))
    monkeypatch.delenv("CONTRACTMAKER_CONFIG_DIR", raising=False)
    return directory


@pytest.fixture
def user(user: User) -> User:
    """NiceGUI's user, presented as localhost so that it goes through the real Host filter (ADR-0013)."""
    user.http_client.base_url = "http://localhost"
    return user
