# Sourced by tests.sh, tests-browser.sh, start.sh and components.sh (ADR-0015, ADR-0021); it is not run on its own.
#
# worktree_image <directory> <image>
#
# Prints the name of that image for the git worktree in that directory. Several worktrees can be at work at the same
# time, and with one name for all of them a script could run the image that another worktree has just built, without any
# error. The main clone keeps the plain names (contractmaker, contractmaker:test); a linked worktree, where .git is a file
# and not a directory, gets its own: contractmaker:test-<directory name>-<checksum of its path>. The checksum tells apart
# two worktrees whose directories have the same name.
worktree_image() {
    worktree_suffix=$(worktree_image_suffix "$1")
    if [ -z "$worktree_suffix" ]; then
        printf '%s\n' "$2"
        return
    fi
    case "$2" in
        *:*) printf '%s-%s\n' "$2" "$worktree_suffix" ;;
        *) printf '%s:latest-%s\n' "$2" "$worktree_suffix" ;;
    esac
}

# worktree_image_suffix <directory>: what the images of a linked worktree end in, or nothing in the main clone.
worktree_image_suffix() {
    if [ ! -f "$1/.git" ]; then
        return
    fi
    worktree_path=$(cd "$1" && pwd -P)
    worktree_name=$(basename "$worktree_path" | LC_ALL=C tr -c 'A-Za-z0-9_.\n' '-' | cut -c 1-60)
    worktree_checksum=$(printf '%s' "$worktree_path" | cksum | cut -d ' ' -f 1)
    printf '%s-%s\n' "$worktree_name" "$worktree_checksum"
}

# remove_worktree_images <directory>
#
# Removes the images of a linked worktree, to call before removing the worktree. In the main clone it does nothing.
remove_worktree_images() {
    worktree_suffix=$(worktree_image_suffix "$1")
    if [ -z "$worktree_suffix" ]; then
        return
    fi
    for worktree_tag in $(docker image ls --format '{{.Repository}}:{{.Tag}}' --filter "reference=contractmaker:*-$worktree_suffix"); do
        docker rmi "$worktree_tag"
    done
}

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
