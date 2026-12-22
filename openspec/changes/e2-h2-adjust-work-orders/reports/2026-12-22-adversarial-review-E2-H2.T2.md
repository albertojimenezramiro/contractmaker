# Revisión adversarial · E2-H2.T2

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS (dos hallazgos Minor, sin Major ni Blocker).
**Estado tras resolverlos:** AR-1 está corregido, en el test y en el ticket del backlog, con la aprobación del
usuario; AR-2 se deja para E2-H2.T3, que ya toca el fichero. Los arreglos no pasaron por otra revisión: cambian un
docstring y tres frases del backlog.
**Rango revisado:** `d97449b..50bc23e`, los dos commits del ticket con el ámbito `E2-H2.T2`. No tocan código de
producción: solo `config-sample/catalogos.toml`, `tests/integration/test_configuration.py` y `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `50bc23e` | verde: 734 tests, prueba de humo y comprobaciones de la imagen bien |
| `./tests-browser.sh` en `50bc23e` | verde: 10 tests |
| Las 29 órdenes de la hoja «órdenes de trabajo» de la plantilla `.ods`, comparadas por programa con el TOML | coinciden en orden, código, descripción (byte a byte, con guiones largos y cortos) y tarifa |
| `git diff --name-only d97449b..HEAD -- contractmaker/ main.py` | vacío |
| 3 mutantes ejecutados en un worktree temporal, con la suite completa | 3 muertos |
| 2 mutantes más, razonados y no ejecutados | muertos |
| `./tests.sh` tras la corrección de AR-1 | verde (734) |

## Hallazgos

### AR-1 · Dos textos repiten la errata de H-57, que se resolvió como «no procede» · Minor · Confirmado · Corregido

El docstring de `test_sample_catalog_has_the_29_work_orders_of_the_template_with_their_exact_rates` decía que la
plantilla da el 110-100 también a «Presupuestos – presupuesto para futuro cliente». H-57 se resolvió el 21/12/2026
como «no procede»: la plantilla ya da el 110-101, y la repetición solo está en la copia de la hoja del ejemplo
20240024. El ticket (`docs/backlog/E2-estimar-precio-y-plazo/E2-H2-ajustar-las-ordenes-de-un-entregable.md`, líneas
87-91) habla de «la corrección de H-57» y de comparar «salvo el código 110-101», como si el catálogo se apartara de
la plantilla. Los datos del catálogo son correctos; lo que engaña es la redacción: quien la lea podría añadir una
excepción a RF-32, que solo admite dos, o dejar de comprobar ese código contra la plantilla.

**Decisión del usuario:** corregir el docstring, y proponer la redacción nueva del ticket, que el usuario aprobó.
**Corrección:** el docstring dice ahora que la plantilla da el 110-101 y que solo la copia de la hoja del ejemplo
20240024 repite el 110-100 (`b5ad60e`). En el ticket, la entrega ya no cita la 110-101, la talla ya no habla de
«la corrección de H-57» y la nota de riesgo compara las 29 órdenes con la plantilla sin excepción.

### AR-2 · `dev/component_catalog.py` sigue diciendo que las posiciones son las del catálogo de ejemplo · Minor · Confirmado · Aplazado a E2-H2.T3

`dev/component_catalog.py:87-94` dice «Work orders as in the sample catalog» y da a la 140-100, 140-103, 140-104,
140-107 y 140-110 las posiciones 1, 4, 5, 8 y 11; con el catálogo nuevo son 11, 14, 15, 18 y 21. Hoy no cambia lo
que se ve, porque el orden relativo es el mismo, pero en T3 el catálogo de estados mostrará el `WorkOrderPicker` y
una orden de otra categoría junto a estas, y la colocaría en un sitio que la aplicación no produce.

**Decisión del usuario:** dejarlo para E2-H2.T3, que ya toca el fichero (tarea 3.3, catálogo de estados).

## Mutantes

| Mutante | Estado |
|---|---|
| Guion largo por guion corto en la 130-102 | muerto |
| Tarifa de la 150-104 de 0,00 a 22,00 | muerto |
| Categorías 150 y 160 intercambiadas | muerto |
| El 110-101 vuelve a ser 110-100 (la errata de H-57) | muerto (razonado: el cargador rechaza el código repetido) |
| «Misc» en minúscula | muerto (razonado) |

## Descartados

Ninguno.

## Fuera del ticket

`contractmaker/ui/estimate.py:67-69` (la rama `except InvalidQuantityError` de `has_written_hours`) no tiene
cobertura. Viene de E2-H1.T5 (`a72026b`): `parse_hours` no lanza esa excepción con una cantidad enorme, y el test
`test_removing_a_deliverable_with_hours_too_big_to_take_written_asks_first` pasa por la rama `> 0`. Se revisará
aparte.

## Lo que resistió

- Los scenarios «Catálogo de ejemplo» y «Los 8 tipos de entregable de la plantilla»: tests de igualdad exacta de las
  7 categorías en orden, las 29 órdenes una a una, los 8 tipos con la 140-100 a la 140-111 y los 6 tipos de
  documentación.
- El dinero (RNF-3, ADR-0012): las tarifas se leen como `Decimal`, y el test de decimales exactos apunta a la
  120-100 por su código, no por su posición.
- Los tests ajustados: la primera `tarifa = 22.00` es la 120-100, la «categoría n.º 5» y la «línea 35» acertaron en
  el elemento que nombran.
- Los consumidores del ejemplo en `tests/ui` y `tests/browser` buscan por código, no por posición.
- La configuración (ADR-0009): sin claves nuevas; las validaciones de siempre siguen con sus tests en verde.
- Que el diff no lleva emails, IBAN ni firmas.
- Las reglas del proyecto: los tests nuevos citan ADR-0009, RF-32, RF-33 y RF-41, están en inglés y llevan tipos.
