# Revisión adversarial de E6-H1.T1

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS WITH GAPS. Los dos hallazgos están corregidos en `ab9401c`.
- **Rango revisado:** `2cae7cc..4859483`.
- **Evidencia ejecutada:** `./tests.sh` sobre `4859483`, en verde (1471 tests, cobertura del 99 %), y
  `tests/domain` con seis mutantes de uno en uno en un *worktree* temporal.

## Hallazgos

### AR-1 · Major · confirmado · corregido

El test de `set_rate` no detectaba que la orden perdiera su lugar ni su descripción: solo cambiaba la 140-100,
que es la primera, y comparaba códigos y horas. El código era correcto. Ahora cambia la 140-110 y compara las
líneas enteras.

### AR-2 · Minor · confirmado · corregido

Ningún test comprobaba que `set_rate` acepta 0 €/h, que RF-16 admite. Ahora hay uno.

## Mutantes

| Mutante (en `Job.set_rate` salvo que se diga otra cosa) | Ejecutado | En la revisión | Tras la corrección |
|---|---|---|---|
| Perder la posición (`position=0`) | Sí | Superviviente (AR-1) | Muerto |
| Perder la descripción (`description=code`) | Sí | Superviviente (AR-1) | Muerto |
| Rechazar la tarifa 0 | Sí | Superviviente (AR-2) | Muerto |
| Restaurar solo el primer entregable tras un rechazo | Sí | Muerto | |
| Quitar `_check_unlocked()` | Sí | Muerto | |
| Comprobar el precio solo con la marca de urgencia actual | Sí | Muerto | |
| Quitar `validate_quantity(rate)` | No, razonado | Muerto | |
| Quitar la comprobación de `code not in pinned` | No, razonado | Muerto | |
| Quitar `validate_quantity(rate)` en `parse_rate` | No, razonado | Muerto | |
| Admitir el campo vacío como 0 en `parse_rate` | No, razonado | Muerto | |
| Quitar `.replace(".", "")` en `format_rate_field` | No, razonado | Muerto | |

## Descartados

Ninguno.

## Resistió

La correspondencia con las decisiones 1 y 3 del diseño; el dinero (sin `float` ni redondeos nuevos); la vuelta
atrás al rechazar una tarifa; el guardado de la tarifa (solo leído en el código: el test es de la tarea 2.4); el
bloqueo; los formatos; las reglas del proyecto y la privacidad del diff.
