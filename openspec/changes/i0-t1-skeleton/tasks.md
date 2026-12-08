# Tasks

Cada tarea es un commit (Conventional Commits en inglés, ámbito `I0-T1`) que deja
`tests.sh` en verde. Hasta la tarea 1.1 no existe `tests.sh`.

## 1. Comprobaciones desde el primer commit

- [x] 1.1 Crear el esqueleto que hace funcionar `tests.sh`: `requirements.txt`,
  `requirements-test.txt`, `pyproject.toml` (Ruff y pytest, sin `main_file` todavía),
  `Dockerfile` con las etapas `base` y `test`, `.dockerignore`, las entradas nuevas de
  `.gitignore` (`datos/`, `salida/`, cachés de Python, `.coverage`,
  `.claude/settings.local.json`), el paquete `contractmaker/` con `domain/`,
  `persistence/` y `ui/` vacíos, y `tests.sh` con lint y pytest. Con el test de capas
  (`tests/domain/test_layers.py`, ADR-0003) escrito primero. Se verifica con:
  `./tests.sh` termina con código 0; añadiendo a mano `import nicegui` en
  `contractmaker/domain/__init__.py`, el test de capas falla nombrando el módulo, y con
  un fichero mal formateado, `tests.sh` falla en `ruff format --check`. Las dos pruebas
  se deshacen antes del commit.

## 2. Aplicación mínima

- [x] 2.1 Añadir `contractmaker/app.py`, `contractmaker/ui/home_page.py` (`HomePage`,
  con el título «ContractMaker» y un texto en castellano), `main.py`, `main_file` en
  `pyproject.toml`, la etapa `production` al final del `Dockerfile` y
  `tests/ui/conftest.py` con el fixture `user` sustituido para usar
  `http://localhost`. Se escribe antes `tests/ui/test_home_page.py`, que abre `/` y ve el
  título. Se verifica con: `./tests.sh` en verde con el test de interfaz pasando.
- [x] 2.2 Añadir el filtro de `Host` en `contractmaker/app.py` (`TrustedHostMiddleware`,
  `localhost` y `127.0.0.1`, lista fija). Se escribe antes
  `tests/integration/test_host_filter.py` (ADR-0013, RNF-8): `Host: attacker.example`
  da 400 y `Host: 127.0.0.1:8080`, 200. Se verifica con: el test falla sin el filtro,
  pasa con él, y `tests/ui/test_home_page.py` sigue pasando con el filtro activo.
- [x] 2.3 Fijar `TZ=Europe/Madrid` en la etapa `base` del `Dockerfile`. Se escribe antes
  `tests/integration/test_timezone.py` (ADR-0015, RF-29): la hora local coincide con la
  de `ZoneInfo("Europe/Madrid")`. Se verifica con: el test falla sin la variable y pasa
  con ella; `./tests.sh` en verde.

## 3. Imagen de producción y arranque

- [x] 3.1 Añadir a `tests.sh` la prueba de humo de la imagen de producción: arranca con
  `--user 54321:54321` y un puerto libre en `127.0.0.1`, espera a que `Host: localhost`
  dé 200, comprueba que `Host: attacker.example` da 400 y borra el contenedor con un
  `trap`. Fijar `HOME=/tmp`, `PYTHONDONTWRITEBYTECODE=1` y `PYTHONUNBUFFERED=1` en
  `base`. Se verifica con: `./tests.sh` en verde; después no queda ningún contenedor
  (`docker ps -a`); y `docker run --rm contractmaker pip list` no muestra pytest,
  pytest-asyncio, pytest-cov ni Ruff.
- [x] 3.2 Añadir `start.sh`: construye la imagen, crea los directorios de datos y de
  salida (por defecto `datos/` y `salida/`, o los de `CONTRACTMAKER_DATA_DIR` y
  `CONTRACTMAKER_OUTPUT_DIR`), arranca con `--user "$(id -u):$(id -g)"`, el puerto en
  `127.0.0.1:8080` y los montajes en `/data` y `/output`. Se verifica a mano y se anota
  en el ticket: la página abre en `http://localhost:8080`; `docker port contractmaker`
  muestra solo `127.0.0.1:8080`; los directorios por defecto y uno indicado por variable
  se crean y son del usuario; un fichero creado con
  `docker exec contractmaker touch /data/probe` es del usuario y del grupo del equipo.
- [ ] 3.3 Añadir a `start.sh` el aviso si el directorio de datos está en red (`findmnt`,
  tipos `nfs*`, `cifs`, `smb*` y `fuse.*`), que arranca igualmente. Se verifica a mano y
  se anota en el ticket: con un `findmnt` simulado que devuelve `nfs4` aparece el aviso y
  arranca; con una carpeta montada desde el gestor de archivos (`fuse.gvfsd-fuse`)
  aparece el aviso antes del error de Docker, que no puede montar carpetas FUSE de
  usuario; con un disco local no aparece; con un `PATH` sin `findmnt`, arranca sin
  aviso.
- [ ] 3.4 Escribir `README.md` en castellano: requisitos (Linux con Docker), arrancar con
  `./start.sh`, cambiar los directorios con las variables, la advertencia de que el
  directorio de datos debe estar en un disco local, ni en red ni en una carpeta
  sincronizada (ADR-0015), y pasar las comprobaciones con `./tests.sh`. Se verifica
  siguiendo el README desde un clon limpio en un directorio temporal: arranca y
  `./tests.sh` pasa.

## 4. Integración continua

- [ ] 4.1 Añadir `.github/workflows/ci.yml` (en cada push y cada pull request,
  `ubuntu-latest`, `actions/checkout@v7`, `./tests.sh`). Se verifica cuando el usuario
  hace push: el workflow pasa en GitHub, y su duración y la de la construcción de las
  imágenes se anotan en el ticket.

## 5. Cierre del ticket

- [ ] 5.1 Completar la sección «Pendiente» del `CLAUDE.md` con los comandos de arrancar
  (`./start.sh`) y de pasar los tests y el lint (`./tests.sh`), y actualizar el ticket
  I0-T1: cada criterio de «Terminado cuando» marcado con su evidencia, el cambio de
  OpenSpec `openspec/changes/i0-t1-skeleton` y el estado «hecho». Se verifica con: cada
  criterio del ticket tiene una tarea hecha que lo cubre y `./tests.sh` sigue en verde.

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change` en esta misma rama, antes de abrir
  el pull request, para que sus especificaciones pasen a `openspec/specs/` en el mismo
  pull request.
- El usuario hace push de la rama `i0/t1-skeleton` y abre el pull request; se fusiona con
  *merge commit* cuando la integración continua esté en verde.
- Con el workflow ya en `main`, activar en GitHub la protección de `main` exigiendo que
  pase la integración continua.
