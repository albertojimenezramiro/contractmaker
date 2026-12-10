# Proposal

## Why

I0-T1 dejó la herramienta arrancando, pero sin leer configuración ni guardar nada. I0-T2
(`docs/backlog/I0-esqueleto-andante/tickets/I0-T2-configuracion-persistencia-calculo-pantalla.md`)
comprueba en la práctica las decisiones de configuración (ADR-0009), cálculo (ADR-0012) y
persistencia (ADR-0014) con una porción mínima de punta a punta: crear un encargo, que
reciba su número, que se guarde sin perder nada y que aparezca en la lista. Lo completo de
crear y listar encargos es de E1, y aquí se hace solo lo imprescindible para no
desmontarlo.

## What Changes

- **Configuración (ADR-0009):** un directorio de ejemplo en el repositorio,
  `config-sample/`, con `disenador.toml` y `firma.png` ficticios y un
  `catalogos.toml` reducido con datos reales de 3DMagister: la categoría 140 completa, el
  tipo de entregable «Perspectiva peatonal interior» con sus órdenes habituales y dos
  tipos de documentación. El catálogo completo se transcribe en E1. Un módulo lee y valida
  los ficheros al arrancar, con respaldo por bloques entre el directorio propio del
  diseñador y el de ejemplo, y si algo falla la herramienta no arranca y dice qué fichero,
  en qué línea y qué pasa.
- **Cálculo (ADR-0012):** el módulo de cálculo del dominio, con `Decimal`, el redondeo al
  céntimo `ROUND_HALF_UP`, las constantes de IVA, recargo y anticipo, la validación de
  horas y tarifas, el siguiente número de contrato (RF-2) y la fecha del contrato con la
  hora de España (RF-29). La trampa `FloatOperation` queda activa.
- **Persistencia (ADR-0014):** el encargo mínimo del dominio (número, cliente, proyecto,
  estado) con el bloqueo de RF-40, el repositorio como `Protocol` en el dominio, su
  implementación en SQLite (`synchronous=FULL`, esquema versionado con
  `PRAGMA user_version`, migraciones numeradas con copia previa) y otra en memoria para
  los tests, y la pieza que entrega a todas las pestañas la misma instancia de cada
  encargo.
- **Pantalla mínima:** en la página de inicio, un campo para el nombre del cliente, un
  botón para crear el encargo y la lista de encargos con número, cliente y estado.
- **Arranque (ADR-0015):** `start.sh` pasa al contenedor el directorio de datos y, si se
  indica con `CONTRACTMAKER_CONFIG_DIR`, monta el directorio de configuración propia en
  solo lectura. Sin directorio de datos, la aplicación arranca en modo de demostración y
  avisa de que no conserva nada.

## Capabilities

### New Capabilities

- `configuration`: cómo se obtienen los datos del diseñador y los catálogos: los ficheros
  de ejemplo, el respaldo por bloques y la validación al arrancar.
- `calculations`: las reglas de cálculo exactas del dominio: redondeo, validación de
  cantidades, número de contrato y fecha del contrato.
- `job-storage`: cómo se conservan los encargos: durabilidad, esquema versionado,
  migraciones, instancia única y modo de demostración.
- `jobs`: crear un encargo, su estado y el bloqueo con «PDF generado», y la lista de
  encargos.

### Modified Capabilities

- `app-startup`: el script de arranque monta el directorio de configuración propia y pasa
  el directorio de datos a la aplicación. Solo se añaden requisitos.

## Impact

- **Código nuevo:** `contractmaker/domain/` (`job.py`, `calculation.py`,
  `repository.py`, `catalog.py`, `designer.py`), `contractmaker/configuration/`,
  `contractmaker/persistence/` (`sqlite_repository.py`, `memory_repository.py`,
  `migrations.py`), `contractmaker/open_jobs.py` y los componentes de la pantalla en
  `contractmaker/ui/`.
- **Ficheros modificados:** `contractmaker/app.py`, `main.py`, `Dockerfile` (copia la
  configuración de ejemplo), `start.sh`, `README.md`, `tests/domain/test_layers.py` (la
  configuración también queda fuera del dominio) y el ticket I0-T2.
- **Sin dependencias nuevas:** `tomllib`, `decimal`, `sqlite3` y `zoneinfo` son de la
  biblioteca estándar.
- **Fuera de este cambio:** el proyecto, la fecha de comienzo, el importe total, la fecha
  del último PDF y la lista vacía de RF-1, RF-5 y RF-6, la edición de un encargo en
  pantalla y el catálogo completo (E1); generar el PDF (E3, D-11); las comprobaciones
  manuales de I0-T3.
