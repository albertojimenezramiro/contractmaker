# Revisión adversarial · E2-H1.T2

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major y un Minor).
**Estado tras resolverlos:** AR-1 y AR-2 corregidos con la aprobación del usuario; los dos cerrados.
**Rango revisado:** `04562c8..20b0628`, los siete commits con el ámbito `E2-H1.T2` desde el final
de T1. El ADR-0022 (`12a0058`, tarea 2.1) quedó entre los commits de T1, así que no entra en el
rango: es un documento ya aceptado por el usuario. Las correcciones (`623b9e3` y `e366cf7`) son
tests y una fila de documentación y no pasaron por otra revisión.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `20b0628` | verde: 635 tests, cobertura del 100 %, Ruff limpio, prueba de humo bien |
| `./tests.sh` con los cuatro mutantes ejecutados | dos muertos y dos supervivientes (AR-1) |
| `./tests.sh` tras las correcciones, en `e366cf7` | verde: 638 tests |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Ningún test detecta que las horas o la tarifa se guarden pasando por `float` · Major · Confirmado · Corregido

`sqlite_repository.py:258` guarda `str(line.hours)` y `:238`, `str(work_order.rate)`. Con
`float(...)` en su lugar, los 243 tests de integración seguían en verde: SQLite devuelve «0.33»
con 15 cifras significativas y `Decimal("22.5") == Decimal("22.50")`. Unas horas de 19 cifras,
que el dominio acepta, perderían decimales sin ningún error. El riesgo del `design.md`
prometía un test que releyera 0,33 y 22,50 exactos y no lo cumplía.

**Decisión del usuario:** el test del texto guardado y el caso largo. **Corrección:** dos
tests, uno que lee el texto de `estimate_lines.hours` y `job_work_orders.rate` (`'22.50'`) y otro
con 12345678901234567,89 horas en los dos repositorios. Con la corrección, los dos mutantes mueren
(`623b9e3`).

### AR-2 · La fila de RNF-6 decía que la lista mostraba el importe total calculado · Minor · Confirmado · Corregido

`job_total` devuelve siempre 0,00 € hasta E2-H3, así que la medición no incluye el coste de
calcular totales. **Decisión del usuario:** corregir la fila y dejar anotado que E2-H3 repite la
medición. **Corrección:** la fila dice «con un importe total de 0,00 €» y «E2-H3 tiene que repetir
la medición con el total real» (`e366cf7`). La nota va en la propia fila y no en el README de E2,
porque ningún documento de E2-H3 recoge hoy esa medición.

## Mutantes

| Mutante | Estado |
|---|---|
| `str(line.hours)` → `float(line.hours)` | superviviente; muerto tras AR-1 |
| `str(work_order.rate)` → `float(work_order.rate)` | superviviente; muerto tras AR-1 |
| `hours TEXT` → `hours REAL` en la migración 5 | muerto |
| `JOIN` de las líneas sin `contract_number` | muerto |
| Quitar `PRAGMA foreign_keys=ON`, `_DELETE_LINES`, `_insert_work_orders` en `add` o el índice de `estimate_lines` | muertos (razonados) |
| Quitar el orden de inserción de las órdenes fijadas, o el `WHERE` de `get` | equivalentes: no se observan |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario nuevo o modificado de `job-storage` en T2 tiene su test de integración.
- Líneas, órdenes fijadas, entregables y documentos van en una sola transacción, borrando antes
  los hijos y escribiendo antes los padres; la copia previa se hace antes de migrar.
- Una violación de clave foránea sale como `IntegrityError`, no como `JobNotSavedError`.
- Un encargo con «PDF generado» se lee con sus horas y sigue bloqueado.
- El repositorio en memoria copia los entregables, y un cambio sin guardar no se queda.
- Ni emails, ni IBAN, ni firmas en el diff.
