# Revisión adversarial · E2-H1.T5

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major y dos Minor, sin Blocker).
**Estado tras resolverlos:** los tres hallazgos están cerrados con la aprobación del usuario, con
tests. Los tests nuevos no pasaron por otra revisión.
**Rango revisado:** `166dfd3..71021ae`, los cuatro commits del ticket con el ámbito `E2-H1.T5`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `71021ae` | verde: 699 tests, cobertura del 100 %, prueba de humo y comprobaciones de la imagen bien |
| 5 mutantes ejecutados en un worktree temporal | 3 muertos y 2 supervivientes (AR-2 y AR-3) |
| Sondas con Playwright en el worktree | AR-1: escribir `8` en la 140-110 y pulsar «Quitar» sin salir del campo quita el entregable sin preguntar; con Tab antes, sale el diálogo. Escape cancela y Enter no confirma. El doble clic no quita nada sin confirmar |
| Reproducción de AR-1 con `./start.sh` y Chrome a 1366 × 768 | `dialog shown: False | deliverables left: 0` |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verdes: 709 tests y 10 |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Se quitaba sin preguntar un entregable cuyas horas aún estaban en el campo · Major · Confirmado · Corregido

`_ask_to_remove` decidía con `deliverable.has_hours` al llegar el clic, pero las horas solo entran en
el encargo al salir del campo, y el navegador envía esa salida después del clic. Con un entregable
sin horas, escribir 8 y pulsar «Quitar» sin salir del campo lo quitaba sin confirmación y se
perdían las horas que se veían en pantalla. Los scenarios de CA-14 partían de horas ya guardadas y
ningún test cubría este orden.

**Decisión del usuario:** el arreglo propuesto por el revisor, `blur()` antes de emitir el clic.
**Corrección:** esa propuesta no funcionaba. Los mensajes que salen del navegador van en este orden:
el valor del campo, el clic y, al final, la salida del campo, porque Quasar retrasa su `blur`; y
cuando llega el clic, el foco ya está en el botón, así que `activeElement.blur()` no hace nada. El
valor sí llega antes que el clic, así que `DeliverableList` cuenta también las horas escritas en los
campos del entregable (`has_written_hours` en `EstimateLineRow` y en `DeliverableEstimate`): las que
no son cero, y también las que no caben en un `Decimal`; vacío, cero o texto que no son horas no
preguntan. Tests: tres de interfaz y uno de navegador, que falla sin la corrección (`a72026b`).

### AR-2 · El test de dos pestañas no probaba lo que el código dice proteger · Minor · Confirmado · Corregido

Colgar el diálogo de la fila (`with self._row_of[deliverable]:`) dejaba los 699 tests en verde: en el
test la fila de esta pestaña nunca se borraba con el diálogo abierto. **Decisión del usuario:** ampliar
el test. **Corrección:** esta pestaña escribe unas horas en el entregable que la otra ha quitado, con
el diálogo abierto; su fila se va y el diálogo sigue esperando la respuesta. El mutante muere
(`564113b`).

### AR-3 · El estado «abierto» del catálogo no comprobaba que el diálogo se abriera · Minor · Confirmado · Corregido

Crear el diálogo sin llamar a `ask()` dejaba los tests en verde. **Decisión del usuario:** un test del
estado. **Corrección:** abre `/confirmdialog/abierto`, comprueba la pregunta y los dos botones y que el
diálogo está abierto, porque el usuario simulado también ve el texto de uno cerrado. El mutante muere
(`514baff`).

## Mutantes

| Mutante | Estado |
|---|---|
| `is True` cambiado por `is not False` (cerrar sin contestar confirmaría) | muerto |
| Quitar `self.delete()` tras la respuesta | muerto |
| Colgar el diálogo de la fila | superviviente; muerto tras AR-2 |
| El catálogo crea el diálogo sin `ask()` | superviviente; muerto tras AR-3 |
| Quitar el camino «sin horas, sin preguntar» | muerto (12 tests) |
| Ignorar las horas escritas (`has_hours` solo) | muerto tras AR-1 |
| Invertir o quitar el `if await dialog.ask()`; `flat` en el botón de la acción | muertos (razonados) |
| `submit(None)` en «Cancelar» | equivalente: `is True` da False en los dos casos |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de CA-14 (cancelar, confirmar, sin horas) tiene su test, que lee la base de datos y
  vuelve a abrir el encargo; cerrar sin contestar también.
- Con dos pestañas, si la otra quita el entregable con el diálogo abierto, confirmar no falla ni quita
  el segundo del mismo tipo.
- El doble clic en un navegador real no quita nada sin confirmar; Escape cancela y Enter no confirma
  por accidente.
- Confirmar pasa por el mismo `_remove` y `JobSaver.save()` que antes; cancelar no escribe nada.
- Ni dinero, ni fechas, ni configuración, ni el filtro de `Host`, tocados.
- Cada test nuevo cita RF-11 y RNF-7, ADR-0016 o ADR-0017; las funciones llevan anotaciones de tipo.
- El cambio de `docs/interfaz.md` es el que aprobó el usuario.
- Ni emails, ni IBAN, ni firmas en el diff.
