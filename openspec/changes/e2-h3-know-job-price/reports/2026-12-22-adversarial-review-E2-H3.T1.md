# Revisión adversarial · E2-H3.T1

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS WITH GAPS (dos Major y un Minor).
**Estado tras resolverlos:** AR-1, AR-2 y AR-3 corregidos con la aprobación del usuario; los tres
cerrados.
**Rango revisado:** `64eb7d8..d266d28`, los cuatro commits con el ámbito `E2-H3.T1` de las tareas
1.1 a 1.4. Las correcciones (`f43e268`, `68db75b`, `27ab7f2` y `190fb69`) no pasaron por otra
revisión.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `d266d28` | verde: 739 tests, cobertura del 99 % (solo `estimate.py:67-69`, fuera del diff), Ruff limpio, prueba de humo bien |
| Script en `contractmaker:test` con unas horas de 4·10²⁴ en una orden a 22 €/h | `set_hours` las aceptaba y después `job.total()` lanzaba `InvalidQuantityError` (AR-1) |
| `./tests.sh` con los mutantes ejecutados | un superviviente (AR-2) |
| `./tests.sh` tras las correcciones, en `190fb69` | verde: 745 tests |
| Mutante de AR-2 (`_rounded_product` sin la trampa `Inexact`) contra los tests nuevos | muerto por los dos casos |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Un encargo podía guardar horas cuyo total no se puede calcular y dejar la lista sin abrir · Major · Confirmado · Corregido

`Job.set_hours` solo comprobaba que cupieran el importe de la orden y el del entregable. Con unas
horas de 4·10²⁴ en una orden a 22 €/h, el importe del entregable (88·10²⁴ €) cabía, pero
`job.total()` lanzaba `InvalidQuantityError`, y `job_row` lo llama sin capturar nada: la lista de
encargos no se abría, tampoco tras reiniciar, porque el dato ya estaba en SQLite. Antes de E2-H3,
`job_total` devolvía siempre 0,00 € y ese camino no existía. Dos entregables que caben por separado y
no juntos daban lo mismo con el subtotal.

**Decisión del usuario:** corregirlo con un scenario nuevo. **Corrección:** el requisito «Horas
cuyo importe no se puede calcular» de `estimates` pasa a cubrir los importes del encargo, con dos
scenarios nuevos, y la decisión 1 del diseño lo recoge (`f43e268`). `Job.set_hours` rechaza con
`InvalidQuantityError`, sin cambiar nada, unas horas con las que no se puede calcular el último de los
importes del encargo (`68db75b`). Tests del dominio y de la interfaz, con la lista abriéndose después.

### AR-2 · El test de «un importe que no cabe» no detectaba que el IVA o el anticipo redondeasen dos veces · Major (por la regla de supervivientes en dinero; alcance real, más de 10²⁴ €) · Confirmado · Corregido

La base del test (27 nueves y `.99`) ya fallaba en `_fit_to_cent`, con o sin la trampa `Inexact`, así que
el mutante «`vat` sin la trampa» sobrevivía con los 739 tests en verde. El ejemplo que proponía el
revisor (`1234567890123456789012345.67`) sí da un IVA exacto de 28 cifras; el que sirve es una base
cuyo producto tiene 29. **Corrección:** dos casos (`9999999999999999999999999.99` para el IVA y
`99999999999999999999999999.99` para el anticipo), que matan el mutante, y el docstring del test
anterior, que decía lo que no probaba (`27ab7f2`).

### AR-3 · `InvalidQuantityError` seguía diciendo «Hours or a rate» · Minor · Confirmado · Corregido

La lanzan también `vat`, `deposit` y `sum_amounts` sobre importes. **Corrección:** el docstring dice que es
una cantidad o un importe que no se puede aceptar ni calcular exactamente (`190fb69`).

## Mutantes

| Mutante | Estado |
|---|---|
| `ROUND_HALF_UP` → `ROUND_HALF_EVEN` en `round_to_cent` | muerto |
| `vat` sin la trampa `Inexact` | superviviente; muerto tras AR-2 |
| `final_payment` devuelve el anticipo | muerto |
| La lista pinta `subtotal` en vez de `total` | muerto |
| `deposit` con `ROUND_HALF_EVEN` y sin trampa | muerto |
| `VAT_RATE` 0,21 → 0,20; `subtotal` sin el último entregable | muertos (razonados) |
| `total()` con `self.vat()`; `final_payment` sin `sum_amounts` | equivalentes |

## Descartados

Ninguno.

## Lo que resistió

- Todos los scenarios de `calculations` de T1 tienen su test, con los `THEN` exactos, y también los
  precios de CA-2, CA-4, CA-5 y CA-10 y que los dos pagos suman el total.
- Las horas de 20230023 coinciden con el `.ods`; los importes de cada entregable de los dos contratos
  están fijados en `tests/domain/test_reference_jobs.py`.
- No hay ningún `float`; solo `calculation.py` redondea, con `ROUND_HALF_UP`, y la trampa `FloatOperation`
  sigue activa.
- El dominio no importa la interfaz ni la persistencia, y los nombres son los de «En código» del glosario.
- Todos los tests nuevos citan su RF, RNF o ADR.
- El diff no toca la persistencia, el filtro de `Host`, el bloqueo de RF-40 ni las fechas.
- Ni emails, ni IBAN, ni firmas en el diff.
