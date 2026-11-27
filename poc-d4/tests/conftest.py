import pytest


@pytest.fixture(autouse=True)
def directorios(tmp_path, monkeypatch):
    """Cada test guarda en un directorio temporal, como si fuera el del equipo."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "datos"))
    monkeypatch.setenv("OUT_DIR", str(tmp_path / "salida"))
    return tmp_path
