#!/bin/sh
# Runs the real-browser tests (tests/browser) inside a container with Playwright and its Chromium (ADR-0021).
# tests.sh does not run them. Extra arguments go to pytest, for example: ./tests-browser.sh -k keyboard
set -eu
cd "$(dirname "$0")"
. ./docker-build.sh

image=$(worktree_image . contractmaker:browser)
build_image . "$image" --quiet --target browser >/dev/null
# Without the project's addopts: no coverage, because the application runs in another process, and no NiceGUI user plugin.
# Hence the ignored warning: pyproject.toml has main_file, which only that plugin knows.
# --init: without it, pytest goes on in the container when the script is interrupted, for example by a time limit.
docker run --rm --init "$image" pytest tests/browser -o addopts="" --import-mode=importlib \
    -p no:cacheprovider -W ignore::pytest.PytestConfigWarning "$@"
