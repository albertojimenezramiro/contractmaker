#!/bin/sh
# Runs the real-browser tests (tests/browser) inside a container with Playwright and its Chromium (ADR-0021).
# tests.sh does not run them. Extra arguments go to pytest, for example: ./tests-browser.sh -k keyboard
set -eu
cd "$(dirname "$0")"
. ./docker-build.sh

build_image contractmaker:browser --quiet --target browser . >/dev/null
# Without the project's addopts: no coverage, because the application runs in another process, and no NiceGUI user plugin.
# Hence the ignored warning: pyproject.toml has main_file, which only that plugin knows.
docker run --rm contractmaker:browser pytest tests/browser -o addopts="" --import-mode=importlib \
    -p no:cacheprovider -W ignore::pytest.PytestConfigWarning "$@"
