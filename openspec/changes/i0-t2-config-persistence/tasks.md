# Tasks

Cada tarea es un commit (Conventional Commits en inglés, ámbito `I0-T2`) que deja
`tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan.

## 1. Dominio

- [x] 1.1 Añadir `contractmaker/domain/calculation.py` (constantes, `round_to_cent`,
  `work_order_amount`, `validate_quantity`, `next_contract_number`, `contract_date` y la
  trampa `FloatOperation`) con `tests/domain/test_calculation.py`: el redondeo de 0,03 h ×
  22,50 € (0,68), de 0,02 h × 33,25 € (0,67) y de 8 h × 7 € (56,00), `Decimal(0.1)` lanza
  `FloatOperation`, las validaciones de 0,25, 0,125 y -1, los números 20260025, 20260026
  y 20270027, las fechas de la madrugada en invierno y en verano, y que un `datetime` sin
  zona se rechaza (ADR-0012, RF-2, RF-29). Se verifica con `./tests.sh` en verde.
- [ ] 1.2 Añadir `contractmaker/domain/job.py` (`Job`, `JobStatus`, `JobLockedError`) con
  `tests/domain/test_job.py`: un encargo nuevo está en `DRAFT`; con `PDF_GENERATED`,
  cambiar el cliente o el proyecto lanza `JobLockedError` y no cambia nada; tras
  `reopen()` el cambio se acepta (RF-40). Se verifica con `./tests.sh` en verde.

## 2. Persistencia

- [ ] 2.1 Añadir `JobRepository` en `contractmaker/domain/repository.py` e
  `InMemoryJobRepository` en `contractmaker/persistence/memory_repository.py`, con
  `tests/integration/test_job_repository.py` parametrizado por implementación (de
  momento, solo la de memoria): añadir y obtener, guardar un cambio, listar del número más
  alto al más bajo y el último número (vacío y con encargos) (ADR-0014, RF-4). Se
  verifica con `./tests.sh` en verde.
- [ ] 2.2 Añadir `contractmaker/persistence/migrations.py` (la migración 1 crea `jobs`) y
  `contractmaker/persistence/sqlite_repository.py` (`journal_mode=DELETE`,
  `synchronous=FULL`), y añadir la implementación de SQLite al parámetro de
  `test_job_repository.py`, con un test de que los datos siguen ahí al abrir una conexión
  nueva (RF-4). Se verifica con: los tests comunes pasan con las dos implementaciones y
  `./tests.sh` está en verde.
- [ ] 2.3 Completar `migrate()` con la copia previa y el rechazo de versiones posteriores,
  con `tests/integration/test_migrations.py`: una base nueva queda en la versión 1 sin
  copia; con una migración 2 de prueba, queda la copia en versión 1, la base pasa a la 2 y
  conserva los encargos; una base en versión 99 lanza `SchemaTooNewError` (ADR-0014). Se
  verifica con `./tests.sh` en verde.
- [ ] 2.4 Añadir `tests/integration/test_durability.py`: un proceso hijo crea un encargo
  con `SqliteJobRepository`, escribe «saved» y espera; el test lo mata con `SIGKILL` y
  comprueba que el encargo está al abrir la base de datos (RNF-7, ADR-0014). Se verifica
  con: el test pasa diez veces seguidas en un bucle de shell
  (`for i in $(seq 10); do ./tests.sh tests/integration/test_durability.py || break; done`)
  y `./tests.sh` está en verde.
- [ ] 2.5 Añadir `contractmaker/open_jobs.py` (`OpenJobs`) con
  `tests/integration/test_open_jobs.py`, contra SQLite: el mismo encargo pedido dos veces
  es el mismo objeto; cambiar el cliente por una referencia y el proyecto por la otra,
  guardando cada vez, deja los dos cambios en la base de datos; dos creaciones seguidas
  dan números consecutivos con el reloj fijado en 2026 (RNF-7, ADR-0014). Se verifica con
  `./tests.sh` en verde.

## 3. Configuración

- [ ] 3.1 Añadir `contractmaker/domain/catalog.py` y `contractmaker/domain/designer.py`,
  el directorio `config-sample/` (`disenador.toml` ficticio, `firma.png` ficticia generada
  con la biblioteca estándar y `catalogos.toml` con la categoría 140 real, el tipo
  «Perspectiva peatonal interior» y dos tipos de documentación: los dos primeros de la
  plantilla, el plano arquitectónico ortogonal de planta y el de alzado) y
  `contractmaker/configuration/loader.py` para el
  caso sin errores, con `tests/integration/test_configuration.py`: la configuración de
  ejemplo carga con las 12 órdenes y sus tarifas exactas (7,00 € la 140-110, 0,00 € la
  140-107 y 22,00 € el resto), una tarifa `22.10` es exactamente 22,10 € y una `7` es
  7,00 € (ADR-0009, RF-33). Los datos del catálogo se transcriben de
  `docs/flujo actual/plantillas/` (son `.ods` y `.odt`: se leen descomprimiendo su
  `content.xml`), fielmente y carácter a carácter: la 140-100 «Render - Dirección
  creativa» lleva un guion normal y las demás órdenes una raya (–), como en la plantilla;
  no se normaliza. Añadir `contractmaker.configuration` y `tomllib` al test de
  capas. Se verifica con `./tests.sh` en verde.
- [ ] 3.2 Añadir al cargador las validaciones y los mensajes, con tests: error de sintaxis
  con fichero y línea, coma decimal con la explicación del punto, orden habitual
  inexistente, código repetido, orden que no empieza por el código de su categoría,
  tarifa negativa o con 3 decimales, y nombre, email o IBAN vacíos; varios errores de un
  fichero se dan juntos (ADR-0009). Se verifica con `./tests.sh` en verde.
- [ ] 3.3 Añadir el respaldo por bloques, con tests: solo datos del diseñador propios,
  solo catálogos propios, y `disenador.toml` propio sin `firma.png` (firma `None` y un
  aviso) (ADR-0009). Se verifica con `./tests.sh` en verde.

## 4. Aplicación

- [ ] 4.1 Cambiar `main.py` y `contractmaker/app.py` para cargar la configuración al
  arrancar, abrir `SqliteJobRepository` en `CONTRACTMAKER_DATA_DIR` o, sin él, en un
  directorio temporal con el aviso de demostración en `HomePage`, y crear `OpenJobs`.
  Copiar `config-sample/` en la etapa `base` del `Dockerfile`. Añadir
  `CONTRACTMAKER_DATA_DIR` por test en `tests/ui/conftest.py`, y los tests:
  `tests/integration/test_startup.py` (`python main.py` con una configuración rota
  termina con código 1 y el error en la salida de error) y un test de interfaz del aviso
  de demostración. Se verifica con: `./tests.sh` en verde, y la prueba de humo sigue
  pasando con la imagen en modo de demostración.
- [ ] 4.2 Añadir `NewJobForm` y `JobList` a `HomePage`, con `tests/ui/test_job_list.py`:
  crear con «Interiorismos García» muestra el número, el cliente y «en preparación»;
  crear sin cliente funciona; con tres encargos el orden es descendente; el encargo
  aparece sin recargar; dos usuarios que crean un encargo cada uno tienen números
  distintos y consecutivos, y los dos se ven al abrir la página (RF-1, RF-2, RF-5 en su
  porción mínima). Se verifica con `./tests.sh` en verde.

## 5. Arranque y documentación

- [ ] 5.1 Cambiar `start.sh` para pasar `CONTRACTMAKER_DATA_DIR=/data` y, si se indica
  `CONTRACTMAKER_CONFIG_DIR`, montarlo en `/config` en solo lectura (o pararse si no
  existe), y añadir al README la configuración propia y el modo de demostración. Se
  verifica a mano y se anota en el ticket: tras crear un encargo con `./start.sh`, el
  fichero `datos/contractmaker.sqlite3` es del usuario del equipo; tras parar y arrancar,
  el encargo sigue en la lista; con un directorio propio que cambia el nombre del
  diseñador, la aplicación lo usa (se ve en el registro de arranque) y
  `docker inspect` muestra el montaje en solo lectura; sin `CONTRACTMAKER_DATA_DIR`
  (con `docker run` a mano) aparece el aviso de demostración.

## 6. Cierre del ticket

- [ ] 6.1 Actualizar el ticket I0-T2: cada criterio de «Terminado cuando» marcado con su
  evidencia, el cambio de OpenSpec y el estado «hecho». Las comprobaciones a mano (las de
  las tareas 5.x) van en una tabla «Verificación manual» con el formato de la de I0-T1
  (qué se comprobó, resultado, fecha). Se verifica con: cada criterio tiene una tarea
  hecha que lo cubre y `./tests.sh` sigue en verde.

## Workflow follow-up

- Verificar el cambio con `/openspec-verify-change`.
- Revisarlo con `/adversarial-review`; con un veredicto FAIL no se archiva.
- Archivar el cambio en esta misma rama con `/openspec-archive-change`, antes de abrir el
  pull request. Después de archivar, la línea «Cambio de OpenSpec» del ticket apunta a la
  ruta del cambio archivado (`openspec/changes/archive/<fecha>-i0-t2-config-persistence`).
- El usuario hace push de `i0/t2-config-persistence`, abre el pull request y lo fusiona
  con *merge commit* cuando pase `checks`.
