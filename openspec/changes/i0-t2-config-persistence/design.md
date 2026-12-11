# Design

## Context

I0-T1 dejó el paquete `contractmaker/` con las capas `domain/`, `persistence/` y `ui/`
vacías salvo la página de inicio, `main.py` como entrada (`setup()` registra el filtro de
`Host` y la página), la imagen con `TZ=Europe/Madrid` y `HOME=/tmp`, y `start.sh`, que
monta `datos/` en `/data` y `salida/` en `/output` sin decírselo a la aplicación. El
porqué está en `proposal.md`; los requisitos, en `specs/`. Los nombres en código siguen
el campo «En código» de `docs/glossary.md`.

## Goals / Non-Goals

**Goals:**

- Dejar cada pieza en su sitio definitivo, para que E1 solo añada campos, tablas y
  pantallas: el dominio, el repositorio, la configuración y la pieza de instancia única.
- Que cada comprobación del ticket tenga un test automático, salvo las que dependen del
  equipo (propietario de la base de datos y montaje en solo lectura), que se comprueban a
  mano con `start.sh`. Los argumentos que `start.sh` pasa a `docker` sí tienen test, con
  un `docker` falso.

**Non-Goals:**

- Entregables, órdenes de un encargo y tablas para ellos: llegan con E1 como migración a
  la versión 2.
- Editar un encargo en pantalla y repintar las otras pestañas cuando cambia: E1.
- El plazo de realización y los cálculos de importes del encargo (E2): el módulo de
  cálculo trae solo lo que piden las especificaciones de este cambio.

## Decisions

### Estructura

```
contractmaker/
  domain/
    calculation.py        # constantes, redondeo, validación, número de contrato, fecha del contrato
    job.py                # Job, JobStatus, JobLockedError
    repository.py         # JobRepository (Protocol)
    catalog.py            # Catalog, Category, WorkOrder, DeliverableType, RequiredDocument
    designer.py           # Designer
  configuration/
    loader.py             # load_configuration(), Configuration, ConfigurationError
  persistence/
    memory_repository.py  # InMemoryJobRepository
    sqlite_repository.py  # SqliteJobRepository
    migrations.py         # MIGRATIONS y migrate()
  open_jobs.py            # OpenJobs: instancia única de cada encargo
  ui/
    home_page.py          # HomePage: compone el aviso de demostración, el formulario y la lista
    new_job_form.py       # NewJobForm
    job_list.py           # JobList
config-sample/            # disenador.toml, firma.png, catalogos.toml
```

- `configuration/` y `open_jobs.py` quedan fuera del dominio. El test de capas añade
  `contractmaker.configuration`, `contractmaker.open_jobs` y `tomllib` a lo prohibido en
  el dominio.
- `config-sample/` es estructura del repositorio y va en inglés; los ficheros que
  contiene (`disenador.toml`, `catalogos.toml`, `firma.png`) y sus claves (`nombre`,
  `codigo`, `tarifa`, `nombre_corto`, `ordenes_habituales`…) van en castellano porque el
  diseñador los copia y los edita (regla de idioma del `CLAUDE.md`). Las claves de TOML
  sin comillas no admiten tildes, así que se escriben sin ellas.

### Cálculo (`domain/calculation.py`)

- Constantes `VAT_RATE`, `RUSH_SURCHARGE_RATE` y `DEPOSIT_RATE` (ADR-0012) y `CENT =
  Decimal("0.01")`.
- `round_to_cent(value)` con `quantize(CENT, ROUND_HALF_UP)`: el único redondeo.
- `work_order_amount(hours, rate)`: el importe de una orden, que permite probar el
  redondeo con los ejemplos de 0,03 h × 22,50 € y de 0,02 h × 33,25 € (este distingue
  `ROUND_HALF_UP` del redondeo al par).
- `validate_quantity(value)`: no negativa y con 2 decimales como mucho; lanza
  `InvalidQuantityError` con el motivo en castellano. Compara el valor con su redondeo
  al céntimo, sin `normalize()`, que redondea antes a la precisión del contexto y
  ocultaría decimales. Una cantidad tan grande que no se puede redondear al céntimo
  también se rechaza. La usan la configuración ahora y la interfaz en E1.
- `next_contract_number(last, year)`: `year * 10000 + (last % 10000 + 1)`, o el
  correlativo 25 si no hay último. Recibe el último número del repositorio; el dominio
  compone y el repositorio no calcula.
- `contract_date(instant)`: `instant.astimezone(ZoneInfo("Europe/Madrid")).date()`.
  Rechaza un `datetime` sin zona horaria, para que el resultado no dependa del `TZ` del
  proceso; la zona es explícita aunque la imagen ya la fije.
- **Trampa `FloatOperation`:** al importar el módulo se activa en
  `decimal.DefaultContext` y en el contexto actual. Como el dominio se importa antes de
  arrancar el servidor, las tareas de asyncio heredan el contexto. Un test comprueba que
  `Decimal(0.1)` lanza `FloatOperation` con el dominio importado.
