# Sourced by tests.sh, tests-browser.sh, start.sh and components.sh (ADR-0015, ADR-0021); it is not run on its own.
#
# build_image <tag> <docker build arguments...>
#
# Builds the image and then removes the one that had the tag before. Without it, every rebuild with changed code moves
# the tag to the new image and leaves the old one as an untagged image, and they pile up until the disk is full.
#
# The old image is removed without --force: if a container uses it (the tool started with start.sh while the tests run),
# docker refuses and the image stays. The build cache is not touched: it belongs to every project of the computer, and
# `docker builder prune` clears it by hand.
build_image() {
    image_tag=$1
    shift
    previous_id=$(docker image inspect --format '{{.Id}}' "$image_tag" 2>/dev/null || true)
    docker build --tag "$image_tag" "$@"
    current_id=$(docker image inspect --format '{{.Id}}' "$image_tag" 2>/dev/null || true)
    if [ -n "$previous_id" ] && [ "$previous_id" != "$current_id" ]; then
        docker rmi "$previous_id" >/dev/null 2>&1 || true
    fi
}
