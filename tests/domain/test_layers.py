"""The domain layer does not depend on the UI or the persistence layers (ADR-0003)."""

import ast
from pathlib import Path

DOMAIN_DIR = Path(__file__).resolve().parents[2] / "contractmaker" / "domain"
FORBIDDEN_PREFIXES = (
    "contractmaker.ui",
    "contractmaker.persistence",
    "contractmaker.configuration",
    "contractmaker.open_jobs",
    "nicegui",
    "sqlite3",
    "tomllib",
)


def _module_name(path: Path) -> str:
    relative = path.relative_to(DOMAIN_DIR.parent.parent).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _imported_modules(path: Path) -> list[str]:
    module = _module_name(path)
    package = module if path.name == "__init__.py" else module.rpartition(".")[0]
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imported: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                base = node.module or ""
            else:
                anchor = package.split(".")
                anchor = anchor[: len(anchor) - (node.level - 1)]
                base = ".".join([*anchor, node.module] if node.module else anchor)
            imported.extend(f"{base}.{alias.name}" for alias in node.names)
    return imported


def _is_forbidden(name: str) -> bool:
    return any(name == prefix or name.startswith(f"{prefix}.") for prefix in FORBIDDEN_PREFIXES)


def test_domain_does_not_import_ui_or_persistence() -> None:
    """ADR-0003: no domain module imports the UI, persistence, configuration, open jobs, NiceGUI, sqlite3 or tomllib."""
    violations = [
        f"{path.relative_to(DOMAIN_DIR.parent.parent)} imports {name}"
        for path in sorted(DOMAIN_DIR.rglob("*.py"))
        for name in _imported_modules(path)
        if _is_forbidden(name)
    ]
    assert not violations, "\n".join(violations)
