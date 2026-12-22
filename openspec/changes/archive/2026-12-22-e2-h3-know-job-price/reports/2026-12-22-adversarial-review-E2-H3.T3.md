# Revisión adversarial · E2-H3.T3

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS (tres Minor).
**Estado tras resolverlos:** AR-2 y AR-3 corregidos y AR-1 aceptado, con la aprobación del usuario.
**Rango revisado:** `0cec025..32f990a`, los commits con el ámbito `E2-H3.T3`. Las correcciones de AR-2
y AR-3 son solo de tests y no pasaron por otra revisión.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `32f990a` | verde: 826 tests, cobertura del 99 %, prueba de humo bien |
| `./tests-browser.sh` en `32f990a` | verde: 16 tests |
| 5 mutantes en un worktree temporal, con la suite de pytest | 3 muertos, 2 supervivientes (AR-2 y AR-3) |
| Sonda con dos pestañas (test temporal) | confirma AR-1 |
| Búsqueda de emails, IBAN y firmas en el diff | no hay ninguno |
| Tras las correcciones: los dos mutantes contra los tests nuevos | muertos |

## Hallazgos

### AR-1 · Con dos pestañas, el precio se pone al día y los entregables que se ven no · Minor · Confirmado · Aceptado

Al salir sin cambios de «Cliente», la fecha o una nota, la segunda pestaña muestra los cinco importes
de ahora sobre los entregables de antes, hasta que se recarga o se toca el entregable. **Decisión del
usuario:** aceptarlo; queda en los riesgos del diseño.

### AR-2 · El requisito habla de «un campo» y solo se probaba con el de horas · Minor · Confirmado · Corregido

Si `saved_field` dejaba de llamar a `retry()` sin nada pendiente, ningún test fallaba. **Corrección:**
test de dos pestañas que sale de «Cliente» y de la fecha sin tocarlos.

### AR-3 · Ningún test comprobaba que se avisa después de guardar · Minor · Confirmado · Corregido

Con el aviso delante del guardado, todos los tests seguían en verde, y un fallo al pintar dejaría el
cambio sin guardar. **Corrección:** el test de `JobSaver` comprueba que al avisar ya se ha guardado.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Avisar antes de guardar | `job_saver.py`, `save` | sí | superviviente; muerto tras AR-3 |
| `retry()` no avisa si no guarda | `job_saver.py`, `retry` | sí | muerto |
| No avisar si el guardado falla | `job_saver.py`, `save` | sí | muerto |
| No poner al día el último pago | `job_amounts.py`, `refresh` | sí | muerto |
| Salir de un dato del encargo sin cambios no avisa | `job_saver.py`, `saved_field` | sí | superviviente; muerto tras AR-2 |
| No apuntar `refresh` en `on_save` | `job_page.py` | no | muerto (razonado) |
| Intercambiar anticipo y último pago | `job_amounts.py` | no | muerto (razonado) |

## Lo que resistió

- Los scenarios del ticket tienen su test, con las cifras exactas y sin recargar la página.
- Todos los cambios de la página acaban en `JobSaver.save()`, también cuando otra pestaña ya había
  quitado la orden o el entregable.
- No entra ningún redondeo ni `float`; `refresh()` solo cambia el texto de las etiquetas y conserva lo
  que se está escribiendo.

## Fuera del rango

Salir de un campo de horas con un valor no válido no reintentaba un guardado fallido, contra la guía
(§5). Es anterior a esta historia; se corrige en una rama `fix/` aparte.
