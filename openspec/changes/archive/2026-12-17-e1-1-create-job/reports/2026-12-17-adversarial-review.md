# Revisión adversarial · e1-1-create-job · E1-1.1

**Fecha:** 17/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 2 Major, 2 Minor)

Revisión del ticket E1-1.1 (grupo 1 de `tasks.md`). Los dos Major y los dos Minor están
resueltos; el ticket puede ir a pull request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | Los tests de `parse_date` no fijan el formato exacto «dd/mm/aaaa» | Arreglado (fea1e30) |
| AR-2 | Major | Confirmado | El test de encargo no guardado no comprueba que el encargo quede fuera de `OpenJobs` | Arreglado (84cffcd) |
| AR-3 | Minor | Confirmado | `design.md` describe una expresión regular distinta de la implementada | Arreglado (f9cdbf8) |
| AR-4 | Minor | Dudoso | `OpenJobs.create()` acepta una fecha que ningún repositorio guarda todavía | Resuelto con el orden de fusión en `tasks.md` (cff2071) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-1.1-job-start-date`; cambio `openspec/changes/e1-1-create-job`; ticket
  E1-1.1 de `docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md`.
- Rango revisado: `2fd3e12..0ebeea9`. Los números de línea de este informe son los de
  `0ebeea9`.
- Solo el grupo 1 de `tasks.md`; los grupos de E1-1.4, E1-1.2 y E1-1.3 quedan fuera.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `0ebeea9` | Verde: Ruff sin avisos, 208 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket |
| Mutantes A a D en un worktree temporal, con `./tests.sh` completo | Los cuatro sobreviven (208 tests en verde en cada uno) |
| `parse_date` sin mutar con «05/02/27», «105/02/2027», «05/02/20271» y «0005/02/2027» | Rechaza los cuatro: el código está bien, los tests no lo fijaban |
| `InMemoryJobRepository().add()` de un encargo con fecha y después `get()` | Devuelve `start_date` vacía |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Los tests de `parse_date` no fijan el formato exacto «dd/mm/aaaa» (Major, confirmado)

- **Evidencia:** `contractmaker/domain/formats.py:7` y `:22`. Con `fullmatch` cambiado por
  `search` o por `match`, o con el año `[0-9]{4}` cambiado por `[0-9]{2,4}`, los tests
  siguen en verde: ninguno de los textos rechazados de `tests/domain/test_formats.py` era
  una fecha válida con caracteres de más ni un año de 2 cifras.
- **Fallo:** con esos mutantes, «105/02/2027» o «05/02/20271» pasan por el 05/02/2027 y
  «05/02/27» por el año 27. Es el error silencioso de la nota de riesgo de E1-1.1: una
  fecha válida pero distinta, que movería los plazos del contrato (RF-18, RF-19).
- **Arreglo:** `fea1e30` añade «05/02/27», «105/02/2027» y «05/02/20271» a los textos
  rechazados. Comprobado: los tres mutantes mueren.

### AR-2 · El test de encargo no guardado no comprueba que el encargo quede fuera de `OpenJobs` (Major, confirmado)

- **Evidencia:** `contractmaker/open_jobs.py:32-33`. Si el encargo se guarda en memoria
  antes de `repository.add()`, el test
  `test_a_job_that_cannot_be_saved_is_not_open_and_does_not_take_its_number` sigue en
  verde: solo miraba `list_jobs()`, que recorre el repositorio y no los encargos abiertos.
- **Fallo:** tras un `JobNotSavedError`, `open_jobs.get(20260025)` devolvería un encargo
  que nunca se guardó, y la página del encargo (E1-3) lo abriría y lo editaría (RNF-7).
- **Arreglo:** `84cffcd` comprueba además que `get(20260025)` lanza `KeyError`.
  Comprobado: el mutante muere.

### AR-3 · `design.md` describe una expresión regular distinta de la implementada (Minor, confirmado)

- **Evidencia:** la decisión 1 de `design.md` decía `^\d{2}/\d{2}/\d{4}$`; el código usa
  `[0-9]` desde `0ebeea9`, porque `\d` acepta cifras de otras escrituras.
- **Fallo:** quien siguiera el diseño volvería a `\d`.
- **Arreglo:** `f9cdbf8` pone `[0-9]{2}/[0-9]{2}/[0-9]{4}` con `fullmatch` y explica por
  qué no `\d`.

### AR-4 · `OpenJobs.create()` acepta una fecha que ningún repositorio guarda todavía (Minor, dudoso)

- **Evidencia:** `contractmaker/persistence/memory_repository.py:7-8` (`_copy` pierde
  `start_date`), `contractmaker/persistence/sqlite_repository.py:12-13` (sin la columna) y
  `contractmaker/domain/repository.py:16,20` (el contrato promete `JobNotSavedError`, que
  SQLite aún no lanza). Todo es trabajo previsto de E1-1.2.
- **Fallo:** si E1-1.3, que pasa la fecha desde la pantalla, se fusionara antes que
  E1-1.2, la fecha se perdería al reiniciar sin ningún aviso.
- **Por qué es dudoso:** la historia dice que E1-1.2 «solo impide cerrar» E1-1.3, pero no
  dice expresamente que no se fusione antes.
- **Resolución:** `cff2071` añade a «Workflow follow-up» de `tasks.md` que el pull request
  de E1-1.3 no se fusiona en `main` antes que el de E1-1.2. La otra propuesta del
  revisor, copiar ya `start_date` en el repositorio en memoria, se descartó porque
  adelanta la tarea 3.2 de E1-1.2.

## Mutantes

| Mutante | Dónde | Cómo se probó | Resultado |
|---|---|---|---|
| A: `fullmatch` cambiado por `search` | `formats.py:22` | Ejecutado | Sobrevivía (AR-1); muere tras `fea1e30` |
| B: `fullmatch` cambiado por `match` | `formats.py:22` | Ejecutado | Sobrevivía (AR-1); muere tras `fea1e30` |
| C: año `[0-9]{4}` cambiado por `[0-9]{2,4}` | `formats.py:7` | Ejecutado | Sobrevivía (AR-1); muere tras `fea1e30` |
| D: guardar en memoria antes de `add()` | `open_jobs.py:32-33` | Ejecutado | Sobrevivía (AR-2); muere tras `84cffcd` |
| Quitar `.strip()` en `parse_date` | `formats.py:19` | Razonado | Muere |
| Día y mes intercambiados | `formats.py:26` | Razonado | Muere |
| `return None` en vez de `raise InvalidDateError` | `formats.py:29` | Razonado | Muere |
| Quitar el relleno a 4 cifras del año | `formats.py:35` | Razonado | Muere |
| Quitar el bloqueo en `set_start_date` | `job.py` | Razonado | Muere |
| Quitar `.strip()` en el constructor o en un setter | `job.py` | Razonado | Muere |
| No pasar el proyecto o la fecha en `create` | `open_jobs.py:31` | Razonado | Muere |
| Zona de Madrid cambiada por UTC en `contract_date` | `calculation.py` | Razonado | Muere |

## Descartados

Ninguno.

## Lo que se intentó refutar y resistió

- **Criterios del ticket:** CA-6 y CA-7 en `test_next_contract_number` (20260031 →
  20260032 y 20260032 → 20270033); CA-8 en `test_the_year_of_a_new_job_is_the_one_in_spain`
  (20260032 y las 23:30 UTC del 31/12/2026 → 20270033); CA-11 desde el encargo 40 del año,
  con los dos siguientes y los tres en la lista. Los scenarios «El día va antes que el
  mes» y «29 de febrero de un año no bisiesto» tienen test.
- **Bloqueo (RF-40):** `set_start_date` comprueba el bloqueo y `start_date` no se puede
  asignar directamente.
- **Fechas:** `parse_date` devuelve `date` sin hora; el año del número sale de
  `contract_date`, que exige zona y convierte a Europe/Madrid; `format_date` no usa
  `strftime`.
- **Capas (ADR-0003, ADR-0016):** `formats.py` y `job.py` solo importan de la biblioteca
  estándar; `JobNotSavedError` está en `job.py`, que la interfaz puede importar.
- **Glosario, estilo y citas:** `start_date` es el término de «Fecha de comienzo»; todas
  las funciones nuevas llevan anotaciones; código en inglés y mensaje al diseñador en
  castellano; cada test cita su RF, RNF o ADR.
- **Privacidad y acceso local:** sin emails, IBAN ni firmas en el diff; la prueba de humo
  sigue dando 400 a un `Host` ajeno, también en el WebSocket.
- **Bordes de `parse_date`:** año 0000, día 00, cifras arábigo-índicas, espacios en los
  extremos y texto vacío.
