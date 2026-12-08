"""UI test fixtures."""

import pytest
from nicegui.testing import User


@pytest.fixture
def user(user: User) -> User:
    """NiceGUI's user, presented as localhost so that it goes through the real Host filter (ADR-0013)."""
    user.http_client.base_url = "http://localhost"
    return user
