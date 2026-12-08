"""Host filter: only the names of the computer itself are accepted (ADR-0013, RNF-8)."""

import pytest
from nicegui.testing import User


@pytest.mark.parametrize("host", ["localhost", "localhost:8080", "127.0.0.1", "127.0.0.1:8080"])
async def test_own_host_names_are_accepted(user: User, host: str) -> None:
    """RNF-8: a request with the computer's own name gets the home page."""
    response = await user.http_client.get("/", headers={"host": host})
    assert response.status_code == 200


@pytest.mark.parametrize("host", ["attacker.example", "attacker.example:8080", "192.168.1.10:8080", "test"])
async def test_foreign_host_names_are_rejected(user: User, host: str) -> None:
    """RNF-8: a request with any other Host gets a 400 and not the page."""
    response = await user.http_client.get("/", headers={"host": host})
    assert response.status_code == 400
    assert "ContractMaker" not in response.text
