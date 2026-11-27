#!/bin/sh
# Construye y arranca la POC. Los datos y los PDF quedan en ./datos y ./salida del equipo.
set -e
cd "$(dirname "$0")"
mkdir -p datos salida
docker build -t poc-d4 .
docker run --rm -it --name poc-d4 \
  --user "$(id -u):$(id -g)" \
  -p 127.0.0.1:8080:8080 \
  -v "$PWD/datos:/datos" -v "$PWD/salida:/salida" \
  poc-d4
