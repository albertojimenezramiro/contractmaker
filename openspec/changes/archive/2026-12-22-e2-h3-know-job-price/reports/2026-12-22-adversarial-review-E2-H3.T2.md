# Revisión adversarial · E2-H3.T2

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS (dos Minor y una pregunta).
**Estado tras resolverlos:** AR-1 y AR-2 corregidos con la aprobación del usuario; AR-3 se deja como
está por decisión suya.
**Rango revisado:** `6df4c6e..4b43122`, los cinco commits con el ámbito `E2-H3.T2`. Las correcciones
de AR-1 y AR-2 no pasaron por otra revisión.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `4b43122` | verde: 814 tests, cobertura del 99 % (sin cubrir, líneas de `estimate.py` fuera del diff), Ruff limpio, prueba de humo bien |
| `./tests-browser.sh` en `4b43122` | verde: 15 tests |
| 5 mutantes en un worktree temporal, con los tests de dominio, integración e interfaz | 3 muertos, 2 supervivientes (AR-2) |
| Búsqueda de `@`, IBAN y base64 en el diff | no hay ninguno |
| Tras las correcciones: el test nuevo de `tests/browser` contra los dos mutantes de AR-2 | muerto en los dos |
| Tras las correcciones: `./tests.sh` y `./tests-browser.sh` | verdes: 814 y 16 tests |

## Hallazgos

### AR-1 · `JobAmounts` no estaba en la guía de interfaz · Minor · Confirmado · Corregido

La tabla de componentes del dominio de `docs/interfaz.md` (§4) no lo tenía y la tarea 2.2 seguía
abierta: esperaba la aprobación del usuario (C-UI-5). **Corrección:** fila añadida con su aprobación.

### AR-2 · Ningún test fijaba el sitio del bloque ni que cada importe esté junto a su etiqueta · Minor · Confirmado · Corregido

Con `JobAmounts` antes de la documentación requerida, o con la rejilla sin sus dos columnas, todos los
tests seguían en verde. **Corrección:** test en `tests/browser` que comprueba que el total está en la
línea de su etiqueta y a su derecha, y que el bloque queda debajo de la documentación.

### AR-3 · «IVA (21 %)» y «Anticipo (50 %)» son texto fijo, aparte de `VAT_RATE` y `DEPOSIT_RATE` · Pregunta · Dudoso · Sin cambios

Si cambiara un tipo, la etiqueta se quedaría antigua sin que fallara ningún test. El código cumple la
tabla de la decisión 2 del diseño, que pide esos textos literales. **Decisión del usuario:** dejarlo así.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Intercambiar `deposit()` y `final_payment()` | `job_amounts.py` | sí | muerto, solo por el caso del medio céntimo |
| Quitar `JobAmounts(job)` de la página | `job_page.py` | sí | muerto |
| No pasar `bold` a `Amount` | `job_amounts.py` | sí | muerto |
| `JobAmounts` antes de la documentación | `job_page.py` | sí | superviviente; muerto tras AR-2 |
| Rejilla sin sus dos columnas | `job_amounts.py` | sí | superviviente; muerto tras AR-2 |
| Intercambiar `vat()` y `total()`, o quitar una fila | `job_amounts.py` | no | muerto (razonado) |
| Cambiar solo el texto «IVA (21 %)» | `job_amounts.py` | no | muerto (razonado) |

## Lo que resistió

- CA-1, CA-2, CA-3, CA-6, CA-7 y CA-8 tienen test con los importes exactos de sus scenarios.
- La interfaz no calcula ni redondea: pide los cinco importes al encargo. No hay ningún `float`.
- El bloque solo lee y no tiene campos (RF-35); se puede pintar siempre, porque `Job.set_hours`
  rechaza las horas con las que no se podrían calcular.
- Los selectores cambiados en `tests/browser` siguen apuntando a las órdenes, sin relajar nada.
- Hasta E2-H3.T3, el precio solo se pone al día al volver a cargar la página: la rama no se fusiona
  sin T3.