- **Alternativa descartada:** un contexto local (`localcontext`) dentro de cada función
  de cálculo. No protegería los `Decimal` construidos fuera del módulo, por ejemplo al
  leer la configuración.

### Encargo (`domain/job.py`)

- `JobStatus(StrEnum)`: `DRAFT = "draft"` y `PDF_GENERATED = "pdf_generated"`.
- `Job`: `contract_number`, `client_name`, `project_name` y `status`. Los cambios pasan
  por métodos (`set_client_name`, `set_project_name`), que lanzan `JobLockedError` si el
  estado es `PDF_GENERATED`. `mark_pdf_generated()` y `reopen()` cambian el estado; E3
  usará el primero.
- `project_name` entra ya, aunque la pantalla no lo use, porque la prueba de las dos
  pestañas necesita dos campos distintos y E1 lo necesitará igualmente (RF-1).

### Repositorio

- `JobRepository(Protocol)` en el dominio: `add(job)`, `save(job)`,
  `get(contract_number)`, `list_jobs()` (del número más alto al más bajo) y
  `last_contract_number()`.
- `InMemoryJobRepository` en `persistence/` para los tests que no prueban la
  persistencia.
- **Los mismos tests** contra las dos implementaciones, con un fixture parametrizado
  (ADR-0010).
- `add` lanza `DuplicateJobError`, un error del dominio, si el número ya existe, en las
  dos implementaciones.
- `last_contract_number()` devuelve el número con el correlativo más alto, no el número
  más alto. Solo se distinguen si el reloj del equipo retrocede, y así no se repite un
  número.

### SQLite (`persistence/sqlite_repository.py`)

- Un fichero `contractmaker.sqlite3` en el directorio de datos y una conexión por
  proceso.
- `PRAGMA journal_mode=DELETE` y `PRAGMA synchronous=EXTRA` al abrir (ADR-0016).
- **Esquema versión 1:** una tabla `jobs` con `contract_number INTEGER PRIMARY KEY`,
  `client_name TEXT`, `project_name TEXT` y `status TEXT` con un `CHECK` de los dos
  valores.
- `save` hace un `INSERT … ON CONFLICT DO UPDATE` del encargo entero en una transacción;
  `add` hace el `INSERT`.

### Migraciones (`persistence/migrations.py`)

- `MIGRATIONS`: una lista ordenada de funciones; la de la posición *n* lleva el esquema
  de la versión *n* a la *n + 1*. La primera crea `jobs`.
- `migrate(connection, database_path, migrations=MIGRATIONS)`:
  - lee `PRAGMA user_version`;
  - si es mayor que `len(migrations)`, lanza `SchemaTooNewError`;
  - si hay pendientes y la versión no es 0, copia antes la base de datos con
    `Connection.backup()` a `contractmaker-v<versión>-<fecha y hora>.sqlite3` en el mismo
    directorio; una base de datos nueva no necesita copia;
  - aplica cada migración y el nuevo `user_version` en la misma transacción.
- El parámetro `migrations` permite que el test de la migración pendiente añada una
  versión 2 de prueba sin tocar la lista real.

### Instancia única (`open_jobs.py`)

- `OpenJobs(repository, clock)`:
  - `get(contract_number)` devuelve siempre el mismo objeto, cargándolo del repositorio
    la primera vez;
  - `create(client_name)` calcula el número con `next_contract_number` y la fecha de
    `clock()`, lo añade al repositorio y lo guarda en su diccionario;
  - `save(job)` guarda el objeto común entero;
  - `list_jobs()` devuelve los objetos abiertos en lugar de los recién leídos cuando los
    hay.
- `clock` es una función que devuelve un `datetime` con zona horaria, para que los tests
  fijen el año.
- Todo ocurre en el hilo del bucle de eventos de NiceGUI, así que dos pestañas que crean
  a la vez se ejecutan una detrás de otra y no repiten número.
- `list_jobs()` registra como abiertos los encargos que lee, para que quien parta de la
  lista trabaje sobre la misma instancia.

### Configuración (`configuration/loader.py`)

- `load_configuration(own_dir, example_dir)` devuelve `Configuration(designer, catalog,
  warnings)` o lanza `ConfigurationError` con la lista de errores.
- **Respaldo por bloques** como dice ADR-0009. Si hay `disenador.toml` propio sin
  `firma.png`, `Designer.signature` queda en `None` y se añade un aviso.
- **Lectura** con `tomllib.load(f, parse_float=Decimal)`. Las tarifas enteras se
  convierten con `Decimal(int)`, y cada tarifa pasa por `validate_quantity`.
- **Errores de sintaxis:** se usan la línea y la columna de `TOMLDecodeError`. Si la
  línea del error contiene un número con coma decimal (`\d,\d`), el mensaje añade que los
  decimales se escriben con punto.
