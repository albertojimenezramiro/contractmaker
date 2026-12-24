#!/bin/sh
# Builds the production image and starts ContractMaker on http://localhost:8080 (ADR-0015).
#
# The data and output directories default to datos/ and salida/ next to this script, and can be
# changed with CONTRACTMAKER_DATA_DIR and CONTRACTMAKER_OUTPUT_DIR. The designer's own configuration
# directory is optional (CONTRACTMAKER_CONFIG_DIR) and is mounted read-only (ADR-0009).
# Messages are in Spanish because the designer reads them.
set -eu
script_dir=$(cd "$(dirname "$0")" && pwd)

data_dir=${CONTRACTMAKER_DATA_DIR:-$script_dir/datos}
output_dir=${CONTRACTMAKER_OUTPUT_DIR:-$script_dir/salida}
config_dir=${CONTRACTMAKER_CONFIG_DIR:-}

# Checked, not created: an empty directory would silently mean "use the example configuration".
if [ -n "$config_dir" ]; then
    if [ ! -d "$config_dir" ]; then
        echo "ERROR: el directorio de configuración ($config_dir) no existe. Revisa CONTRACTMAKER_CONFIG_DIR." >&2
        exit 1
    fi
    config_dir=$(cd "$config_dir" && pwd)
fi

# Created here, before mounting them, so that they belong to the user and not to root.
mkdir -p "$data_dir" "$output_dir"
data_dir=$(cd "$data_dir" && pwd)
output_dir=$(cd "$output_dir" && pwd)

# SQLite is not reliable on network file systems: warn, but start anyway (ADR-0015).
# Synced folders (Dropbox, OneDrive, Syncthing) are on a local disk and cannot be detected; the README warns about them.
if command -v findmnt >/dev/null 2>&1; then
    data_fstype=$(findmnt --noheadings --output FSTYPE --target "$data_dir" 2>/dev/null || true)
    case "$data_fstype" in
        nfs* | cifs | smb* | fuse.*)
            cat >&2 <<WARNING
AVISO: el directorio de datos ($data_dir) está en un sistema de ficheros de red ($data_fstype).
La base de datos puede corromperse y perder cambios. Usa un directorio en un disco local
(CONTRACTMAKER_DATA_DIR). ContractMaker arranca igualmente.
WARNING
            ;;
    esac
fi

. "$script_dir/docker-build.sh"
image=$(worktree_image "$script_dir" contractmaker)
build_image "$script_dir" "$image"

tty_flags=""
if [ -t 0 ] && [ -t 1 ]; then
    tty_flags="--interactive --tty"
fi

# The positional parameters hold the options for the configuration directory, so that paths with spaces survive.
set --
if [ -n "$config_dir" ]; then
    set -- --volume "$config_dir:/config:ro" --env CONTRACTMAKER_CONFIG_DIR=/config
fi

echo "ContractMaker arranca en http://localhost:8080 (datos: $data_dir; salida: $output_dir;" \
    "configuración: ${config_dir:-la de ejemplo})."
echo "Para pararlo, pulsa Ctrl+C."
# shellcheck disable=SC2086 # tty_flags holds zero or two separate options.
exec docker run --rm $tty_flags --name contractmaker \
    --user "$(id -u):$(id -g)" \
    --publish 127.0.0.1:8080:8080 \
    --volume "$data_dir:/data" \
    --volume "$output_dir:/output" \
    --env CONTRACTMAKER_DATA_DIR=/data \
    --env CONTRACTMAKER_OUTPUT_DIR=/output \
    "$@" \
    "$image"
