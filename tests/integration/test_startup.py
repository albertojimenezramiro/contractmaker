"""Start of the application: what it does with a wrong configuration or database (ADR-0009, ADR-0016)."""

import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

import pytest
from nicegui.testing import User

from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from tests.png_files import GRAYSCALE, png
from tests.reference_jobs import reference_job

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
    printed = capsys.readouterr().err
    assert "AVISO: No hay firma.png" in printed
    assert "reinicies la herramienta" in printed


@pytest.fixture(params=["not a png", "too large", "16 bit grayscale"])
def own_config_with_a_signature_that_cannot_be_used(
    request: pytest.FixtureRequest, own_config_without_signature: None, tmp_path: Path
) -> str:
    """As above, with a firma.png. Returns what the warning has to say is wrong with it."""
    if request.param == "not a png":
        (tmp_path / "firma.png").write_bytes(b"a text")
        return "no es una imagen PNG válida"
    if request.param == "too large":
        (tmp_path / "firma.png").write_bytes(png(20_000, 10_000, GRAYSCALE, 1))
        return "es demasiado grande"
    (tmp_path / "firma.png").write_bytes(png(color_type=GRAYSCALE, bit_depth=16))
    return "está en grises de 16 bits"


async def test_signature_that_cannot_be_used_is_warned_at_start(
    own_config_with_a_signature_that_cannot_be_used: str, user: User, capsys: pytest.CaptureFixture[str]
) -> None:
    """RF-30, RF-33: it starts anyway and says on stderr what is wrong with the signature."""
    printed = capsys.readouterr().err
    assert f"firma.png {own_config_with_a_signature_that_cannot_be_used}" in printed
    assert "reinicies la herramienta" in printed


# Starts the application as main.py does, without the server, and generates the contract of the job 20260031 with the
# OpenJobs it built: no page does it yet.
GENERATE = """
import contractmaker.app
from contractmaker.domain.contract_number import ContractNumber

built = []
contractmaker.app.setup = lambda configuration, open_jobs, demo_mode: built.append(open_jobs)

import main

print(built[0].generate_contract(built[0].get(ContractNumber(2026, 31))))
"""


def _generate(data_dir: Path, output_dir: Path | None) -> subprocess.CompletedProcess[str]:
    job = reference_job()
    # The application uses the real clock, and the start date cannot be before the day of the contract.
    job.set_start_date(date.today() + timedelta(days=30))
    repository = SqliteJobRepository(data_dir)
    repository.add(job)
    repository.close()
    environment = {**os.environ, "CONTRACTMAKER_DATA_DIR": str(data_dir)}
    environment.pop("CONTRACTMAKER_CONFIG_DIR", None)
    environment.pop("CONTRACTMAKER_OUTPUT_DIR", None)
    if output_dir is not None:
        environment["CONTRACTMAKER_OUTPUT_DIR"] = str(output_dir)
    return subprocess.run(
        [sys.executable, "-c", GENERATE],
        cwd=REPOSITORY_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_the_contract_is_left_in_the_output_directory(tmp_path: Path) -> None:
    """RF-23, ADR-0015: the application leaves the PDF in CONTRACTMAKER_OUTPUT_DIR, and warns of nothing about it."""
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    result = _generate(tmp_path, output_dir)

    assert result.returncode == 0, result.stderr
    [pdf] = output_dir.iterdir()
    assert pdf.name == "20260031 - Interiorismos García.pdf"
    assert pdf.read_bytes().startswith(b"%PDF-")
    assert "no se conservan" not in result.stderr


def test_without_an_output_directory_it_generates_and_warns_that_the_pdfs_are_lost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RF-23, ADR-0015: the contract goes to a temporary directory, and the log says it will not be kept."""
    temporary = tmp_path / "temporary"
    temporary.mkdir()
    monkeypatch.setenv("TMPDIR", str(temporary))

    result = _generate(tmp_path, None)

    assert result.returncode == 0, result.stderr
    assert "AVISO: no hay directorio de salida" in result.stderr
    assert "no se conservan" in result.stderr
    [pdf] = temporary.glob("contractmaker-output-*/*.pdf")
    assert pdf.name == "20260031 - Interiorismos García.pdf"
