# Revisión adversarial de E6-H1.T2

- **Fecha:** 26/12/2026.
- **Veredicto:** PASS WITH GAPS (ningún Blocker, 4 Major y 1 Minor). Los cinco hallazgos están corregidos en
  `24ad193..d7ed235`.
- **Rango revisado:** `252b6ff..dcfc903`.
- **Evidencia ejecutada:** `./tests.sh` sobre `dcfc903`, en verde (1496 tests, cobertura del 99 %);
  `./tests-browser.sh`, en verde (29 tests); `tests/ui` con cinco mutantes de uno en uno en un *worktree*
  temporal, y sondeos propios del revisor. Los mutantes no se pasaron por `tests/integration` ni por
  `tests/browser`.

## Hallazgos

### AR-1 · Major · confirmado · corregido

Una tarifa válida se descartaba sin aviso, con una sola ventana: con `-1` sin tomar en un entregable y 30
pactado en otro, escribir en el primero 22, la tarifa anterior, se tomaba por «sin cambios» y el campo volvía
a 30,00. La fila solo actualizaba la tarifa conocida si el campo no tenía nada escrito. Ahora la conocida es
siempre la del encargo (`24ad193`).

### AR-2 · Major · confirmado · corregido

Ningún test detectaba que cambiar una tarifa borrara la escrita a medias en otra fila. El código era correcto.
El test de AR-1 lo comprueba (`24ad193`).

### AR-3 · Major · confirmado · corregido

Ningún test comprobaba que salir de un campo de tarifa reintenta un guardado que falló (RNF-7). El código era
correcto. Ahora hay uno para el campo sin cambios, no válido y con una tarifa demasiado alta (`63f187b`).

### AR-4 · Major · confirmado · corregido

Ningún test cambiaba la tarifa de una orden que otra ventana había quitado. El código era correcto. Ahora hay
tres: quitada de todos los entregables, quitada sin poder guardarlo y quitada de uno solo (`748cdfa`).

### AR-5 · Minor · confirmado · corregido

Una ventana atrasada que cambiaba unas horas mostraba dos tarifas de la misma orden, con el total y lo guardado
correctos. Al cambiar o repasar horas y al quitar una orden se ponen ahora al día todos los entregables
(`d7ed235`).

## Mutantes

En `ui/estimate.py`.

| Mutante | Ejecutado | En la revisión | Tras la corrección |
|---|---|---|---|
| Poner la tarifa del encargo aunque haya algo escrito | Sí | Superviviente (AR-2) | Muerto |
| Quitar los `retry()` de la tarifa | Sí | Superviviente (AR-3) | Muerto |
| No capturar `UnknownWorkOrderError` en `_change_rate` | Sí | Superviviente (AR-4) | Muerto |
| Quitar `unless_locked()` en `_leave_rate` | Sí | Superviviente. Lo cubre la tarea 3.2: comprobar allí que lo mata | |
| Quitar `self.refresh()` tras `set_rate` | Sí | Equivalente: `on_job_changed` ya refresca todos los entregables | |
| Quitar `_on_rate_left()` al salir sin cambios | No, razonado | Muerto | |
| Quitar `_saver.save()` tras cambiar la tarifa | No, razonado | Muerto | |

## Descartados

Ninguno.

## Resistió

Los scenarios de `CA-1` a `CA-8` y `CA-13` y sus importes; el dinero (sin `float` ni redondeos nuevos); la
tarifa tras un `SIGKILL`; el bloqueo con el PDF generado desde otra ventana (sondeo, sin test hasta E6-H1.T3);
el filtro de `Host`; los formatos y los textos en castellano; el rendimiento (unos 0,02 s con 10 entregables de
12 órdenes, sin navegador); las reglas del proyecto y la privacidad del diff.
