# Revisión adversarial · e1-h5-choose-documents · E1-H5.T2

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 0 Minor)

Revisión del ticket E1-H5.T2 (grupo 2 de `tasks.md`). No hubo hallazgos.

## Alcance

- Rama `e1/e1-h5-choose-documents`; cambio `openspec/changes/e1-h5-choose-documents`;
  ticket E1-H5.T2 de
  `docs/backlog/E1-crear-encargo/E1-H5-elegir-la-documentacion-del-cliente.md`.
- Rango revisado: `426280f..6c616c7`. Los números de línea de este informe son los de
  `6c616c7`.
- Solo el grupo 2 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `6c616c7` | Verde: Ruff sin avisos, 497 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| `pytest` con 9 mutantes en un worktree temporal | Mueren 8; el otro es equivalente (ver «Mutantes») |
| `grep` de emails e IBAN en el diff | No hay ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Leer sin `ORDER BY id` los documentos de un encargo | `get` | Sí | Muerto (2 tests) |
| Leer sin `ORDER BY id` los documentos de la lista | `list_jobs` | Sí | Equivalente: sin filtro, SQLite recorre la tabla en ese mismo orden |
| No borrar los documentos antes de insertarlos | `save` | Sí | Muerto |
| No borrar ni insertar documentos | `save` | Sí | Muerto (9 tests) |
| No insertar documentos | `add` | Sí | Muerto (11 tests) |
| Guardar los documentos fuera de la transacción | `save` | Sí | Muerto (2 tests) |
| Quitar `UNIQUE (contract_number, description)` | migración 4 | Sí | Muerto (1 test) |
| Devolver los encargos sin documentos | `list_jobs` | Sí | Muerto (13 tests) |
| Insertar los documentos en orden inverso | `_insert_required_documents` | Sí | Muerto (2 tests) |
| No copiar los documentos en el repositorio en memoria | `_copy` | No | Muerto (razonado): los tests comunes fallarían en memoria |
| Insertar los documentos fuera de la transacción | `add` | No | Muerto (razonado): quedaría el encargo tras un fallo |

## Lo que resistió

- Cada scenario de `job-storage` de este ticket tiene su test; los de dos pestañas van en
  E1-H5.T4. «La documentación no depende del catálogo» se cumple por estructura: la
  persistencia no consulta el catálogo y los textos de los tests no están en ninguno.
- El guardado todo o nada, la migración tras la copia previa y el cierre forzado (RNF-7).
- La lista lee la documentación, así que un guardado posterior no la borra.
- El orden y el desempate entre posiciones iguales (RF-12, RF-39) y el bloqueo (RF-40).
- El modelo de datos del `README.md` coincide con el esquema.
