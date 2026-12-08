# Design

## Context

El repositorio solo tiene documentación: no hay código, ni `Dockerfile`, ni
integración continua. La prueba de concepto de D-4 (rama `poc/d4-nicegui`, desechable)
ya comprobó la forma básica: `python:3.14-slim`, NiceGUI 4.1.0 escuchando en `0.0.0.0`
dentro del contenedor, pytest con el plugin `nicegui.testing.user_plugin` y `main_file`,
un `tests.sh` que construye y pasa los tests en el contenedor y un script de arranque con
`--user` y el puerto en `127.0.0.1`. Este diseño parte de ella y añade lo que piden
ADR-0010, ADR-0011, ADR-0013 y ADR-0015. El motivo del cambio está en `proposal.md`;
los requisitos, en `specs/`.

## Goals / Non-Goals

**Goals:**

- Que cada pieza tenga ya su sitio definitivo, para que I0-T2 y E1 solo añadan código.
- Que `tests.sh` sea lo único que se ejecuta, en el equipo y en GitHub.
- Que cada tarea deje `tests.sh` en verde, empezando por tenerlo cuanto antes.

**Non-Goals:**

- Cachear capas en la integración continua: ADR-0011 lo deja para cuando supere los 10
  minutos.
- Validar los mensajes de commit o pasar Ruff en un hook local (ADR-0011, opción C
  descartada).
- Probar el script de arranque de forma automática: se ejecuta en el equipo, fuera del
  contenedor, y sus escenarios se comprueban a mano (ver Riesgos).

## Decisions

### Estructura del código: paquete `contractmaker/` en la raíz, sin `src/`

```
main.py                     # entrada: crea la aplicación y llama a ui.run
contractmaker/
  app.py                    # monta la aplicación: filtro de Host y páginas
  domain/__init__.py
  persistence/__init__.py
  ui/__init__.py
  ui/home_page.py           # HomePage: componente de la página de inicio
tests/
  domain/  integration/  ui/
```

- `main.py` en la raíz porque el plugin de NiceGUI lo carga con la opción `main_file`,
  como en la prueba de concepto.
- **Alternativa descartada:** la estructura `src/` con el paquete instalado con
  `pip install .`. Es útil para publicar un paquete, cosa que aquí no se hace, y obliga a
  reinstalar en cada construcción.
- `domain/` y `persistence/` quedan vacíos, con su `__init__.py` y un docstring, para que
  la separación de capas sea visible desde el principio y el test de capas tenga algo que
  vigilar.

### Dependencias en `requirements.txt` y `requirements-test.txt`, versiones fijas

- `requirements.txt`: `nicegui==4.1.0`.
- `requirements-test.txt`: `-r requirements.txt`, `pytest==9.2.0`,
  `pytest-asyncio==1.5.0`, `pytest-cov==7.1.0` y `ruff==0.17.6`.
- `pyproject.toml` solo guarda la configuración de Ruff y de pytest.
- **Alternativa descartada:** los grupos de dependencias de `pyproject.toml`
  (PEP 735) con `pip install --group`. No está comprobado que el `pip` de la imagen lo
  admita, y los ficheros de requisitos ya funcionaron en la prueba de concepto.

### `Dockerfile` en tres etapas, con la de producción al final

- **`base`:** `python:3.14-slim`; `ENV TZ=Europe/Madrid`, `PYTHONDONTWRITEBYTECODE=1`,
  `PYTHONUNBUFFERED=1` y `HOME=/tmp`; instala `requirements.txt`; copia `main.py` y
  `contractmaker/`.
- **`test`:** desde `base`; instala `requirements-test.txt` y copia `pyproject.toml` y
  `tests/`.
- **`production`:** desde `base`; `EXPOSE 8080` y `CMD ["python", "main.py"]`. Es la
  última etapa, así que es la que construye `docker build` sin `--target`: el script de
  arranque no tiene que saber nada de etapas.