- **Validaciones de contenido:** se reúnen todas las de un fichero antes de fallar, para
  corregirlas de una vez. Indican el elemento afectado; `tomllib` no da la línea de cada
  valor, así que estos mensajes no la llevan (ADR-0009: «en qué línea, si la hay»).
- Que un fichero propio esté ausente se decide con `lstat()`: solo `FileNotFoundError`
  cuenta como ausente; cualquier otro error, como un directorio sin permiso de paso,
  impide arrancar. Un enlace simbólico roto cuenta como presente: la herramienta no
  arranca, en lugar de usar en silencio los datos de ejemplo. Antes se comprueba que el
  directorio propio existe y es un directorio, y cada bloque que se toma del ejemplo con
  directorio propio da un aviso.
- Los mensajes de error no incluyen el detalle en inglés de `tomllib` ni del sistema.

### Arranque (`main.py` y `app.py`)

- `main.py` lee las variables de entorno:
  - `CONTRACTMAKER_CONFIG_DIR`: el directorio propio, opcional;
  - `CONTRACTMAKER_DATA_DIR`: si falta, modo de demostración.

  El directorio de ejemplo es `config-sample/`, junto a `main.py`.
- Si la configuración falla, `main.py` escribe los errores por la salida de error y
  termina con código 1 antes de llamar a `ui.run`. Un test de integración lo comprueba
  lanzando `python main.py` con una configuración rota.
- **Modo de demostración:** la base de datos va a un directorio temporal
  (`tempfile.mkdtemp`), y `HomePage` muestra un aviso fijo.
- `setup(configuration, open_jobs, demo_mode)` registra el filtro de `Host` y la página.
- `start.sh` pasa `--env CONTRACTMAKER_DATA_DIR=/data`. Si se indica
  `CONTRACTMAKER_CONFIG_DIR`, monta ese directorio con `--volume …:/config:ro` y pasa
  `--env CONTRACTMAKER_CONFIG_DIR=/config`. Si el directorio no existe, el script se
  detiene con un mensaje, en lugar de crearlo.
- El `Dockerfile` copia `config-sample/` en la etapa `base`.

### Pantalla

- `HomePage` compone:
  - el título;
  - el aviso de demostración, si toca;
  - `NewJobForm`: un `ui.input` «Cliente» y un `ui.button` «Crear encargo»;
  - `JobList`: una tabla con número, cliente y estado.
- Al crear, `NewJobForm` llama a `OpenJobs.create` y avisa a la lista, que se vuelve a
  pintar. Los estados se muestran como «en preparación» y «PDF generado».

### Tests

- **`tests/domain`:** cálculo (redondeo, `FloatOperation`, validación, número y fecha),
  encargo (bloqueo) y capas.
- **`tests/integration`:**
  - los tests comunes de los dos repositorios;
  - las migraciones (base nueva, pendiente con copia, versión posterior);
  - la durabilidad con `SIGKILL`: un proceso hijo crea el encargo, escribe «saved» y
    espera; el test lo mata con `SIGKILL` y abre la base de datos;
  - `OpenJobs`: dos pestañas, y dos creaciones seguidas;
  - la configuración: ejemplo, respaldo, errores y coma decimal;
  - el arranque fallido de `main.py`.
- **`tests/ui`:** crear con cliente y sin él, el orden de la lista, la actualización sin
  recargar, dos usuarios que crean un encargo cada uno, y el aviso de demostración.
  `tests/ui/conftest.py` fija `CONTRACTMAKER_DATA_DIR` a un directorio temporal por test,
  salvo en el test de demostración.

## Risks / Trade-offs

- **[El plugin de usuario de NiceGUI podría no volver a ejecutar `main.py` en cada
  test]** → Si las variables de entorno se leyeran una sola vez, los tests de interfaz
  compartirían la base de datos. Se comprueba en la primera tarea de interfaz; si pasa,
  `main.py` construye la aplicación en una función que el `conftest` llama por test.
- **[`Connection.backup()` de una base de datos grande tarda]** → Con datos del MVP son
  kilobytes; la copia solo se hace cuando hay migraciones pendientes.
- **[Los mensajes de las validaciones de contenido no llevan línea]** → Nombran el
  elemento (el código de la orden, el tipo de entregable), que se encuentra en el fichero
  buscándolo.
- **[`project_name` existe en el dominio y en la tabla sin pantalla]** → Lo usa la prueba
  de las dos pestañas, y RF-1 lo pide en E1.
- **[La firma de ejemplo se genera una vez y se guarda como binario]** → Es un PNG
  pequeño (un trazo), generado con la biblioteca estándar; no hace falta regenerarlo.

## Migration Plan

No hay datos que migrar: la versión 1 es la primera. Al aplicar este cambio, un
directorio de datos vacío de I0-T1 recibe la base de datos nueva al arrancar.
