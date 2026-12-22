# Revisión adversarial · E2-H2.T1

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS (un hallazgo Minor, sin Major ni Blocker).
**Estado tras resolverlo:** el hallazgo está cerrado con la aprobación del usuario, con un test. El test
nuevo no pasó por otra revisión; sí se comprobó que mata el mutante que sobrevivía.
**Rango revisado:** `5e678ef..173a070`, los tres commits del ticket con el ámbito `E2-H2.T1`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `173a070` | verde: 732 tests, `domain/job.py` al 100 %, prueba de humo y comprobaciones de la imagen bien |
| 7 mutantes ejecutados en un worktree temporal, con la suite completa | 6 muertos y 1 superviviente (AR-1) |
| 3 mutantes más, razonados y no ejecutados | muertos |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |
| `./tests.sh` tras la corrección, y con el mutante de AR-1 puesto a mano | verde (732); con el mutante, falla el test nuevo |

## Hallazgos

### AR-1 · «Sin cambios» al añadir una orden repetida no lo fijaba ningún test · Minor · Confirmado · Corregido

El docstring de `Job.add_work_order` promete que `DuplicateWorkOrderError` no cambia nada, y el código lo
cumple porque comprueba el duplicado antes de `_update_places`. Si se movía la comprobación detrás, la
suite seguía en verde: el test del duplicado repetía el mismo `WorkOrder`, con su misma posición, y que
`_update_places` corriera o no no se veía. Con un catálogo reordenado, la orden habría cambiado de lugar
en todos los entregables del encargo, y la interfaz, que ignora ese error y guarda igual (decisión 6 del
diseño), habría guardado ese cambio de orden.

**Decisión del usuario:** el arreglo propuesto por el revisor, ampliar el test.
**Corrección:** `test_a_work_order_the_deliverable_already_has_is_not_added_again` añade la orden con otra
posición (`replace(RENDERING, position=0)`) a un entregable que ya la tiene, y comprueba que no cambia ni
ese entregable ni otro que también la tiene. El mutante muere (`d3cc261`).

## Mutantes

| Mutante | Estado |
|---|---|
| Quitar `_update_places` en `add_work_order` | muerto |
| No usar la orden fijada del encargo (RF-39) | muerto |
| Comprobar el duplicado después de `_update_places` | superviviente; muerto tras AR-1 |
| Quitar `_check_has_work_order` en `remove_work_order` | muerto |
| `_add_line` sin ordenar | muerto |
| Quitar `_check_contains` en `add_work_order` | muerto |
| Quitar `_check_unlocked` en `remove_work_order` (RF-40) | muerto |
| `_remove_line` con `==` en vez de `!=` (razonado) | muerto |
| Conservar la posición fijada en vez de la del catálogo (razonado) | muerto |
| Quitar `_check_unlocked` en `add_work_order` (razonado) | muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de dominio de `estimates` que toca T1: CA-1 a CA-3, CA-6 a CA-9, los dos casos de CA-11 y el
  cambio de lugar al añadir esa orden a otro entregable.
- El dinero (RNF-3, ADR-0012): `job.py` no redondea ni usa `float`.
- El bloqueo con «PDF generado» (RF-40), en los dos métodos nuevos.
- La persistencia: un entregable sin líneas se guarda y se lee, y una orden quitada de todos los entregables
  se olvida también en la base de datos (RF-39).
- La coherencia del agregado: `_update_places` pone la misma `WorkOrder` en todos los entregables que tienen
  el código, así que `_pinned_work_orders` no ve dos versiones.
- Las capas (ADR-0003), las citas de RF en los tests, el inglés, los tipos y los términos del glosario.
- Que el diff no lleva emails, IBAN ni firmas.
