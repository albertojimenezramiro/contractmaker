# I0-T1 · Estructura, Docker, arranque e integración continua

**Estado:** hecho
**Origen:** [I0 · Esqueleto andante](../README.md)
**Depende de:** —
**Cambio de OpenSpec:** `openspec/changes/i0-t1-skeleton` (al archivarse, en
`openspec/changes/archive/`)

## Qué

El esqueleto técnico sobre el que se construye todo lo demás: un `Dockerfile` en dos
etapas (producción y test), `pyproject.toml` con la configuración de Ruff y pytest,
`tests.sh`, el script de arranque, el workflow de GitHub Actions y una aplicación
NiceGUI mínima con interfaz, dominio y persistencia separados y el filtro de `Host`.

## Terminado cuando

- [x] El script de arranque construye la imagen y arranca la aplicación con `--user`, el
  puerto en `127.0.0.1` y `TZ=Europe/Madrid`, y crea los directorios de datos y de
  salida si no existen (ADR-0015). *Verificación manual, abajo; la zona horaria, con
  `tests/integration/test_timezone.py`.*
- [x] El script avisa si el directorio de datos está en una carpeta de red y arranca
  igualmente (ADR-0015). *Verificación manual, abajo. Con una carpeta FUSE de usuario
  (gvfs) avisa, pero Docker no puede montarla y no arranca.*
- [x] NiceGUI funciona con un usuario sin permisos sobre el directorio de la aplicación
  (ADR-0015). *Prueba de humo de `tests.sh`, con el usuario 54321:54321.*
- [x] `tests.sh` pasa Ruff (`ruff check` y `ruff format --check`) y los tests dentro del
  contenedor (ADR-0010, ADR-0011).
- [x] Los tests de interfaz pasan por el filtro de `Host` real, y un `Host` ajeno recibe
  400 (ADR-0013). *`tests/ui/conftest.py`, `tests/integration/test_host_filter.py` y
  la prueba de humo.*
- [x] La integración continua pasa en GitHub, y se anota cuánto tarda la construcción
  (ADR-0011). *Verificación manual, abajo.*

## Verificación manual

| Qué se comprobó | Resultado | Fecha |
|---|---|---|
| `./start.sh` sin argumentos construye la imagen y la página responde en `http://localhost:8080` | 200 | 08/12/2026 |
| `docker port contractmaker` | solo `8080/tcp -> 127.0.0.1:8080` | 08/12/2026 |
| `datos/` y `salida/` no existían | el script los crea, del usuario del equipo | 08/12/2026 |
| `CONTRACTMAKER_DATA_DIR` y `CONTRACTMAKER_OUTPUT_DIR` apuntando a directorios inexistentes fuera del clon | se crean, son del usuario y son los que se montan en `/data` y `/output` | 08/12/2026 |
| `docker exec contractmaker touch /data/probe` y `/output/p.pdf` | los ficheros quedan con el uid y el gid del equipo (1000:1000) | 08/12/2026 |
| Directorio de datos en un disco local (`ext4`) | arranca sin aviso | 08/12/2026 |
| `findmnt` simulado que devuelve `nfs4` | aviso en castellano y arranca (200) | 08/12/2026 |
| Directorio de datos en la carpeta del gestor de archivos (`/run/user/1000/gvfs`, `fuse.gvfsd-fuse`) | aviso, y después `docker run` falla: el demonio de Docker, que es root, no puede montar una carpeta FUSE de usuario sin `allow_other` | 08/12/2026 |
| `PATH` sin `findmnt` | arranca sin aviso | 08/12/2026 |
| Integración continua en GitHub, primera ejecución ([48099128936](https://github.com/albertojimenezramiro/contractmaker/actions/runs/48099128936)) | pasa: Ruff, 11 tests y prueba de humo; el trabajo tarda 38 s, de ellos unos 30 s en construir la imagen de test (sin WeasyPrint, que llegará con D-11) | 08/12/2026 |