- **Usuario arbitrario (ADR-0015):** la imagen no crea usuario; el script pasa
  `--user`. `HOME=/tmp` y `PYTHONDONTWRITEBYTECODE=1` evitan que Python o NiceGUI
  intenten escribir en `/` o en el directorio de la aplicación. La prueba de humo de
  `tests.sh` arranca con un usuario que no existe en la imagen, y así detecta cualquier
  escritura que falte por redirigir.
- **Rutas en el contenedor:** `/data` y `/output`. En I0-T1 solo se montan; I0-T2 las
  empieza a usar.

### El filtro de `Host` se monta en `contractmaker/app.py`

`TrustedHostMiddleware` de Starlette con `allowed_hosts=["localhost", "127.0.0.1"]`,
añadido a la aplicación de NiceGUI al montarla. Starlette compara el nombre sin el
puerto y valida HTTP y WebSocket (comprobado en ADR-0013). Al vivir en el mismo módulo
que monta las páginas, los tests cargan exactamente la aplicación de producción a través
de `main.py`.

### Los tests

- **`tests/ui/conftest.py`:** sustituye el fixture `user` por uno que pide el original y
  cambia `user.http_client.base_url` a `http://localhost` (ADR-0013, opción A).
- **`tests/ui/test_home_page.py`:** abre `/` con `user` y comprueba el título en
  castellano. Prueba a la vez la página y que el filtro deja pasar a `localhost`.
- **`tests/integration/test_host_filter.py`:** con el cliente del fixture, una petición
  con `Host: attacker.example` recibe 400 y una con `Host: 127.0.0.1:8080`, 200.
- **`tests/integration/test_timezone.py`:** dentro del contenedor, la hora local
  coincide con la de `ZoneInfo("Europe/Madrid")`. Vigila que nadie quite `TZ` de la
  imagen.
- **`tests/domain/test_layers.py`:** recorre con `ast` los módulos de
  `contractmaker/domain/` y falla si alguno importa `contractmaker.ui`,
  `contractmaker.persistence`, `nicegui` o `sqlite3`. Sin dependencias nuevas.
- **Traza:** cada test cita en su docstring el RNF, el RF o, si es técnico, el ADR que
  prueba.

### `tests.sh`

```
docker build --target test -t contractmaker:test .
docker run --rm contractmaker:test sh -c "ruff check . && ruff format --check . && pytest $*"
docker build -t contractmaker .
prueba de humo
```

- `set -eu`: cualquier fallo termina con código distinto de 0.
- `pytest` toma de `pyproject.toml` el plugin, el modo de pytest-asyncio, `main_file` y
  `--cov=contractmaker --cov-report=term-missing`. Los argumentos de `tests.sh` pasan a
  pytest, por ejemplo `./tests.sh tests/domain`.
- **Prueba de humo:** arranca la imagen de producción en segundo plano con
  `--user 54321:54321` y `-p 127.0.0.1::8080`, que elige un puerto libre; lee el puerto
  con `docker port`; espera hasta 30 s a que `curl -H "Host: localhost"` dé 200, y
  comprueba que `curl -H "Host: attacker.example"` da 400. Un `trap` borra el contenedor
  en cualquier caso. Necesita `curl` en el equipo, que trae `ubuntu-latest`.
- **Alternativa descartada:** hacer la prueba de humo en un workflow aparte. Rompería la
  regla de ADR-0011 de que lo que pasa en el equipo pasa igual en la integración
  continua.

### `start.sh`

- POSIX `sh` con `set -eu`, como la prueba de concepto.
- **Directorios:** `CONTRACTMAKER_DATA_DIR` y `CONTRACTMAKER_OUTPUT_DIR`, por defecto
  `datos/` y `salida/` junto al script. Se crean con `mkdir -p` antes de montarlos, así
  quedan del usuario y no de root. Los nombres por defecto van en castellano porque son
  directorios del diseñador (regla de idioma del `CLAUDE.md`).
