# Revisión adversarial de E4-H1.T1

- **Fecha:** 24/12/2026.
- **Veredicto:** PASS WITH GAPS. El único Major (AR-1) está corregido.
- **Rango revisado:** `a58b2fa..ca2fdf0`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `ca2fdf0` | En verde: 1168 tests, cobertura del 99 % (`job.py` y `calculation.py`, 100 %), Ruff y prueba de humo |
| `./tests.sh` con 5 mutantes | 1 muerto y 4 supervivientes |
| Sondas del dominio con importes extremos | AR-2 y los fallos que dejarían pasar los mutantes. Repetidas al filtrar, con el mismo resultado |

No se ejecutó `./tests-browser.sh`: el diff no toca código de interfaz.

## Hallazgos

### AR-1 (Major, confirmado): la comprobación «con urgencia y sin ella» no se probaba en un encargo urgente, ni hasta los pagos

El código era correcto, pero todos los rechazos de horas se probaban con encargos no urgentes, y
ninguno con un total que se puede calcular y unos pagos que no. Tres mutantes de
`Job._check_can_be_priced` sobrevivían. Solo afecta a horas del orden de 10^24.

**Corregido** (`c740ffd`): los dos tests de «solo caben si…» se repiten con el encargo ya urgente, y otro
prueba un subtotal de 12·10^24 + 0,40 €, cuyo total cabe y cuyos pagos, con el recargo, no. Los tres
mutantes mueren.

### AR-2 (Minor, confirmado): quitar un entregable o una orden puede dejar el encargo sin precio

Con 0,87 h en un entregable y 5·10^24 + 0,13 h en otro, a 1 €/h, al quitar el primero el total ya no se
puede calcular exacto; si el encargo es urgente, falla al desmarcarlo. Sin urgencia ya pasaba antes del
ticket, pero el docstring de `set_hours` prometía que no podía ocurrir.

**Aceptado** por el usuario (`59a5500`): `design.md` recoge el riesgo, y el docstring ya no lo promete.

### AR-3 (Minor, confirmado): el rechazo de un recargo que no se puede calcular no tenía test

**Corregido** (`53fcb5f`): los dos tests de los importes que no caben recorren también `rush_surcharge`. El
mutante que redondeaba el producto sin exigir que fuera exacto muere.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| `_check_can_be_priced` solo hasta el total, sin los pagos | sí | Superviviente; muerto tras AR-1 |
| `_check_can_be_priced` con `(self._is_rush, True)` | sí | Superviviente; muerto tras AR-1 |
| `_check_can_be_priced` con `(False, not self._is_rush)` | sí | Superviviente; muerto tras AR-1 |
| Recargo sin exigir que el producto sea exacto | sí | Superviviente; muerto tras AR-3 |
| IVA sin contar el recargo | sí | Muerto |
| Comprobar solo `(False,)` o solo `(True,)` | no, razonado | Muerto; el segundo se ejecutó al implementar la tarea 1.2 |
| `ROUND_HALF_EVEN` en el recargo | no, razonado | Muerto |
| `set_rush` sin comprobar el bloqueo | no, razonado | Muerto |
| `revision_days()` sin mirar la urgencia | no, razonado | Muerto |
| `rush_surcharge()` da 0,00 en vez de `None` | no, razonado | Muerto |
| Ignorar `is_rush` en el constructor | no, razonado | Muerto |
| `DEPOSIT_RATE` en vez de `RUSH_SURCHARGE_RATE` | no, razonado | Equivalente hoy: las dos valen 0,50 |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de `calculations` y los dos de `estimates` que cita la tarea 1.2 tienen un test que
  comprueba su `THEN`; las cifras de CA-1 a CA-6 cuadran en el dominio.
- No hay `float` ni redondeos fuera de `calculation.py`, y los dos pagos suman el total.
- `set_rush` comprueba el bloqueo, y la marca se conserva al generar el PDF y al reabrir.
- El dominio no importa la interfaz ni la persistencia, los nombres son los del glosario y cada test
  cita su RF.
- No hay firmas, IBAN ni emails reales en el diff.
