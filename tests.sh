#!/bin/sh
# Runs every check, the same locally and in CI:
# 1. inside the test container: Ruff lint, Ruff format check and the three test levels with a coverage report;
# 2. a smoke test of the production image, run as an arbitrary user (ADR-0013, ADR-0015).
# 3. a check that the production image does not contain the state catalog (ADR-0017).
# 4. a check that the production image does not contain Playwright or its browsers (ADR-0021).
# Extra arguments go to pytest, for example: ./tests.sh tests/domain
set -eu
cd "$(dirname "$0")"
. ./docker-build.sh

test_image=$(worktree_image . contractmaker:test)
production_image=$(worktree_image . contractmaker)

build_image . "$test_image" --quiet --target test >/dev/null
# --init: without it, the tests go on in the container when the script is interrupted, for example by a time limit.
docker run --rm --init "$test_image" sh -c 'ruff check . && ruff format --check . && pytest "$@"' pytest "$@"

echo "Smoke test of the production image..."
build_image . "$production_image" --quiet >/dev/null
# Removed however the script ends. sh does not run the EXIT trap when a signal ends it, so the signals call exit.
container=""
trap 'if [ -n "$container" ]; then docker rm --force "$container" >/dev/null; fi' EXIT
trap 'exit 1' HUP INT TERM
container=$(docker run --detach --user 54321:54321 --publish 127.0.0.1::8080 "$production_image")
port=$(docker port "$container" 8080/tcp | head -n 1 | cut -d: -f2)

status_for_host() {
    curl --silent --output /dev/null --write-out '%{http_code}' --header "Host: $1" "http://127.0.0.1:$port/" || true
}

attempt=0
until [ "$(status_for_host localhost)" = 200 ]; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 30 ]; then
        echo "Smoke test failed: the home page did not answer 200 to Host: localhost within 30 s" >&2
        docker logs "$container" >&2
        exit 1
    fi
    sleep 1
done

foreign_status=$(status_for_host attacker.example)
if [ "$foreign_status" != 400 ]; then
    echo "Smoke test failed: Host: attacker.example got $foreign_status instead of 400" >&2
    exit 1
fi

# The filter must also cover the WebSocket that NiceGUI uses for socket.io (ADR-0013).
websocket_status=$(curl --silent --output /dev/null --write-out '%{http_code}' --max-time 5 \
    --header "Host: attacker.example" --header "Connection: Upgrade" --header "Upgrade: websocket" \
    --header "Sec-WebSocket-Version: 13" --header "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
    "http://127.0.0.1:$port/_nicegui_ws/socket.io/?EIO=4&transport=websocket" || true)
if [ "$websocket_status" != 400 ]; then
    echo "Smoke test failed: a WebSocket upgrade with Host: attacker.example got $websocket_status instead of 400" >&2
    exit 1
fi
echo "Smoke test passed: 200 for localhost, 400 for a foreign Host (HTTP and WebSocket), as user 54321:54321."

# The state catalog is a development tool: it must not reach the production image (ADR-0017).
# The check succeeds only if test runs and says /app/dev is missing: any other failure of docker run fails it too.
if ! docker run --rm --entrypoint test "$production_image" ! -e /app/dev; then
    echo "Production image check failed: it contains /app/dev, the state catalog, or the check could not run" >&2
    exit 1
fi
echo "Production image check passed: the state catalog (/app/dev) is not in it."

# Playwright belongs to the browser stage only (ADR-0021). Same pattern: the check succeeds only if Python runs and
# finds no playwright package, so any other failure of docker run fails it too.
if ! docker run --rm --entrypoint python "$production_image" -c \
    "import importlib.util, sys; sys.exit(importlib.util.find_spec('playwright') is not None)"; then
    echo "Production image check failed: it contains Playwright, or the check could not run" >&2
    exit 1
fi
echo "Production image check passed: Playwright is not in it."

# Nor its browsers: a playwright install in the base stage would add over 1 GB without the package being there to see.
if ! docker run --rm --entrypoint test "$production_image" ! -e /ms-playwright; then
    echo "Production image check failed: it contains /ms-playwright, the browsers of Playwright, or the check could not run" >&2
    exit 1
fi
echo "Production image check passed: the browsers of Playwright (/ms-playwright) are not in it."
