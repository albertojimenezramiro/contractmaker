# Revisión adversarial de E4-H3.T1

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS WITH GAPS. El único Major (AR-1) está corregido.
- **Rango revisado:** `4075cf6..52dbe80`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `52dbe80` | En verde: 1405 tests, cobertura del 99 % (`job.py`, 100 %), prueba de humo y comprobaciones de la imagen |
| `./tests.sh` con 4 mutantes | 2 muertos y 2 supervivientes |

No se ejecutó `./tests-browser.sh`: el diff no toca código de interfaz.

## Hallazgos

### AR-1 (Major, confirmado): ningún test fijaba que el bloqueo se comprueba antes que la urgencia

El código seguía el orden de `design.md` (bloqueo, urgencia y rango), pero el test del bloqueo solo usaba
un encargo urgente. Con el orden invertido, un encargo con «PDF generado» que no es urgente habría dado
`JobNotRushError` en vez de `JobLockedError`, y una ventana atrasada no avisaría de que ya hay un PDF. El
dato no cambiaba en ningún caso.

**Corregido** (`5fa19aa`): el test del bloqueo se repite con un encargo que no es urgente, y el del encargo
no urgente prueba también un valor fuera de rango, que fija el orden entre urgencia y rango. Los dos
mutantes mueren.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Comprobar la urgencia antes que el bloqueo | sí | Superviviente; muerto tras AR-1 |
| Validar los días antes que la urgencia | al corregir | Muerto tras AR-1 |
| El resumen del presupuesto con el plazo de las horas y no el acordado | sí | Superviviente; lo cubre la tarea 3.4 (E4-H3.T3), y se repite al revisar ese ticket |
| `turnaround_days()` sin mirar la urgencia | sí | Muerto |
| `set_rush(False)` borra el plazo acordado | sí | Muerto |
| Cambiar los límites 1 y 9999, o quitar la validación del rango | no, razonado | Muerto |
| Quitar la comprobación del bloqueo o la de la urgencia | no, razonado | Muerto |
| `is not None` por el valor como booleano | no, razonado | Equivalente: el método no admite 0 |

## Descartados

Ninguno.

## Lo que resistió

- Los 8 scenarios de «Plazo de realización acordado» tienen un test que comprueba su `THEN`, incluidos los
  5 y 10 días al desmarcar y los 3 y 0 al volver a marcar.
- No hay `float` ni redondeos nuevos, y el total de 672,28 € se mantiene con el plazo acordado puesto.
- Con «PDF generado» no se puede poner ni quitar el plazo, y `set_rush` no lo toca.
- El dominio no importa otras capas, `agreed_turnaround_days` está en el glosario y cada test cita su RF.
- No hay firmas, IBAN ni emails en el diff.
