# Revisión adversarial de E3-H1.T5

- **Fecha:** 23/12/2026.
- **Veredicto:** PASS WITH GAPS, en dos pasadas. Los tres Major y los cinco Minor y preguntas están
  resueltos.
- **Rango revisado:** `9b51f05..29c5b02` la primera pasada y `9b51f05..c70e948` la segunda.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| Primera pasada: `./tests.sh` y `tests/browser` | En verde: 1025 tests, cobertura del 99 % |
| Primera pasada: sondas en Chromium (dos ventanas, clic mantenido, dos fallos seguidos) | Confirman AR-1 |
| Segunda pasada: `./tests.sh` y `./tests-browser.sh` | En verde: 1031 y 19 tests |
| Segunda pasada: sondas en `tests/ui` y en Chromium | Confirman AR-5, AR-7 y AR-8 |

Con los hallazgos resueltos, `./tests.sh` pasa con 1036 tests y `./tests-browser.sh`, con 20.

## Hallazgos

### AR-1 (Major, confirmado): una ventana atrasada generaba un contrato distinto del que mostraba

Con el encargo cambiado en otra ventana, se generaba y se bloqueaba con los datos nuevos.

**Corregido** en `1043d05`, con su requisito en la spec (`119f4f8`) y un test más (`a3fb536`).

### AR-2 (Minor, confirmado): ningún test notaba que se acumularan los avisos

**Corregido** en `32814d3`.

### AR-3 (Minor, confirmado): el test del encargo que no se guarda no probaba que siga editable

**Corregido** en `32814d3`.

### AR-4 (Question, dudoso): la nota de I0 se quitó sin constancia en las tareas

**Resuelto** con las notas de la verificación del ticket.

### AR-5 (Major, confirmado): al repintar se perdía el aviso de que un cambio no se había guardado

La página atrasada se volvía a pintar sin el aviso, con el cambio solo en memoria (RNF-7).

**Corregido** en `fa926a4`: la página repintada vuelve a intentar guardarlo.

### AR-6 (Major, confirmado): ningún test notaba que un fallo propio dejara la página atrasada

**Corregido** en `fa926a4`, con un test de una sola ventana.

### AR-7 (Minor, confirmado): el repintado borraba un dato no válido sin decirlo

La segunda pulsación generaba con el dato anterior.

**Corregido** en `16d2c25`, con su scenario en la spec (`bae8bc9`): con un dato no válido no se
repinta.

### AR-8 (Minor, confirmado): un doble clic podía generar el contrato de la página recién repintada

**Corregido** en `a2a88dd`: el botón solo responde al primer clic.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Quitar el borrado del aviso anterior | sí | Superviviente (AR-2); muerto tras `32814d3` |
| Quitar `undo_pdf_generated` | sí | Superviviente en la interfaz (AR-3); muerto tras `32814d3` |
| No tomar lo pendiente, tomarlo siempre o no registrar la fecha | sí | Muertos |
| Recordar los cambios propios solo si el guardado va bien | sí | Superviviente (AR-6); muerto tras `fa926a4` |
| Mirar si la página está atrasada antes que los datos no válidos | sí | Superviviente (AR-7); muerto tras `16d2c25` |
| No contar el cambio al generar; un cambio propio pone al día la página | sí | Muertos |
| Un encargo bloqueado todavía toma lo pendiente | sí | Muerto |
| Dar siempre por hecho que hay un cambio sin guardar | sí | Muerto |
| Guardar siempre al repintar una página atrasada | sí | Superviviente; muerto tras `1c9f4eb` |

## Descartados

Ninguno.

## Lo que resistió

CA-1 a CA-12 y CA-19 desde la página, importes, fechas con la hora de España, el clic antes de salir
del campo, los datos no válidos, el bloqueo, las capas, el idioma, los tipos, la privacidad y el
filtro de `Host`.
