"""build_image, which the scripts use to build an image and remove the one that had its tag (ADR-0015, ADR-0021).

Checked with a fake docker that gives the ids of the image with the tag one after the other and logs what it is asked.
"""

import os
import subprocess
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# `image inspect` prints the next line of the file `ids` ("-" is no image: it fails, as docker does); `rmi` exits with
# FAKE_RMI_STATUS. Every call is logged.
FAKE_DOCKER = """#!/bin/sh
echo "$*" >> "$FAKE_DOCKER_LOG/calls"
case "$1 $2" in
    "image inspect")
        count=$(cat "$FAKE_DOCKER_LOG/inspected" 2>/dev/null || echo 0)
        count=$((count + 1))
        echo "$count" > "$FAKE_DOCKER_LOG/inspected"
        id=$(sed -n "${count}p" "$FAKE_DOCKER_LOG/ids")
        if [ "$id" = "-" ]; then exit 1; fi
        echo "$id"
        ;;
    "rmi "*)
        exit "${FAKE_RMI_STATUS:-0}"
        ;;
esac
"""


def _build(tmp_path: Path, ids: list[str], rmi_status: int = 0) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run build_image with a fake docker whose tag has those ids before and after the build; returns the docker calls."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(0o755)
    log = tmp_path / "log"
    log.mkdir()
    (log / "ids").write_text("\n".join(ids) + "\n", encoding="utf-8")
    environment = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_DOCKER_LOG": str(log),
        "FAKE_RMI_STATUS": str(rmi_status),
    }
    result = subprocess.run(
        [
            "sh",
            "-eu",
            "-c",
            ". ./docker-build.sh; build_image contractmaker:test --quiet --target test .; echo finished",
        ],
        cwd=REPOSITORY_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    calls = (log / "calls").read_text(encoding="utf-8").splitlines()
    return result, [call for call in calls if not call.startswith("image inspect")]


def test_it_builds_with_the_tag_and_the_arguments_it_is_given(tmp_path: Path) -> None:
    """ADR-0015: the tag goes first and the rest of the arguments are those of the caller."""
    result, calls = _build(tmp_path, ["-", "sha256:new"])

    assert result.returncode == 0, result.stderr
    assert calls == ["build --tag contractmaker:test --quiet --target test ."]


def test_it_removes_the_image_that_had_the_tag_if_the_build_made_another(tmp_path: Path) -> None:
    """ADR-0015: a rebuild with changed code does not leave the old image untagged."""
    result, calls = _build(tmp_path, ["sha256:old", "sha256:new"])

    assert result.returncode == 0, result.stderr
    assert calls[-1] == "rmi sha256:old"
    assert "--force" not in " ".join(calls)


@pytest.mark.parametrize(
    ("ids", "case"),
    [(["sha256:same", "sha256:same"], "the image is the same"), (["-", "sha256:new"], "there was no image")],
)
def test_it_removes_nothing_if_the_build_did_not_replace_an_image(tmp_path: Path, ids: list[str], case: str) -> None:
    """ADR-0015: with the same image (everything came from the cache) or with none before, there is nothing to remove."""
    result, calls = _build(tmp_path, ids)

    assert result.returncode == 0, case
    assert not [call for call in calls if call.startswith("rmi")], case


def test_an_old_image_that_cannot_be_removed_does_not_fail_the_build(tmp_path: Path) -> None:
    """ADR-0015: if a container uses the old image, docker refuses to remove it and the script goes on."""
    result, calls = _build(tmp_path, ["sha256:old", "sha256:new"], rmi_status=1)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith("finished")
    assert calls[-1] == "rmi sha256:old"
