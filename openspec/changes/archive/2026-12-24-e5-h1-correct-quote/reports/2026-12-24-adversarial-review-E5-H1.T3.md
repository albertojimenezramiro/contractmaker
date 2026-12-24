# Revisión adversarial de E5-H1.T3

- **Fecha:** 24/12/2026.
- **Veredicto:** PASS. Ningún Blocker ni Major; el Minor está corregido.
- **Rango revisado:** `81bdc91..d7e6780`, sin lo que entra de `main` (`c79cf60`) con el merge `13fb61d`, salvo
  la resolución de sus conflictos y los arreglos de tests.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` (`d7e6780`) | En verde: 1321 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 25 tests |
| `git show --remerge-diff 13fb61d` | La resolución de los conflictos conserva los dos lados |
| Siete mutantes, contra los tests de corrección, del recorrido de E5 y de `OpenJobs` y, en cuatro, también `tests/domain` | Siete muertos |

## Hallazgos

### AR-1 (Minor, confirmado): el paso del recorrido que crea el encargo se llamaba como si creara una orden de trabajo

`_write_an_order`, en `tests/ui/test_e5_journey.py`, usaba «order» para el encargo, que en el glosario es `Job`
(«order» es la orden de trabajo), y su docstring prometía las horas y la documentación, que escribe
`_write_the_estimate`. No cambiaba el resultado del test.

**Corregido** en `a5c9650`: la función se llama `_create_job` y cada docstring cuenta lo que hace su función.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Componer el PDF con los datos del diseñador de ejemplo | sí | Muerto |
| Al reabrir, el encargo toma las tarifas actuales del catálogo | sí | Muerto |
| Al reabrir, se pierde la documentación que ya no está en el catálogo | sí | Muerto |
| Una orden de trabajo que vuelve a entrar toma la tarifa del catálogo y no la fijada | sí | Muerto |
| `reopen` no guarda el encargo | sí | Muerto |
| Quitar `not job.is_locked` de la comprobación de la firma | sí | Muerto |
| Invertir esa condición: genera sin una firma válida | sí | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- CA-11 comprueba la tarifa y el total antes y después de reabrir, y el total en el contrato nuevo (el PDF no
  muestra tarifas, RF-28); CA-12, tres descripciones, dos documentos y el total; CA-13, que el PDF nuevo lleva
  el IBAN nuevo y no el anterior, y que el anterior no cambia hasta generar.
- CA-11 y el recorrido comprueban que un encargo nuevo toma la tarifa nueva, y CA-12, que el tipo borrado ya no
  se ofrece.
- El recorrido cumple N-FUN-3.
- El merge conserva las comprobaciones, y el cambio en el recorrido de E3 es lo que piden las specs.
- Al pasar los pasos repetidos a ayudantes comunes no se ha perdido ninguna comprobación.
- El dinero sigue en `Decimal` y con texto en castellano, el reloj lleva zona horaria, y `reopen` y
  `generate_contract` deshacen el cambio si el guardado falla.
- Los deltas `MODIFIED` de las specs conservan todos sus scenarios.
- El *pre-mortem* no encontró un camino a un importe, una fecha o un cliente equivocados. Queda el riesgo de
  escribir el PDF nuevo y no guardar el encargo, aceptado en ADR-0023.
- El acceso local y la configuración no se tocan; en el diff solo hay emails e IBAN de ejemplo, y la firma de
  los tests se genera.
