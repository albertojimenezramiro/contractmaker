#!/bin/sh
# Runs every check inside the test container, the same locally and in CI:
# Ruff lint, Ruff format check and the three test levels with a coverage report.
# Extra arguments go to pytest, for example: ./tests.sh tests/domain
set -eu
cd "$(dirname "$0")"

docker build --quiet --target test --tag contractmaker:test . >/dev/null
docker run --rm contractmaker:test sh -c 'ruff check . && ruff format --check . && pytest "$@"' pytest "$@"
