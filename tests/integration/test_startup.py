"""Start of the application: what it does with a wrong configuration or database (ADR-0009, ADR-0016)."""

import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest
from nicegui.testing import User

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def _run_main(**variables: Path) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, **{name: str(value) for name, value in variables.items()}}
    return subprocess.run(
        [sys.executable, "main.py"],
        cwd=REPOSITORY_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_broken_configuration_stops_the_start(tmp_path: Path) -> None:
    """ADR-0009: it exits with code 1, says what is wrong on stderr and touches no data."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "catalogos.toml").write_text("tarifa = 22,10\n", encoding="utf-8")
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    result = _run_main(CONTRACTMAKER_CONFIG_DIR=config_dir, CONTRACTMAKER_DATA_DIR=data_dir)

    assert result.returncode == 1
    assert "no puede arrancar" in result.stderr
    assert "catalogos.toml, línea 1" in result.stderr
    assert "Traceback" not in result.stderr
    assert list(data_dir.iterdir()) == []


def test_database_from_a_later_version_stops_the_start(tmp_path: Path) -> None:
    """ADR-0016: it exits with code 1 and explains it, without a traceback."""
    with closing(sqlite3.connect(tmp_path / "contractmaker.sqlite3")) as database:
        database.execute("PRAGMA user_version = 99")

    result = _run_main(CONTRACTMAKER_DATA_DIR=tmp_path)

    assert result.returncode == 1
    assert "versión posterior" in result.stderr
    assert "Traceback" not in result.stderr


def test_damaged_database_stops_the_start(tmp_path: Path) -> None:
    """RNF-7, ADR-0016: it exits with code 1 and says what to do, without a traceback."""
    (tmp_path / "contractmaker.sqlite3").write_text("junk", encoding="utf-8")

    result = _run_main(CONTRACTMAKER_DATA_DIR=tmp_path)

    assert result.returncode == 1
    assert "no puede arrancar" in result.stderr
    assert "está dañada" in result.stderr
    assert "Traceback" not in result.stderr


def test_data_directory_that_cannot_be_used_stops_the_start(tmp_path: Path) -> None:
    """RNF-7, ADR-0016: it exits with code 1 and points to the data directory, without a traceback."""
    not_a_directory = tmp_path / "data"
    not_a_directory.write_text("", encoding="utf-8")

    result = _run_main(CONTRACTMAKER_DATA_DIR=not_a_directory)

    assert result.returncode == 1
    assert "no puede arrancar" in result.stderr
    assert "Comprueba que el directorio de datos existe" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.fixture
def own_config_without_signature(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Own designer data and no firma.png, set before the application starts and with its output captured."""
    (tmp_path / "disenador.toml").write_text(
        'nombre = "Berta Propia"\nemail = "berta@example.org"\niban = "ES11"\n', encoding="utf-8"
    )
    monkeypatch.setenv("CONTRACTMAKER_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("CONTRACTMAKER_DATA_DIR", str(tmp_path))


@pytest.mark.usefixtures("own_config_without_signature")
async def test_warnings_are_printed_at_start(user: User, capsys: pytest.CaptureFixture[str]) -> None:
    """ADR-0009, RF-30: without a signature it starts anyway and warns on stderr."""
    assert "AVISO: No hay firma.png" in capsys.readouterr().err
