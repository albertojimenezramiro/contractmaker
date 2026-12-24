"""docker-build.sh, which the scripts use to name, build and remove their images (ADR-0015, ADR-0021).

Checked with a fake docker that gives the ids of the image with the tag one after the other and logs what it is asked.
"""

import os
import re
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
    "image ls")
        cat "$FAKE_DOCKER_LOG/listed"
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


def _linked_worktree(parent: Path, name: str) -> Path:
    """A directory like that of a linked git worktree, where .git is a file."""
    directory = parent / name
    directory.mkdir(parents=True)
    (directory / ".git").write_text("gitdir: /somewhere\n", encoding="utf-8")
    return directory


def _shell(command: str, *arguments: str, environment: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        ["sh", "-eu", "-c", f". ./docker-build.sh; {command}", "sh", *arguments],
        cwd=REPOSITORY_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    return result.stdout.strip()


def _image_name(directory: Path, image: str) -> str:
    return _shell('worktree_image "$1" "$2"', str(directory), image)


@pytest.mark.parametrize("image", ["contractmaker", "contractmaker:test"])
def test_the_main_clone_keeps_the_plain_names(tmp_path: Path, image: str) -> None:
    """ADR-0015: in the main clone, where .git is a directory, and without git, the images keep their names."""
    assert _image_name(tmp_path, image) == image
    (tmp_path / ".git").mkdir()
    assert _image_name(tmp_path, image) == image


def test_a_linked_worktree_has_its_own_names(tmp_path: Path) -> None:
    """ADR-0015, ADR-0021: two worktrees at work at the same time do not run the image of each other."""
    directory = _linked_worktree(tmp_path, "e3 h3+contract")

    assert re.fullmatch(r"contractmaker:test-e3-h3-contract-\d+", _image_name(directory, "contractmaker:test"))
    assert re.fullmatch(r"contractmaker:latest-e3-h3-contract-\d+", _image_name(directory, "contractmaker"))


def test_two_worktrees_with_the_same_directory_name_have_different_names(tmp_path: Path) -> None:
    """ADR-0015: the temporary worktrees of the adversarial reviews are all called the same."""
    one = _linked_worktree(tmp_path / "one", "mutants")
    other = _linked_worktree(tmp_path / "other", "mutants")

    assert _image_name(one, "contractmaker:test") != _image_name(other, "contractmaker:test")


def _remove_images(tmp_path: Path, directory: Path, listed: list[str]) -> list[str]:
    """Run remove_worktree_images with a fake docker that lists those images; returns the docker calls."""
    docker = tmp_path / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(0o755)
    (tmp_path / "listed").write_text("".join(f"{image}\n" for image in listed), encoding="utf-8")
    environment = {
        **os.environ,
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "FAKE_DOCKER_LOG": str(tmp_path),
    }
    _shell('remove_worktree_images "$1"', str(directory), environment=environment)
    calls = tmp_path / "calls"
    return calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []


def test_it_removes_only_the_images_of_the_worktree(tmp_path: Path) -> None:
    """ADR-0015: it asks docker for the images that end in the suffix of the worktree, and removes each by its tag."""
    directory = _linked_worktree(tmp_path, "mutants")
    test_image = _image_name(directory, "contractmaker:test")
    production_image = _image_name(directory, "contractmaker")

    calls = _remove_images(tmp_path, directory, [test_image, production_image])

    suffix = test_image.removeprefix("contractmaker:test-")
    assert calls[0].endswith(f"--filter reference=contractmaker:*-{suffix}")
    assert calls[1:] == [f"rmi {test_image}", f"rmi {production_image}"]


def test_it_never_removes_the_images_of_the_main_clone(tmp_path: Path) -> None:
    """ADR-0015: called by mistake in the main clone, it does not even ask docker."""
    assert _remove_images(tmp_path, tmp_path, ["contractmaker:test"]) == []
