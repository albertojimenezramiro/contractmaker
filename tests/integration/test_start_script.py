"""The startup script: what it asks docker to do, checked with a fake docker (ADR-0015, ADR-0009).

The real ownership of the files and the read-only mount depend on the host and are checked by hand.
"""

import itertools
import os
import subprocess
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# Saves its arguments, separated by NUL, in a file named after the subcommand (build or run), and does nothing else.
FAKE_DOCKER = """#!/bin/sh
printf '%s\\0' "$@" > "$FAKE_DOCKER_LOG/$1"
"""


@pytest.fixture
def fake_docker(tmp_path: Path) -> Path:
    """A directory with the fake docker, to put first in PATH; its calls are written to `calls/`."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(0o755)
    (tmp_path / "calls").mkdir()
    return bin_dir


def _run_start(tmp_path: Path, fake_docker: Path, config_dir: Path | None = None) -> subprocess.CompletedProcess[str]:
    environment = {
        **os.environ,
        "PATH": f"{fake_docker}{os.pathsep}{os.environ['PATH']}",
        "FAKE_DOCKER_LOG": str(tmp_path / "calls"),
        "CONTRACTMAKER_DATA_DIR": str(tmp_path / "data"),
        "CONTRACTMAKER_OUTPUT_DIR": str(tmp_path / "output"),
    }
    environment.pop("CONTRACTMAKER_CONFIG_DIR", None)
    if config_dir is not None:
        environment["CONTRACTMAKER_CONFIG_DIR"] = str(config_dir)
    return subprocess.run(
        ["sh", str(REPOSITORY_ROOT / "start.sh")],
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _docker_arguments(tmp_path: Path, subcommand: str) -> list[str]:
    return (tmp_path / "calls" / subcommand).read_text(encoding="utf-8").split("\0")[:-1]


def _option_values(arguments: list[str], option: str) -> list[str]:
    return [value for name, value in itertools.pairwise(arguments) if name == option]


def test_without_own_configuration_it_mounts_data_and_output_and_passes_the_data_dir(
    tmp_path: Path, fake_docker: Path
) -> None:
    """ADR-0015, RNF-7, RF-23: the data directory reaches the application, so it does not start in demo mode, and so
    does the output directory, where it leaves the contracts."""
    result = _run_start(tmp_path, fake_docker)

    assert result.returncode == 0, result.stderr
    assert _docker_arguments(tmp_path, "build")[0] == "build"
    run = _docker_arguments(tmp_path, "run")
    assert run[0] == "run"
    assert run[-1] == "contractmaker"
    assert _option_values(run, "--volume") == [f"{tmp_path / 'data'}:/data", f"{tmp_path / 'output'}:/output"]
    assert _option_values(run, "--env") == ["CONTRACTMAKER_DATA_DIR=/data", "CONTRACTMAKER_OUTPUT_DIR=/output"]
    assert _option_values(run, "--user") == [f"{os.getuid()}:{os.getgid()}"]
    assert _option_values(run, "--publish") == ["127.0.0.1:8080:8080"]
    assert not any("/config" in argument for argument in run)


def test_own_configuration_is_mounted_read_only_even_with_spaces_in_its_path(tmp_path: Path, fake_docker: Path) -> None:
    """ADR-0009, ADR-0015: the own directory goes to /config read-only and the application is told to use it."""
    config_dir = tmp_path / "my config"
    config_dir.mkdir()

    result = _run_start(tmp_path, fake_docker, config_dir)

    assert result.returncode == 0, result.stderr
    run = _docker_arguments(tmp_path, "run")
    assert f"{config_dir}:/config:ro" in _option_values(run, "--volume")
    assert "CONTRACTMAKER_CONFIG_DIR=/config" in _option_values(run, "--env")


def test_own_configuration_that_does_not_exist_stops_before_creating_anything(
    tmp_path: Path, fake_docker: Path
) -> None:
    """ADR-0009, ADR-0015: a wrong CONTRACTMAKER_CONFIG_DIR stops the script, without docker and without directories."""
    result = _run_start(tmp_path, fake_docker, tmp_path / "missing")

    assert result.returncode == 1
    assert "ERROR: el directorio de configuración" in result.stderr
    assert "no existe" in result.stderr
    assert list((tmp_path / "calls").iterdir()) == []
    assert not (tmp_path / "data").exists()
    assert not (tmp_path / "output").exists()
