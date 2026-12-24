"""The domain layer does not depend on the UI or the persistence layers (ADR-0003),
the UI only changes jobs through OpenJobs, never through the repository (ADR-0016),
and only the contract module imports the libraries that compose the PDF (ADR-0023)."""

import ast
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[2] / "contractmaker"
MAIN_MODULE = PACKAGE_DIR.parent / "main.py"
DOMAIN_DIR = PACKAGE_DIR / "domain"
UI_DIR = PACKAGE_DIR / "ui"
CONTRACT_PDF_DIR = PACKAGE_DIR / "contract_pdf"
PDF_LIBRARIES = ("jinja2", "weasyprint")
DOMAIN_FORBIDDEN_PREFIXES = (
    "contractmaker.ui",
    "contractmaker.persistence",
    "contractmaker.configuration",
    "contractmaker.open_jobs",
    "nicegui",
    "sqlite3",
    "tomllib",
)
UI_FORBIDDEN_PREFIXES = (
    "contractmaker.persistence",
    "contractmaker.domain.repository",
    "sqlite3",
)


def _module_name(path: Path) -> str:
    relative = path.relative_to(PACKAGE_DIR.parent).with_suffix("")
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


def _is_forbidden(name: str, forbidden_prefixes: tuple[str, ...]) -> bool:
    return any(name == prefix or name.startswith(f"{prefix}.") for prefix in forbidden_prefixes)


def _violations(layer_dir: Path, forbidden_prefixes: tuple[str, ...]) -> list[str]:
    return [
        f"{path.relative_to(PACKAGE_DIR.parent)} imports {name}"
        for path in sorted(layer_dir.rglob("*.py"))
        for name in _imported_modules(path)
        if _is_forbidden(name, forbidden_prefixes)
    ]


def test_domain_does_not_import_ui_or_persistence() -> None:
    """ADR-0003: no domain module imports the UI, persistence, configuration, open jobs, NiceGUI, sqlite3 or tomllib."""
    violations = _violations(DOMAIN_DIR, DOMAIN_FORBIDDEN_PREFIXES)
    assert not violations, "\n".join(violations)


def test_ui_does_not_import_persistence_or_the_repository() -> None:
    """ADR-0016: no UI module imports the persistence layer, the repository contract or sqlite3; it goes through OpenJobs."""
    violations = _violations(UI_DIR, UI_FORBIDDEN_PREFIXES)
    assert not violations, "\n".join(violations)


def test_only_the_contract_module_imports_the_pdf_libraries() -> None:
    """ADR-0023: no other module of the application imports Jinja2 or WeasyPrint."""
    modules = [MAIN_MODULE, *sorted(PACKAGE_DIR.rglob("*.py"))]
    violations = [
        f"{path.relative_to(PACKAGE_DIR.parent)} imports {name}"
        for path in modules
        if not path.is_relative_to(CONTRACT_PDF_DIR)
        for name in _imported_modules(path)
        if _is_forbidden(name, PDF_LIBRARIES)
    ]
    assert not violations, "\n".join(violations)
