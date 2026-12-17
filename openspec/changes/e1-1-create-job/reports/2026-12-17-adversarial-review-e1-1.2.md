# Revisión adversarial · e1-1-create-job · E1-1.2

**Fecha:** 17/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 2 Major, 2 Minor, 1 Question)

Revisión del ticket E1-1.2 (grupo 3 de `tasks.md`). Los dos Major y los dos Minor están
resueltos, y la pregunta queda escrita en el diseño para E1-3; el ticket puede ir a pull
request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | Ningún test fija el formato con que se guarda la fecha | Arreglado (9fd7b0b) |
| AR-2 | Major | Confirmado | En `save()`, una restricción rota se presentaría como «no guardado» sin que ningún test lo note | Arreglado (aa6994c) |
| AR-3 | Minor | Confirmado | Un error de SQL también es un `OperationalError` y se presentaría como «no guardado» | Arreglado (1846cef) y decisión 3 de `design.md` (35b6d54) |
| AR-4 | Minor | Confirmado | El test de cierre forzado no mira la lista que nombra CA-9 | Arreglado (f31cd1b) |
| AR-5 | Question | Dudoso | Un guardado que falla deja el cambio en el encargo abierto | Escrito en «Risks / Trade-offs» de `design.md` para decidirlo en E1-3 (35b6d54) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-1.2-save-start-date`; cambio `openspec/changes/e1-1-create-job`; ticket
  E1-1.2 de `docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md`.
- Rango revisado: `5dac368..a43a3f2`. Los números de línea de este informe son los de
  `a43a3f2`.
- Solo el grupo 3 de `tasks.md`; el grupo de E1-1.3 queda fuera.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `a43a3f2` | Verde: Ruff sin avisos, 255 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket, y la imagen de producción sin `/app/dev` |
| 6 mutantes en un worktree temporal, con `./tests.sh` completo | 4 mueren y 2 sobreviven |
| Una sentencia con una columna que no existe, en Python 3.14 | `OperationalError` con el código `SQLITE_ERROR` |
| `git worktree list` y `git status` al terminar | El worktree temporal está borrado y el repositorio, limpio |

## Hallazgos

### AR-1 · Ningún test fija el formato con que se guarda la fecha (Major, confirmado)

- **Evidencia:** `contractmaker/persistence/sqlite_repository.py:26` guarda con
  `isoformat()` y `:57` lee con `date.fromisoformat()`, como dice la decisión 5. Con el
  mutante que guarda y lee como `%Y-%d-%m`, los 255 tests siguen en verde: todos van y
  vuelven por el mismo repositorio y ninguno lee la columna.
- **Fallo:** el fichero guardaría «2027-05-02» para el 5 de febrero. Una consulta SQL,
  una migración o una herramienta externa lo leerían como el 2 de mayo: el error
  silencioso de día y mes de la nota de riesgo del ticket, pero en disco.
- **Arreglo:** `9fd7b0b` añade un test solo de SQLite que guarda el 05/02/2027 y el
  13/01/2027 y lee la columna en crudo, ordenada por fecha: «2027-01-13» y «2027-02-05».
  Comprobado: el mutante muere.

### AR-2 · En `save()`, una restricción rota se presentaría como «no guardado» (Major, confirmado)

- **Evidencia:** la decisión 3 dice que una restricción rota distinta del número
  repetido sale tal cual, pero `test_other_broken_constraints_are_not_reported_as_a_duplicate`
  (`tests/integration/test_job_repository.py:159`) solo prueba `add()`. Con el mutante
  `_is_write_failure = not isinstance(error, sqlite3.ProgrammingError)`
  (`sqlite_repository.py:47`), los tests siguen en verde.
- **Fallo:** un fallo de programación al guardar llegaría al diseñador como «Comprueba
  que se puede escribir en el directorio de datos», y revisaría los permisos en vano.
- **Arreglo:** `aa6994c` añade un test en el que guardar un encargo con el cliente a
  `NULL` lanza `IntegrityError`. Comprobado: el mutante muere.

### AR-3 · Un error de SQL también es un `OperationalError` (Minor, confirmado)

- **Evidencia:** `sqlite_repository.py:47` traducía cualquier `OperationalError`, y
  SQLite también lo lanza para un SQL que no encaja con el esquema, con el código
  genérico `SQLITE_ERROR`. La decisión 3 daba por hecho que todo `OperationalError` es
  un fallo de escritura.
- **Fallo:** un fallo en una sentencia o en una migración futura saldría en pantalla
  como un problema de permisos. La causa seguía encadenada para el registro.
- **Arreglo:** `1846cef` deja salir tal cual el `OperationalError` con `SQLITE_ERROR`;
  los fallos de escritura tienen códigos propios (`SQLITE_READONLY`, `SQLITE_FULL`,
  `SQLITE_IOERR`, `SQLITE_BUSY`…). El test usa una base sin la columna `start_date`, al
  crear y al guardar. `35b6d54` lo escribe en la decisión 3.

### AR-4 · El test de cierre forzado no mira la lista que nombra CA-9 (Minor, confirmado)

- **Evidencia:** el `THEN` de «Cierre forzado» dice que el encargo «está en la lista de
  encargos», pero `tests/integration/test_durability.py:43` usaba `get()`.
- **Fallo:** si `list_jobs()` leyera mal la fila, el test de CA-9 no lo vería.
- **Arreglo:** `f31cd1b` busca el encargo en `list_jobs()`.

### AR-5 · Un guardado que falla deja el cambio en el encargo abierto (Question, dudoso)

- **Evidencia:** `OpenJobs.save()` (`contractmaker/open_jobs.py:37-38`) no deshace el
  cambio del objeto que comparten las pestañas cuando `save()` lanza `JobNotSavedError`.
  El revisor citaba `open_jobs.py:160-161`, que no existe; lo que describía es real.
- **Fallo:** cuando E1-3 permita editar, un cambio no guardado se vería como guardado en
  todas las pestañas, y el siguiente guardado que funcione lo escribiría sin avisar.
- **Por qué es dudoso:** depende de la edición de encargos, que llega con E1-3, y de si
  «no dejar nada a medias» se refiere solo a la base de datos o también al encargo
  abierto, que no está escrito.
- **Resolución:** `35b6d54` lo añade a «Risks / Trade-offs» del diseño: la base de datos
  conserva lo último que se guardó, y qué pasa con el encargo abierto se decide en E1-3.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Quitar `start_date = excluded.start_date` del `UPSERT` | `sqlite_repository.py:20` | Sí | Muere |
| `_is_write_failure` sin la base dañada | `sqlite_repository.py:47` | Sí | Muere |
| `_is_write_failure` = todo menos `ProgrammingError` | `sqlite_repository.py:47` | Sí | Sobrevivía; muere tras `aa6994c` (AR-2) |
| Guardar y leer la fecha como `%Y-%d-%m` | `sqlite_repository.py:26,57` | Sí | Sobrevivía; muere tras `9fd7b0b` (AR-1) |
| Migración 2 con `NOT NULL DEFAULT '2027-01-01'` | `migrations.py:35` | Sí | Muere |
| Migración 2 con `DEFAULT '2027-01-01'` | `migrations.py:35` | Sí | Muere |
| `_to_row` siempre sin fecha | `sqlite_repository.py:26` | No | Razonado: muere |
| `_copy` sin fecha | `memory_repository.py:8` | No | Razonado: muere |
| `and` en vez de `or` en `_is_write_failure` | `sqlite_repository.py:47` | No | Razonado: muere |
| Quitar la migración 2 de `MIGRATIONS` | `migrations.py:39` | No | Razonado: muere |

## Descartados

Ninguno.

## Lo que se intentó refutar y resistió

- **Especificación contra código:** los 11 scenarios de `job-storage` del ticket tienen
  un test que comprueba su `THEN`, incluidos «El número no se pierde» con SQLite y la
  copia en la versión 1 sin `start_date`.
- **Durabilidad:** la migración 2 corre después de la copia, en su transacción y con
  `synchronous=EXTRA`; `add()` y `save()` siguen siendo una sola sentencia en
  autocommit.
- **Bloqueo (RF-40):** la persistencia no abre caminos nuevos para cambiar un encargo
  con el PDF generado; `set_start_date` comprueba el bloqueo.
- **Capas:** `JobNotSavedError` está en el dominio, que no importa la persistencia.
- **Glosario y estilo:** `start_date` es el término del glosario; código y tests en
  inglés, con anotaciones, y cada test cita su RF, RNF o ADR.
- **Fechas:** la fecha se guarda sin hora, así que no le afecta la zona horaria.
- **Privacidad:** los nombres son los ejemplos del glosario; no hay firmas, IBAN ni
  emails.
