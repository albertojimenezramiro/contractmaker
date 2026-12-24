#!/bin/sh
# Builds the test image and starts the state catalog on http://localhost:8081 (ADR-0017).
# The catalog draws every component in each of its states with fixed sample data and the theme;
# it mounts no directory, so it never reads nor changes the designer's jobs.
set -eu
script_dir=$(cd "$(dirname "$0")" && pwd)

. "$script_dir/docker-build.sh"
image=$(worktree_image "$script_dir" contractmaker:test)
build_image "$image" --target test "$script_dir"

tty_flags=""
if [ -t 0 ] && [ -t 1 ]; then
    tty_flags="--interactive --tty"
fi

echo "State catalog on http://localhost:8081, with fixed sample data: these are not the designer's jobs."
echo "Press Ctrl+C to stop it."
# Published on this computer only, like the tool itself (ADR-0013).
# shellcheck disable=SC2086 # tty_flags holds zero or two separate options.
exec docker run --rm $tty_flags --name contractmaker-components \
    --publish 127.0.0.1:8081:8081 \
    "$image" \
    python -m dev.component_catalog
