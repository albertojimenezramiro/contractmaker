#!/bin/sh
# Builds the production image and starts ContractMaker on http://localhost:8080 (ADR-0015).
#
# The data and output directories default to datos/ and salida/ next to this script, and can be
# changed with CONTRACTMAKER_DATA_DIR and CONTRACTMAKER_OUTPUT_DIR. Messages are in Spanish
# because the designer reads them.
set -eu
script_dir=$(cd "$(dirname "$0")" && pwd)

data_dir=${CONTRACTMAKER_DATA_DIR:-$script_dir/datos}
output_dir=${CONTRACTMAKER_OUTPUT_DIR:-$script_dir/salida}

# Created here, before mounting them, so that they belong to the user and not to root.
mkdir -p "$data_dir" "$output_dir"
data_dir=$(cd "$data_dir" && pwd)
output_dir=$(cd "$output_dir" && pwd)

docker build --tag contractmaker "$script_dir"

tty_flags=""
if [ -t 0 ] && [ -t 1 ]; then
    tty_flags="--interactive --tty"
fi

echo "ContractMaker arranca en http://localhost:8080 (datos: $data_dir; salida: $output_dir)."
echo "Para pararlo, pulsa Ctrl+C."
# shellcheck disable=SC2086 # tty_flags holds zero or two separate options.
exec docker run --rm $tty_flags --name contractmaker \
    --user "$(id -u):$(id -g)" \
    --publish 127.0.0.1:8080:8080 \
    --volume "$data_dir:/data" \
    --volume "$output_dir:/output" \
    contractmaker
