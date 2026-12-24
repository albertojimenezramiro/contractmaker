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

# build_image <directory> <image> <docker build arguments...>
#
# Builds the image from the worktree in that directory, labelled with its path, and then removes the images that nobody
# needs any more. Without it, every rebuild with changed code moves the tag to the new image and leaves the old one as an
# untagged image, and they pile up until the disk is full.
build_image() {
    image_worktree=$(cd "$1" && pwd -P)
    image_tag=$2
    shift 2
    docker build --tag "$image_tag" --label "contractmaker.worktree=$image_worktree" "$@" "$image_worktree"
    remove_stale_images "$image_worktree"
}

# remove_stale_images <directory>
#
# Removes the untagged images of the worktree in that directory, and every image of the worktrees that no longer exist.
# It looks for them by their label, so what could not be removed once (docker keeps an image that a container uses) goes
# the next time. It never removes an image in use, nor the images of another worktree that exists, which can be at work,
# nor those of other projects. The build cache is not touched: it belongs to every project of the computer, and
# `docker builder prune` clears it by hand.
remove_stale_images() {
    stale_worktree=$(cd "$1" && pwd -P)
    docker image prune --force --filter "label=contractmaker.worktree=$stale_worktree" >/dev/null 2>&1 || true
    docker image ls --quiet --no-trunc --filter label=contractmaker.worktree 2>/dev/null | sort -u |
        while read -r stale_id; do
            stale_path=$(docker image inspect --format '{{index .Config.Labels "contractmaker.worktree"}}' "$stale_id" \
                2>/dev/null || true)
            if [ -n "$stale_path" ] && [ ! -d "$stale_path" ]; then
                # By its tags, because docker does not remove by id an image with several; by its id if it has none.
                stale_tags=$(docker image inspect --format '{{join .RepoTags " "}}' "$stale_id" 2>/dev/null || true)
                # shellcheck disable=SC2086 # One argument for each tag: a tag has no spaces.
                docker rmi ${stale_tags:-"$stale_id"} >/dev/null 2>&1 || true
            fi
        done
}
