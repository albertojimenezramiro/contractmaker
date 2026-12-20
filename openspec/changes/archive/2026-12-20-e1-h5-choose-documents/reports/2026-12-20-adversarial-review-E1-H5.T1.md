# Revisión adversarial · e1-h5-choose-documents · E1-H5.T1

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H5.T1 (grupo 1 de `tasks.md`). El usuario pidió corregir el hallazgo
el 20/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | El constructor de `Job` acepta dos documentos con la misma descripción | Corregido, con su test (`1f2b301`) |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h5-choose-documents`; cambio `openspec/changes/e1-h5-choose-documents`;
  ticket E1-H5.T1 de
  `docs/backlog/E1-crear-encargo/E1-H5-elegir-la-documentacion-del-cliente.md`.
- Rango revisado: `5d59ab2..9e50796`. Los números de línea de este informe son los de
  `9e50796`.
- Solo el grupo 1 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `9e50796` | Verde: Ruff sin avisos, 471 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| `pytest` con 8 mutantes en un worktree temporal | Mueren 7; el que sobrevive es AR-1 (ver «Mutantes») |
| `grep` de emails e IBAN en el diff | No hay ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Un documento repetido en el constructor (Minor, confirmado)

`add_required_document` impedía pedir dos veces la misma descripción, pero el constructor
guardaba lo que recibía sin comprobarlo (`job.py:125`), aunque `Deliverable` sí valida su
nota al construirse. Un encargo construido así daba el documento dos veces, y al quitarlo
quedaba una copia. Ningún camino lo construía; en E1-H5.T2 lo habría impedido la
restricción de la base de datos, pero no el repositorio en memoria. Ahora el constructor y
`add_required_document` añaden por el mismo método, que lanza
`DuplicateRequiredDocumentError`.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Quitar `_check_unlocked()` al añadir | `add_required_document` | Sí | Muerto (1 test) |
| No ordenar por posición | `required_documents` | Sí | Muerto (5 tests) |
| Insertar al principio en vez de al final | `add_required_document` | Sí | Muerto (3 tests) |
| Numerar las posiciones desde 0 | cargador | Sí | Muerto (1 test) |
| Quitar los repetidos en el constructor | `Job.__init__` | Sí | Sobrevivía: es AR-1 |
| Quitar la comprobación de repetidos al añadir | `add_required_document` | Sí | Muerto (3 tests) |
| Quitar `_check_unlocked()` al quitar | `remove_required_document` | Sí | Muerto (2 tests) |
| Negar la comparación al buscar un documento | `_find_required_document` | Sí | Muerto (11 tests) |
| Desempatar por la descripción | `required_documents` | No | Muerto (razonado): el test del desempate corre en los dos órdenes |
| Copiar otra posición al añadir | `add_required_document` | No | Muerto (razonado): dos tests comprueban la posición |

## Lo que resistió

- Las reglas de la decisión 2 de `design.md` y de la tarea 1.3 tienen cada una su test.
- El bloqueo de «PDF generado» al añadir y al quitar (RF-40).
- El orden con un catálogo reordenado y con posiciones empatadas.
- Las capas (ADR-0003), los nombres del glosario, las citas de los tests y los tipos.
