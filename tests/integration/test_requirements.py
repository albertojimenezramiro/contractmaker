"""Every dependency is pinned to an exact version, upgraded by hand (ADR-0011)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REQUIREMENT_FILES = ["requirements.txt", "requirements-test.txt"]


def _unpinned(text: str) -> list[str]:
    lines = (line.split("#", 1)[0].strip() for line in text.splitlines())
    return [line for line in lines if line and not line.startswith("-r ") and "==" not in line]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("nicegui==4.1.0\n", []),
        ("-r requirements.txt\npytest==9.2.0\n", []),
        ("# a comment\n\nruff==0.17.6  # linter\n", []),
        ("nicegui\n", ["nicegui"]),
        ("nicegui>=4.1\n", ["nicegui>=4.1"]),
        ("nicegui~=4.1.0\n", ["nicegui~=4.1.0"]),
    ],
)
def test_only_exact_versions_count_as_pinned(text: str, expected: list[str]) -> None:
    """ADR-0011: a requirement without "==" is not pinned; includes and comments are ignored."""
    assert _unpinned(text) == expected


@pytest.mark.parametrize("name", REQUIREMENT_FILES)
def test_every_dependency_has_an_exact_version(name: str) -> None:
    """ADR-0011: every line of the requirement files pins its version with "==", or includes another file."""
    assert _unpinned((ROOT / name).read_text("utf-8")) == []