- **Aviso de red:** si existe `findmnt`, lee `findmnt -n -o FSTYPE -T "$data_dir"`; si el
  tipo casa con `nfs*`, `cifs`, `smb*` o `fuse.*`, escribe el aviso en castellano por la
  salida de error y sigue. Sin `findmnt`, no avisa.
- **Arranque:** `docker build -t contractmaker .` y
  `docker run --rm --name contractmaker --user "$(id -u):$(id -g)" -p 127.0.0.1:8080:8080 -v "$data_dir:/data" -v "$output_dir:/output" contractmaker`,
  con `-it` solo si hay terminal.
- **Alternativa descartada:** argumentos de línea de órdenes además de las variables de
  entorno. ADR-0015 admite las dos; con una basta y el script queda más corto.
- El montaje del directorio de configuración propia se añade en I0-T2, con la carga de la
  configuración.

### Integración continua

`.github/workflows/ci.yml`: `on: [push, pull_request]`, un solo trabajo en
`ubuntu-latest` con `actions/checkout@v7` y `./tests.sh`. En un pull request desde una
rama del mismo repositorio se ejecuta dos veces (push y pull request); se acepta, porque
es gratis en un repositorio público y así se ve el resultado en los dos sitios.

### Ruff y pytest en `pyproject.toml`

- Ruff: `target-version = "py314"`, `line-length = 120`,
  `select = ["E4", "E7", "E9", "F", "I", "B", "UP", "N", "ANN", "SIM", "C4", "PT", "RUF"]`
  y `allowed-confusables = ["–", "×"]`, como dice el `CLAUDE.md`.
- pytest: `asyncio_mode = "auto"`, `asyncio_default_fixture_loop_scope = "function"`,
  `main_file = "main.py"`, `testpaths = ["tests"]`, `pythonpath = ["."]` y
  `addopts = "-p nicegui.testing.user_plugin --import-mode=importlib --cov=contractmaker --cov-report=term-missing"`.
  `--import-mode=importlib` permite tests con el mismo nombre de fichero en distintos
  niveles sin poner `__init__.py` en las carpetas de tests.

## Risks / Trade-offs

- **[`User.http_client` no está documentado]** → Si NiceGUI lo cambia, todos los tests
  de interfaz fallan a la vez con un error claro; ADR-0013 dice qué hacer entonces.
- **[Docker no puede montar carpetas FUSE de usuario]** (gvfs, normalmente SSHFS): el
  demonio, que es root, no tiene acceso a ellas sin `allow_other`. Con esas carpetas el
  aviso aparece y después falla `docker run`; se acepta, porque el aviso explica el
  motivo. NFS y SMB, montados por el núcleo, sí se montan y arrancan con el aviso.
- **[El script de arranque no tiene tests automáticos]** → Sus escenarios se comprueban a
  mano en una tarea propia: el aviso con una carpeta montada desde el gestor de archivos
  (`fuse.gvfsd-fuse`) y con un `findmnt` simulado que devuelve `nfs4`, sin aviso en un disco local,
  y sin `findmnt` quitándolo del `PATH`. El resultado se anota en el ticket.
- **[NiceGUI podría escribir en algún sitio no previsto con un usuario arbitrario]** → La
  prueba de humo arranca con un usuario inexistente en cada ejecución de `tests.sh`.
- **[La construcción en GitHub puede tardar]** → Se mide en la primera ejecución y se
  anota en el ticket; si supera los 10 minutos, se aplica el disparador de ADR-0011.
- **[Las versiones fijadas pueden haber cambiado desde el 07/12/2026]** → Se usan las de
  los ADR; actualizarlas es un cambio aparte.
- **[Se ejecuta dos veces en las ramas con pull request]** → Coste cero en un repositorio
  público; se puede limitar `push` a `main` si molesta.

## Migration Plan

No aplica: no hay nada anterior. Si algo falla, se revierte el commit de la tarea.
