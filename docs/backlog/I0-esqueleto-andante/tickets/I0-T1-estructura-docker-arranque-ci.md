# I0-T1 · Estructura, Docker, arranque e integración continua

**Estado:** pendiente
**Origen:** [I0 · Esqueleto andante](../README.md)
**Depende de:** —
**Cambio de OpenSpec:** —

## Qué

El esqueleto técnico sobre el que se construye todo lo demás: un `Dockerfile` en dos
etapas (producción y test), `pyproject.toml` con la configuración de Ruff y pytest,
`tests.sh`, el script de arranque, el workflow de GitHub Actions y una aplicación
NiceGUI mínima con interfaz, dominio y persistencia separados y el filtro de `Host`.

## Terminado cuando

- [ ] El script de arranque construye la imagen y arranca la aplicación con `--user`, el
  puerto en `127.0.0.1` y `TZ=Europe/Madrid`, y crea los directorios de datos y de
  salida si no existen (ADR-0015).
- [ ] El script avisa si el directorio de datos está en una carpeta de red y arranca
  igualmente (ADR-0015).
- [ ] NiceGUI funciona con un usuario sin permisos sobre el directorio de la aplicación
  (ADR-0015).
- [ ] `tests.sh` pasa Ruff (`ruff check` y `ruff format --check`) y los tests dentro del
  contenedor (ADR-0010, ADR-0011).
- [ ] Los tests de interfaz pasan por el filtro de `Host` real, y un `Host` ajeno recibe
  400 (ADR-0013).
- [ ] La integración continua pasa en GitHub, y se anota cuánto tarda la construcción
  (ADR-0011).
