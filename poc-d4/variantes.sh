#!/bin/sh
# Genera los 20 PDF de la condición de RNF-4 en ./salida/variantes.
set -e
cd "$(dirname "$0")"
mkdir -p salida
docker build -q -t poc-d4 . >/dev/null
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/salida:/salida" poc-d4 python -m app.variantes
