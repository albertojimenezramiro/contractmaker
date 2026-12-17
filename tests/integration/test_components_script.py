"""The state catalog script: what it asks docker to do, checked with a fake docker (ADR-0017, ADR-0013)."""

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
def components_run(tmp_path: Path) -> subprocess.CompletedProcess[str]:
    """components.sh run with a fake docker first in PATH; its calls are written to `calls/`."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(0o755)
    (tmp_path / "calls").mkdir()
    environment = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_DOCKER_LOG": str(tmp_path / "calls"),
    }
    return subprocess.run(
        ["sh", str(REPOSITORY_ROOT / "components.sh")],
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


def test_it_builds_the_test_stage(components_run: subprocess.CompletedProcess[str], tmp_path: Path) -> None:
    """ADR-0017: the catalog lives only in the test stage of the image."""
    assert components_run.returncode == 0, components_run.stderr
    build = _docker_arguments(tmp_path, "build")
    assert _option_values(build, "--target") == ["test"]


def test_it_runs_the_image_it_builds(components_run: subprocess.CompletedProcess[str], tmp_path: Path) -> None:
    """ADR-0017: the image it runs is the test image it has just built, the only one with the catalog."""
    [tag] = _option_values(_docker_arguments(tmp_path, "build"), "--tag")
    run = _docker_arguments(tmp_path, "run")
    assert run[-4] == tag


def test_it_runs_the_catalog_published_only_on_this_computer(
    components_run: subprocess.CompletedProcess[str], tmp_path: Path
) -> None:
    """ADR-0017, ADR-0013: the catalog answers on port 8081 of this computer only, and mounts no data directory."""
    run = _docker_arguments(tmp_path, "run")
    assert _option_values(run, "--publish") == ["127.0.0.1:8081:8081"]
    assert _option_values(run, "--volume") == []
    assert run[-3:] == ["python", "-m", "dev.component_catalog"]


def test_it_warns_that_the_data_is_fixed(components_run: subprocess.CompletedProcess[str]) -> None:
    """ADR-0017: the catalog shows fixed sample data, not the designer's jobs, and the script says so."""
    assert "http://localhost:8081" in components_run.stdout
    assert "fixed sample data" in components_run.stdout
