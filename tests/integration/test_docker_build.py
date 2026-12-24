"""docker-build.sh, which the scripts use to name, build and remove their images (ADR-0015, ADR-0021).

Checked with a fake docker that knows the worktree and the tags of some images, and logs what it is asked.
"""

import os
import re
import subprocess
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# `image ls` lists the ids of the files in `images/`, each with the worktree of the image in its first line and its tags
# in the second, and `image inspect` prints one of them. `rmi` and `image prune` exit with FAKE_REMOVE_STATUS. Every call
# is logged.
FAKE_DOCKER = """#!/bin/sh
echo "$*" >> "$FAKE_DOCKER_LOG/calls"
case "$1 $2" in
    "image ls") ls "$FAKE_DOCKER_LOG/images" ;;
    "image inspect")
        case "$4" in
            *Labels*) sed -n 1p "$FAKE_DOCKER_LOG/images/$5" ;;
            *RepoTags*) sed -n 2p "$FAKE_DOCKER_LOG/images/$5" ;;
        esac
        ;;
    "rmi "* | "image prune") exit "${FAKE_REMOVE_STATUS:-0}" ;;
esac
"""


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


def _changes(
    tmp_path: Path, command: str, directory: Path, images: dict[str, tuple[Path, str]] | None = None, status: int = 0
) -> list[str]:
    """Run a command with a fake docker that has those images; returns the docker calls that change something."""
    docker = tmp_path / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(0o755)
    (tmp_path / "images").mkdir()
    for image_id, (worktree, tags) in (images or {}).items():
        (tmp_path / "images" / image_id).write_text(f"{worktree}\n{tags}\n", encoding="utf-8")
    environment = {
        **os.environ,
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "FAKE_DOCKER_LOG": str(tmp_path),
        "FAKE_REMOVE_STATUS": str(status),
    }
    assert _shell(f"{command}; echo finished", str(directory), environment=environment).endswith("finished")
    calls = (tmp_path / "calls").read_text(encoding="utf-8").splitlines()
    return [call for call in calls if not call.startswith(("image ls", "image inspect"))]


BUILD = 'build_image "$1" contractmaker:test --quiet --target test'
CLEAN = 'remove_stale_images "$1"'


def test_it_builds_with_the_arguments_and_the_label_of_the_worktree_and_then_cleans(tmp_path: Path) -> None:
    """ADR-0015: the label tells later which images are of this worktree, and only its untagged ones are removed."""
    label = f"contractmaker.worktree={tmp_path}"

    assert _changes(tmp_path, BUILD, tmp_path) == [
        f"build --tag contractmaker:test --label {label} --quiet --target test {tmp_path}",
        f"image prune --force --filter label={label}",
    ]


def test_it_removes_the_images_of_the_worktrees_that_no_longer_exist(tmp_path: Path) -> None:
    """ADR-0015: by each of its tags, or by its id if it has none, and never by force."""
    gone = tmp_path / "gone"
    images = {"sha256-one": (gone, "contractmaker:test-gone-1 contractmaker:latest-gone-1"), "sha256-two": (gone, "")}

    _prune, *removed = _changes(tmp_path, CLEAN, tmp_path, images)

    assert removed == ["rmi contractmaker:test-gone-1 contractmaker:latest-gone-1", "rmi sha256-two"]


def test_it_keeps_the_images_of_the_worktrees_that_exist(tmp_path: Path) -> None:
    """ADR-0015: another worktree can be at work with its images."""
    other = _linked_worktree(tmp_path, "other")
    images = {"sha256-one": (other, "contractmaker:test-other-1"), "sha256-two": (tmp_path, "contractmaker:test")}

    calls = _changes(tmp_path, CLEAN, tmp_path, images)

    assert not [call for call in calls if call.startswith("rmi")]


def test_an_image_that_cannot_be_removed_does_not_fail_the_build(tmp_path: Path) -> None:
    """ADR-0015: if a container uses an old image, docker refuses to remove it and the script goes on."""
    images = {"sha256-one": (tmp_path / "gone", "contractmaker:test-gone-1")}

    calls = _changes(tmp_path, BUILD, tmp_path, images, status=1)

    assert calls[-1] == "rmi contractmaker:test-gone-1"
