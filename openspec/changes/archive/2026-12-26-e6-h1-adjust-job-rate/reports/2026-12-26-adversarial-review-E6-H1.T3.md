# Revisión adversarial de E6-H1.T3

- **Fecha:** 26/12/2026.
- **Veredicto:** PASS WITH GAPS (ningún Blocker, 1 Major y 1 Minor, los dos huecos de tests). Los dos hallazgos
  están corregidos en `23d4af4..ce70838`.
- **Rango revisado:** `3675cc1..65cc08c`.
- **Evidencia ejecutada:** `./tests.sh` sobre `65cc08c`, en verde (1520 tests, cobertura del 99 %); cuatro
  mutantes de uno en uno en un *worktree* temporal, y un sondeo propio del revisor con 14 casos en `tests/ui`. El
  revisor no ejecutó `./tests-browser.sh`.

## Hallazgos

### AR-1 · Major · confirmado · corregido

Ningún test juntaba una tarifa no válida con algo que faltara: si la corrección de la tarifa hubiera ocultado las
horas que faltan, los 1520 tests seguían en verde. El código era correcto. Ahora hay un test (`23d4af4`).

### AR-2 · Minor · confirmado · corregido

Ningún test comprobaba que el aviso nombra una tarifa que se lee pero con la que no se pueden calcular los totales:
el caso «rate too big» usa un valor que ya se rechaza al leerlo. El código era correcto. Ahora hay un caso con 26
nueves, y se ha quitado de `_rate_needs_correction` un cálculo que no podía fallar.

Queda sin cubrir, y se acepta: si tras un intento fallido se escribe otra tarifa de ese tamaño sin salir del campo
y se guarda otro dato, el aviso deja de nombrarla hasta que se vuelve a generar. El contrato no sale.

## Mutantes

En `ui/estimate.py`.

| Mutante | Ejecutado | En la revisión | Tras la corrección |
|---|---|---|---|
| La corrección de la tarifa sustituye a las horas que faltan | Sí | Superviviente (AR-1) | Muerto |
| Quitar la comprobación `has_error` de la tarifa | Sí | Superviviente (AR-2) | Muerto |
| Quitar `unless_locked()` en `_leave_rate` | Sí | Muerto. Era el pendiente del informe de E6-H1.T2 | |
| Quitar `work_order_amount` de `_rate_needs_correction` | Sí | Equivalente | Quitado |
| No apuntar la tarifa en `PageFields` | No, razonado | Muerto | |
| Intercambiar el orden de horas y tarifa en el aviso | No, razonado | Muerto | |
| Quitar la columna del lugar de la corrección | No, razonado | Equivalente | |
| Apuntar la tarifa también en solo lectura | No, razonado | Equivalente | |

## Descartados

Ninguno.

## Resistió

Los scenarios de `contracts` y los de «PDF generado» de `jobs`; generar sin salir del campo, con la tarifa nueva
en los tres entregables; que no salga el contrato con una tarifa no válida en pantalla; el dinero (sin `float` ni
redondeos nuevos); el bloqueo desde una ventana atrasada; los textos en castellano, las reglas del proyecto y la
privacidad del diff.
