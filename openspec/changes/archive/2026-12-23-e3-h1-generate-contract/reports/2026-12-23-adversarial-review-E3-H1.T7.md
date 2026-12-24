# Revisión adversarial de E3-H1.T7

- **Fecha:** 23/12/2026.
- **Veredicto:** PASS WITH GAPS, en una pasada. El Major y los dos Minor están decididos por el
  usuario: los tres arreglados.
- **Rango revisado:** `7dbe21a..c141261`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 1090 tests, cobertura del 99 % |
| `./tests-browser.sh` | En verde: 23 tests |
| 10 mutantes en copias montadas en contenedores, con `tests/ui` y uno también con `tests/browser` | 4 muertos (uno solo en `tests/browser`) y 6 supervivientes |
| Sonda en `tests/ui` con un dato no válido en la segunda ventana | Confirma AR-2 |

Con los hallazgos resueltos, `./tests.sh` pasa con 1095 tests. No ha habido segunda pasada del
revisor. Los tests de AR-1 a AR-3 se han visto fallar sin su arreglo o con su mutante.

## Hallazgos

### AR-1 (Major, confirmado): ningún test comprobaba qué muestra un encargo bloqueado

El código era correcto. Con todas las horas a «1», sin el código ni la descripción de las órdenes,
sin la tarifa o sin los plazos, los tests seguían en verde.

**Corregido** en `8ea81cd`: CA-17 compara con valores escritos a mano y CA-18, las horas con las que
salió el contrato.

### AR-2 (Minor, confirmado): un dato no válido en otra ventana no avisaba del bloqueo

Unas horas o una fecha no válidas no llegaban al encargo, así que la ventana atrasada pedía
corregirlas y seguía pareciendo editable.

**Corregido** en `a232f40`: `unless_locked` mira también si el encargo ha quedado bloqueado.

### AR-3 (Minor, confirmado): dos ramas de la gestión del bloqueo sin test

No reintentar el guardado de un encargo bloqueado, y no tragarse el rechazo en un `JobSaver` sin
`on_locked`.

**Corregido** en `836bfa1`, con un test para cada una.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado en la revisión |
|---|---|---|---|
| Horas en solo lectura siempre «1» | `estimate.py`, `EstimateLineRow` | sí | Superviviente (AR-1); hoy lo mata un test |
| Código y descripción de la orden vacíos | `estimate.py`, `EstimateLineRow` | sí | Superviviente (AR-1); hoy lo mata un test |
| Tarifa vacía | `estimate.py`, `EstimateLineRow` | sí | Superviviente (AR-1); hoy lo mata un test |
| No pintar los plazos si está bloqueado | `job_page.py`, `_draw` | sí | Superviviente (AR-1); hoy lo mata un test |
| Reintentar el guardado aunque esté bloqueado | `job_page.py`, `_draw` | sí | Superviviente (AR-3); hoy lo mata un test |
| `return` en lugar de `raise` sin `on_locked` | `job_saver.py`, `unless_locked` | sí | Superviviente (AR-3); hoy lo mata un test |
| No pintar los totales si está bloqueado | `job_page.py`, `_draw` | sí | Muerto |
| El aviso con la fecha de comienzo | `job_page.py`, `_draw` | sí | Muerto |
| Quitar una orden sin `unless_locked` | `estimate.py`, `DeliverableEstimate` | sí | Muerto |
| Casillas sin `pointer-events: none` | `theme.py` | sí | Muerto en `tests/browser` |

## Descartados

Ninguno.

## Lo que resistió

- El bloqueo (RF-40) en cada tipo de cambio, también con la confirmación ya abierta.
- «Generar contrato» desde otra ventana no genera: el PDF queda igual byte a byte.
- En el navegador real, ni el ratón ni el teclado cambian campos o casillas, y no hay
  desplazamiento horizontal.
- El estado, la fecha y el nombre del PDF sobreviven a un cierre forzado.
- El diff no toca cálculos ni el filtro de `Host`, y no añade emails, IBAN ni firmas.
- Del README de E3 salen las cinco notas pedidas.
