# Revisión adversarial de E4-H1.T4

**Veredicto: PASS** · 25/12/2026

## Alcance y evidencia

Rango `0b9a141..3b2244b`, revisado por el subagente `code-reviewer` sin el contexto de la implementación.

| Comando | Resultado |
|---|---|
| `./tests.sh` | Verde: 1390 tests, lint, formato y prueba de humo |
| `./tests-browser.sh` | Verde: 28 tests |
| Búsqueda de emails e IBAN en el diff | Nada |

El revisor no repitió el recorrido a mano de CA-13 a CA-16 ni el catálogo de estados.

## Hallazgos

### AR-1 (Minor, confirmado): ningún test comprobaba que una ventana atrasada se ponga al día al desmarcar

Los tests de dos ventanas partían de un encargo sin marcar que la otra marcaba. Con
`self._box.value = self._box.value or self._job.is_rush` en `RushMark.refresh()`, `./tests.sh` seguía en verde.

**Corregido** con `test_leaving_a_field_unchanged_shows_that_another_tab_unmarked_the_job`, que falla con ese cambio.

### AR-2 (Minor, confirmado): un docstring tocado pasaba de 120 caracteres

`tests/browser/test_browser.py`, en el test del encargo con PDF. **Corregido** partiendo la línea.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| `refresh()` marca, pero nunca desmarca | sí | Superviviente (AR-1); muerto tras el arreglo |
| Quitar el `if self._updating: return` | sí | Muerto |
| No apuntar `refresh` en `saver.on_save` | sí | Muerto |
| Quitar `unless_locked()` de la casilla | sí | Muerto |
| No devolver `_updating` a `False` | sí | Muerto |
| Casilla sin solo lectura con PDF | sí | Muerto |
| Quitar solo `tabindex` o solo `READ_ONLY_CLASS` | no, razonado | Muerto |
| `refresh()` sin `try/finally` | no, razonado | Equivalente |

Quitar `unless_locked()` es el AR-2 de la revisión de E4-H1.T3, aplazado a la tarea 4.3: queda cerrado.

## Lo que resistió

- Los scenarios del ticket tienen test con las cifras de CA-13 a CA-16.
- El diff no calcula ni redondea, y no toca migraciones, ficheros, configuración ni el acceso local.
- Ponerse al día no guarda otra vez ni pisa la marca, y `Job.set_rush` comprueba el bloqueo.
- Una ventana atrasada que pulsa «Generar contrato» se vuelve a pintar antes de generar.
