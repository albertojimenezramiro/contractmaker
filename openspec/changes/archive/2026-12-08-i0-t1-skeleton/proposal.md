# Proposal

## Why

Antes de la primera historia de E1 hace falta el esqueleto técnico sobre el que se
construye todo: una imagen Docker que arranca la aplicación con un solo comando, los
tests y el lint dentro del contenedor, y la integración continua en GitHub. Es el
ticket I0-T1 del habilitador I0 (`docs/backlog/I0-esqueleto-andante/tickets/I0-T1-estructura-docker-arranque-ci.md`),
y comprueba en la práctica las decisiones de ADR-0010, ADR-0011, ADR-0013 y ADR-0015 que
no se podían dar por buenas sobre el papel.

## What Changes

- Una aplicación NiceGUI mínima en el paquete `contractmaker`, con las capas `domain`,
  `persistence` y `ui` separadas (ADR-0003) y una página de inicio en castellano. No
  guarda nada todavía: la persistencia, la configuración y el cálculo son de I0-T2.
- El filtro de `Host` con `TrustedHostMiddleware`, que solo acepta `127.0.0.1` y
  `localhost` (ADR-0013).
- Un `Dockerfile` en varias etapas: la imagen de producción, que es la de por defecto, y
  la de test, que añade pytest, pytest-asyncio, pytest-cov y Ruff (ADR-0011). La imagen
  fija `TZ=Europe/Madrid` (ADR-0015).
- `pyproject.toml` con la configuración de Ruff (las reglas del `CLAUDE.md`) y de
  pytest, y las dependencias fijadas en `requirements.txt` y `requirements-test.txt`.
- `tests.sh`: construye la imagen de test, pasa `ruff check`, `ruff format --check` y
  los tests de los tres niveles con informe de cobertura sin umbral, y hace una prueba de
  humo de la imagen de producción con un usuario arbitrario.
- `start.sh`, el script de arranque: construye la imagen, crea `datos/` y `salida/` si
  no existen (o los que se indiquen), avisa si el directorio de datos está en red y
  arranca el contenedor con `--user $(id -u):$(id -g)` y el puerto solo en `127.0.0.1`
  (ADR-0015).
- El workflow de GitHub Actions, que ejecuta `tests.sh` en cada push y cada pull request
  (ADR-0011).
- Un `README.md` con cómo arrancar y pasar los tests, y la advertencia de que el
  directorio de datos tiene que estar en un disco local (ADR-0015).

## Capabilities

### New Capabilities

- `app-startup`: cómo se arranca la herramienta en el equipo del diseñador: el script de
  arranque, los directorios del equipo, el usuario, la zona horaria y el aviso de
  directorio en red.
- `local-access`: qué peticiones acepta la aplicación según su cabecera `Host`, para que
  no se pueda abrir desde internet (RNF-8).
- `quality-checks`: qué comprueba `tests.sh` y la integración continua en cada cambio:
  lint, tests en tres niveles, prueba de humo de la imagen y separación de capas.

### Modified Capabilities

Ninguna: es el primer cambio y no hay especificaciones.

## Impact

- **Ficheros nuevos:** `contractmaker/`, `main.py`, `tests/`, `Dockerfile`,
  `.dockerignore`, `pyproject.toml`, `requirements.txt`, `requirements-test.txt`,
  `tests.sh`, `start.sh`, `.github/workflows/ci.yml`, `README.md`.
- **Ficheros modificados:** `.gitignore` (directorios de datos, salida y cachés),
  `CLAUDE.md` (sección «Pendiente», con los comandos), el ticket I0-T1 (estado, cambio
  de OpenSpec y el tiempo de la integración continua).
- **Dependencias:** NiceGUI 4.1.0 en producción; pytest 9.2.0, pytest-asyncio 1.5.0,
  pytest-cov 7.1.0 y Ruff 0.17.6 en test. Sin WeasyPrint: cómo se genera el PDF lo
  decide D-11.
- **Fuera de este cambio:** la configuración TOML, el repositorio SQLite, el cálculo, el
  modo de demostración sin directorio de datos y el montaje del directorio de
  configuración propia (I0-T2); las comprobaciones manuales de RNF-6, RNF-8 y RNF-10
  (I0-T3).
