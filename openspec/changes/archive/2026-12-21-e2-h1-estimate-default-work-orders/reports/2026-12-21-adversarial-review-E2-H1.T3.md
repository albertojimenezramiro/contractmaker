# Revisión adversarial · E2-H1.T3

**Fecha:** 21/12/2026
**Veredicto del revisor:** FAIL (un Blocker, un Major y un Minor).
**Estado tras resolverlos:** AR-1, AR-2 y AR-3 corregidos con la aprobación del usuario; los tres
cerrados. Las correcciones pasaron por una segunda revisión, al final de este informe, con
veredicto PASS y un hallazgo más (AR-4), también corregido.
**Rango revisado:** `5094a6f..421d2ea`, los tres commits con el ámbito `E2-H1.T3` hasta la
tarea 3.3.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `421d2ea` | verde: 653 tests, cobertura del 100 %, Ruff limpio, prueba de humo bien |
| Test de sondeo (un encargo con una «Perspectiva peatonal interior» con 8 h en la 140-110, un catálogo propio con la 140-102 antes de la 140-101, y otra «Perspectiva peatonal interior» añadida) | falla: el primer entregable sigue con el orden antiguo y el nuevo sale con el actual |
| 4 mutantes ejecutados | 1 muerto y 3 supervivientes (AR-2 y AR-3) |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verdes: 656 y 6 tests |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Al añadir un entregable, el primero no se reordena en pantalla · Blocker · Confirmado · Corregido

El scenario «Un cambio de lugar en el catálogo se aplica al añadir otro entregable» dice que el
primero «se muestra igual», con sus horas. `Job.add_deliverable` ya reordenaba sus líneas, pero
`DeliverableList` solo dibujaba las filas de los entregables nuevos: los dos desgloses de la misma
página salían en órdenes distintos hasta recargar. No cambiaba ningún importe ni ninguna hora.

**Decisión del usuario:** repintar lo que cambia. **Corrección:** `DeliverableEstimate.refresh()`
se repinta solo si sus órdenes, o su orden, ya no son los dibujados, y `DeliverableList` lo llama
al actualizar sus filas; un cambio de horas no repinta. Un test de interfaz con un catálogo propio
reordenado, otro del componente y una línea en la decisión 8 del `design.md`. No toca las specs:
el código solo cumple lo que ya decían (`e2631d8`).

### AR-2 · El orden del catálogo, cuando no es el de los códigos, no se probaba en la interfaz · Major · Confirmado · Corregido

Ordenar las líneas por código en `estimate.py` dejaba los 653 tests en verde: el scenario «aunque no
sea el de los códigos» solo tenía test en el dominio, y el único de interfaz cambiaba el orden de
`ordenes_habituales` sin que el del catálogo difiriera del de los códigos.

**Decisión del usuario:** un test de interfaz con un catálogo propio. **Corrección:** el test pone la
140-102 antes de la 140-101 en el fichero del catálogo y comprueba el orden en pantalla; el mismo
fichero de tests cubre AR-1 (`e2631d8`).

### AR-3 · Ningún test comprobaba la disposición de la rejilla · Minor · Confirmado · Corregido

Cambiar `col-span-4` por `col-span-3`, o quitar una columna de `grid-cols-[…]`, dejaba los tests en
verde: el importe del entregable podía caer bajo «Tarifa».

**Decisión del usuario:** anotarlo en la 3.4 y añadir un test de `tests/browser`. **Corrección:** el
test compara el borde derecho del importe del entregable con el de los 12 importes de sus órdenes, a
1366 × 768. Los dos mutantes del revisor lo hacen fallar. La comprobación a mano está anotada en la
3.4.

## Mutantes

| Mutante | Estado |
|---|---|
| Las horas se escriben siempre, aunque no haya | muerto |
| Ordenar las líneas por código en la interfaz | superviviente; muerto tras AR-2 |
| `col-span-4` → `col-span-3` en el importe del entregable | superviviente; muerto tras AR-3 |
| La rejilla con 4 columnas en lugar de 5 | superviviente; muerto tras AR-3 |
| Importe del entregable sin negrita o a cero; `format_rate` sin «/h»; quitar `DeliverableEstimate` de `_draw`; `if lines` invertido | muertos (razonados) |

## Descartados

Ninguno.

## Lo que resistió

- `format_rate` no redondea y delega en `format_amount`, que rechaza lo no redondeado; no hay
  ningún `float` ni `quantize` en el diff.
- CA-1, CA-2, CA-7 y CA-10 tienen test de interfaz que lee la base de datos, con la fila exacta
  («8 h», «7,00 €/h», «56,00 €», «117,60 €») y con «Nota» como único campo.
- El fixture del catálogo propio se aplica de verdad, no se ignora.
- El diff solo lee: no añade caminos de escritura ni rutas, y la prueba de humo pasa el filtro de
  `Host`.
- Los textos y formatos son los de la guía: importes y tarifas en formato español, horas con coma.
- Ni emails, ni IBAN, ni firmas en el diff.

## Segunda revisión

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS (un Minor).
**Rango revisado:** `5094a6f..02fa324`, los seis commits del ticket, con las correcciones de AR-1
a AR-3 y el informe anterior.

| Comando | Resultado |
|---|---|
| `./tests.sh` y `./tests-browser.sh` en `02fa324` | verdes: 656 y 6 tests |
| 5 mutantes ejecutados | 4 muertos y 1 equivalente (quitar `del self._estimate_of[gone]`: solo retiene memoria hasta cerrar la página) |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

### AR-4 · Las cabeceras de las columnas numéricas no estaban alineadas a la derecha · Minor · Confirmado · Corregido

«Horas», «Tarifa» e «Importe» llevaban solo `text-muted`, y sus valores, `text-right`. La guía
(`docs/interfaz.md`, §5) dice «los números y los importes, a la derecha», y la lista de encargos
ya alinea así su cabecera «Importe total». No se veía con columnas tan estrechas como su cabecera,
pero con 1234,5 h en una orden la cabecera quedaba en el borde izquierdo y su valor, en el derecho.

**Decisión del usuario:** alinearlas a la derecha. **Corrección:** `text-right` en las tres
cabeceras numéricas y un test de interfaz que falla sin ella. No toca ningún artefacto: el código
solo cumple la guía.

### Lo que resistió

- Los scenarios de AR-1 y AR-2 tienen test de interfaz con un catálogo propio reordenado, que de
  verdad se carga; los mutantes del repintado mueren.
- CA-1, CA-2, CA-7 y CA-10 tienen test de página que lee la base de datos.
- Ni `float` ni `quantize` en el diff, ni caminos de escritura nuevos, ni rutas nuevas.
- `ui.element` no tiene un método `refresh`: el nuevo no pisa nada de NiceGUI.
- Ni emails, ni IBAN, ni firmas en el diff.
