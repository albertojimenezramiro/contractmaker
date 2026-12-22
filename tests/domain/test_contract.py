"""What a job puts in its contract."""

import pytest

from contractmaker.domain.contract import contract_file_name
from contractmaker.domain.contract_number import ContractNumber

NUMBER = ContractNumber(2026, 31)


@pytest.mark.parametrize(
    ("client_name", "expected"),
    [
        ("Interiorismos García", "20260031 - Interiorismos García.pdf"),
        ("Pérez/Hijos", "20260031 - Pérez-Hijos.pdf"),
        ("Estudio: Norte?", "20260031 - Estudio- Norte-.pdf"),
        ("García & <Hijos>", "20260031 - García & -Hijos-.pdf"),
    ],
)
def test_the_file_has_the_number_and_the_client(client_name: str, expected: str) -> None:
    """RF-23: "<number> - <client>.pdf", valid as a file name on any computer."""
    assert contract_file_name(NUMBER, client_name) == expected


@pytest.mark.parametrize("character", list('/\\:*?"<>|'))
def test_each_character_not_valid_in_a_file_name_is_replaced(character: str) -> None:
    """RF-23: each of the nine characters becomes "-"."""
    assert contract_file_name(NUMBER, f"a{character}b{character}") == "20260031 - a-b-.pdf"


@pytest.mark.parametrize("client_name", ["é" * 300, "a" + "é" * 299, "ab€" * 100, "🏠" * 300])
def test_a_client_too_long_is_cut_without_splitting_a_character(client_name: str) -> None:
    """RF-23: the name takes 255 bytes at most, and as much of the client as fits in them."""
    file_name = contract_file_name(NUMBER, client_name)

    assert file_name.startswith("20260031 - ")
    assert file_name.endswith(".pdf")
    kept = file_name.removeprefix("20260031 - ").removesuffix(".pdf")
    assert client_name.startswith(kept)
    assert len(file_name.encode()) <= 255
    assert len((file_name + client_name[len(kept)]).encode()) > 255


def test_a_name_of_exactly_255_bytes_is_not_cut() -> None:
    """RF-23: the limit is 255 bytes, included."""
    client_name = "a" * (255 - len("20260031 - .pdf"))

    assert contract_file_name(NUMBER, client_name) == f"20260031 - {client_name}.pdf"
