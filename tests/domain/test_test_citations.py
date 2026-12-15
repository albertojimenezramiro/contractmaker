"""Every test cites, in its name or its docstring, the RF, RNF or ADR it tests (ADR-0010)."""

import ast
import re
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).resolve().parents[1]
# "RF-15" in a docstring, or "rf_15" in a test name.
CITATION = re.compile(r"\b(RF|RNF|ADR)-\d+|(?<![a-z])(rf|rnf|adr)_\d+")


def _has_citation(text: str) -> bool:
    return CITATION.search(text) is not None


def _tests_without_citation(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return [
        f"{path.relative_to(TESTS_DIR.parent)}:{node.lineno} {node.name}"
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        and node.name.startswith("test")
        and not _has_citation(f"{node.name} {ast.get_docstring(node) or ''}")
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("test_total_rf_15", True),
        ("Rounds each line (RF-15).", True),
        ("Spanish formats (RNF-10).", True),
        ("Host filter (ADR-0013).", True),
        ("test_total", False),
        ("Mentions RF- without a number.", False),
        ("test_surface_area", False),
        ("Like XRF-15, not an id.", False),
    ],
)
def test_citation_is_an_id_with_a_number(text: str, expected: bool) -> None:
    """ADR-0010: only an RF, RNF or ADR id followed by its number counts as a citation."""
    assert _has_citation(text) is expected


def test_every_test_cites_what_it_tests() -> None:
    """ADR-0010: every test function cites an RF, RNF or ADR in its name or its docstring."""
    missing = [entry for path in sorted(TESTS_DIR.rglob("test_*.py")) for entry in _tests_without_citation(path)]
    assert not missing, "\n".join(missing)
