# Revisión adversarial · e1-h4-choose-deliverables · E1-H4.T2

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor, 1 Question)

Revisión del ticket E1-H4.T2 (grupo 2 de `tasks.md`). El usuario aceptó las propuestas de
los dos hallazgos el 20/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | Ningún test protege la referencia, el índice ni parte de los `NOT NULL` de `deliverables` | Aceptado sin test |
| AR-2 | Question | Confirmado | La clave foránea se declara, pero SQLite no la aplica | Aplazado: apuntado en el README de E2 |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h4-choose-deliverables`; cambio `openspec/changes/e1-h4-choose-deliverables`;
  ticket E1-H4.T2 de `docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`.
- Rango revisado: `fa9266b..038dff1`. Solo el grupo 2 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `038dff1` | Verde: Ruff sin avisos, 413 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| 15 mutantes en un worktree temporal, con `pytest tests/integration tests/domain` | 9 muertos y 6 en verde (ver «Mutantes») |
| 60 procesos que guardan sin parar el mismo encargo, matados con `SIGKILL` en un momento al azar | 0 encargos a medias y 0 guardados confirmados perdidos; en 39, el cierre cayó dentro de una transacción |
| Directorio con permisos `0500` y usuario sin privilegios | `save` y `add` dan `JobNotSavedError`; sigue lo anterior y, al devolver el permiso, se guarda |
| `PRAGMA foreign_keys` e inserción de un entregable de un encargo inexistente | `0`; la fila se acepta (AR-2) |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Restricciones de `deliverables` sin test (Minor, confirmado)

Los tests siguen en verde al quitar de la migración 3 la referencia a `jobs`, el índice o el
`NOT NULL` de `short_name` y `description`. Hoy no cambia ningún dato guardado o leído: el
dominio siempre da textos, y el índice solo afecta al rendimiento. Se acepta, porque un test
solo copiaría la definición de la tabla sin fijar ningún comportamiento. Si E2 activa la
comprobación de la clave foránea, la referencia tendrá entonces su test.

### AR-2 · La clave foránea no se aplica (Question, confirmado)

SQLite no comprueba las claves foráneas si no se activa `PRAGMA foreign_keys`. En este
ticket no hay fallo alcanzable: el encargo se escribe antes que sus entregables, en la misma
transacción, y nada borra encargos. En E2, las horas apuntarán al `id` del entregable, que
cambia en cada guardado y se reutiliza, y unas que no se borraran antes podrían quedar en
otro entregable. Activarla fija una regla para las historias siguientes, así que se decide
al diseñar cómo se guardan las horas.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `COMMIT` fuera del `try` | `transaction.py` | Sí | Muerto (3 tests) |
| Deshacer siempre, sin mirar `in_transaction` | `transaction.py` | Sí | Muerto (3 tests) |
| `BEGIN IMMEDIATE` por `BEGIN` | `transaction.py` | Sí | Equivalente: una sola conexión, y la primera sentencia ya escribe |
| `save` sin transacción | `sqlite_repository.py` | Sí | Muerto (2 tests) |
| `add` sin transacción | `sqlite_repository.py` | Sí | Muerto (2 tests) |
| `save` sin borrar los entregables anteriores | `sqlite_repository.py` | Sí | Muerto (5 tests) |
| Borrar los entregables de todos los encargos | `_DELETE_DELIVERABLES` | Sí | Muerto (1 test) |
| `ORDER BY id DESC` en `get` | `sqlite_repository.py` | Sí | Muerto (10 tests) |
| `ORDER BY id DESC` en `list_jobs` | `sqlite_repository.py` | Sí | Muerto (10 tests) |
| Sin `ORDER BY` en `get` | `sqlite_repository.py` | Sí | Equivalente hoy; la cláusula se queda, porque ese orden no está garantizado |
| Sin `ORDER BY` en `list_jobs` | `sqlite_repository.py` | Sí | Equivalente hoy, por lo mismo |
| Sin el índice | `migrations.py` | Sí | Superviviente (AR-1) |
| Sin `REFERENCES` | `migrations.py` | Sí | Superviviente (AR-1, AR-2) |
| Sin `NOT NULL` en `short_name` y `description` | `migrations.py` | Sí | Superviviente (AR-1) |
| El repositorio en memoria comparte los entregables | `memory_repository.py` | Sí | Muerto (1 test) |
| Quitar `list(...)` en `Job.__init__` | `job.py` | No | Muerto, razonado |
| Asignar la nota en el constructor sin validarla | `Deliverable.__init__` | No | Muerto, razonado |

## Lo que resistió

- Los scenarios de `job-storage` que tocan al ticket tienen test y comprueban su `THEN`; los
  dos de las pestañas están asignados a E1-H4.T4 y E1-H4.T5.
- Los fallos al insertar y al confirmar, en `add` y en `save`: queda lo anterior entero y el
  guardado siguiente funciona.
- Los fallos de escritura llegan como `JobNotSavedError`, y los de programación salen tal
  cual (ADR-0018).
- La migración: las dos anteriores no cambian, y la copia previa se abre y se comprueba.
- Un encargo con «PDF generado» se lee con sus entregables y sigue bloqueado (AR-1 de la
  revisión de E1-H4.T1, cerrado).
- El orden se conserva también después de quitar y añadir, y las transacciones no se anidan.
- `list_jobs` hace dos consultas, sea cual sea el número de encargos. El revisor no repitió
  la medición en Chrome ni la comprobación a mano con `./start.sh`.
- El diff no toca importes, fechas, el `Host` ni la configuración, y no tiene emails, IBAN ni
  imágenes.
