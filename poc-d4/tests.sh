#!/bin/sh
# Ejecuta todos los tests dentro del contenedor, sin navegador.
set -e
cd "$(dirname "$0")"
docker build -q -t poc-d4 . >/dev/null
docker run --rm poc-d4 python -m pytest -q -s "$@"
