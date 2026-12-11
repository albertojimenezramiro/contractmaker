# I0-T2 · Configuración, persistencia, cálculo y pantalla mínima

**Estado:** hecho
**Origen:** [I0 · Esqueleto andante](../README.md)
**Depende de:** I0-T1
**Cambio de OpenSpec:** `openspec/changes/archive/2026-12-11-i0-t2-config-persistence`

## Qué

La carga de la configuración TOML, el módulo de cálculo y el repositorio SQLite, con
una pantalla mínima que crea un encargo y lo muestra en la lista. Cada pieza con sus
tests en el nivel que le toca.

## Terminado cuando

- [x] La configuración de ejemplo carga; un fichero con errores da su mensaje con el
  fichero y la línea; y funciona el respaldo por bloques (ADR-0009).
  *`tests/integration/test_configuration.py` y `test_startup.py`. La línea sale en los
  errores de sintaxis; los de contenido nombran el elemento. Un directorio propio que no
  existe o no se puede leer impide arrancar, y cada bloque tomado del ejemplo da un
  aviso.*
- [x] El módulo de cálculo usa `Decimal` y la trampa `FloatOperation` está activa
  (ADR-0012). *`tests/domain/test_calculation.py`.*
- [x] El esquema versión 1 se crea con migraciones numeradas, y una migración se aplica
  con su copia previa (ADR-0016). *`tests/integration/test_migrations.py`, también con
  dos migraciones pendientes seguidas, que se aplican en orden tras una sola copia.*
- [x] Un cierre forzado con `SIGKILL` no pierde ningún cambio confirmado (ADR-0016,
  RNF-7). *`tests/integration/test_durability.py`, diez veces seguidas. Ante un apagón
  protege `synchronous=EXTRA` (ADR-0016); `tests/integration/test_job_repository.py`
  comprueba el ajuste, porque un corte de luz no se puede provocar en un test.*
- [x] Dos pestañas con el mismo encargo no se pisan (ADR-0016, RNF-7).
  *`tests/integration/test_open_jobs.py` y `tests/ui/test_job_list.py`.*
- [x] El dominio rechaza cambios en un encargo con «PDF generado» (ADR-0016).
  *`tests/domain/test_job.py`.*
- [x] La base de datos queda del usuario del equipo (ADR-0015). *Verificación manual,
  abajo; `tests/integration/test_start_script.py` comprueba que `start.sh` pasa a
  `docker` el usuario del equipo y el directorio de datos.*
- [x] La fecha del contrato calculada a las 00:30, hora de Madrid, es la de España
  (ADR-0015). *`tests/domain/test_calculation.py`.*

## Verificación manual

Hecha con Google Chrome sin interfaz.

| Qué se comprobó | Resultado | Fecha |
|---|---|---|
| Crear un encargo tras `./start.sh` | sale en la lista; `datos/contractmaker.sqlite3` es del usuario del equipo (1000:1000) | 10/12/2026 |
| Parar y volver a arrancar | el encargo sigue en la lista | 10/12/2026 |
| `CONTRACTMAKER_CONFIG_DIR` con otro nombre de diseñador (ruta con espacios) | el registro de arranque muestra el nombre propio y el catálogo de ejemplo | 10/12/2026 |
| `docker inspect` con configuración propia | `/config` con `RW=false`; no se puede escribir dentro | 10/12/2026 |
| `CONTRACTMAKER_CONFIG_DIR` a un directorio que no existe | el script se para con un mensaje y no lo crea | 10/12/2026 |
| `docker run` a mano sin `CONTRACTMAKER_DATA_DIR` | aparece el aviso de demostración | 10/12/2026 |

Tras la revisión adversarial del 10/12/2026, los argumentos que `start.sh` pasa a
`docker` tienen también test automático, con un `docker` falso
(`tests/integration/test_start_script.py`): el directorio de datos, la configuración
propia en solo lectura, también con espacios en la ruta, y la parada si el directorio no
existe. El propietario real de los ficheros y el montaje en solo lectura siguen
comprobándose a mano.
