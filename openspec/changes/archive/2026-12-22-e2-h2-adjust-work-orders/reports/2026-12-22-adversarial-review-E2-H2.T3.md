# Revisión adversarial · E2-H2.T3

**Fecha:** 22/12/2026
**Veredicto del revisor:** FAIL (un Blocker, tres Major, tres Minor y una duda).
**Estado tras resolverlos:** los ocho hallazgos están cerrados, cada uno con la decisión del usuario. Los
arreglos no han pasado por otra revisión; cada test nuevo de AR-2 a AR-4 se comprobó contra el mutante que
sobrevivía.
**Rango revisado:** `5cd5b56..be1fd94`, los commits del ticket con el ámbito `E2-H2.T3`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `be1fd94` | verde: 753 tests, prueba de humo y comprobaciones de la imagen bien |
| `./tests-browser.sh` en `be1fd94` | verde: 12 tests |
| 3 sondas de `tests/ui` y 1 en Chromium, del revisor | AR-1 y AR-5 reproducidos |
| 6 mutantes con la suite completa | 3 muertos y 3 supervivientes (AR-2 a AR-4) |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verde: 758 y 13 tests |

## Hallazgos

### AR-1 · Un cambio de lugar no dejaba la orden donde pedía el scenario · Blocker · Confirmado · Corregido

Con la categoría 150 antes de la 140, la 150-102 añadida quedaba entre la 140-102 y la 140-103, y no antes de la
140-100: solo se pone al día el lugar de la orden que entra, un límite que el diseño ya declaraba. El test de
dominio pasaba porque daba a la orden la posición 0.

**Decisión del usuario:** ajustar el requisito y el scenario al límite del diseño.
**Corrección:** specs y diseño (`d0bae9d`); el test de dominio, con posiciones de un catálogo reordenado, y uno
de la página (`8c39c32`).

### AR-2 · Ningún test veía que añadir una orden pone al día los demás entregables · Major · Confirmado · Corregido

**Corrección:** el test de la página de AR-1 (`8c39c32`).

### AR-3 · Un cambio solo de tarifa podía no redibujar la fila sin que fallara un test · Major · Confirmado · Corregido

**Corrección:** el test tiene un caso que cambia solo la tarifa y otro solo la descripción (`90f2f85`).

### AR-4 · Ningún test fijaba que se guarde al añadir una orden ya añadida en otra pestaña · Major · Confirmado · Corregido

**Corrección:** un test de dos pestañas en el que falla el primer guardado (`4d724ea`).

### AR-5 · El importe del entregable podía no coincidir con sus filas · Minor · Confirmado · Corregido

**Corrección:** las filas que no se están editando se ponen al día con las horas del encargo, también después de
escribir unas horas. Scenario y tarea nuevos (`21e0de0`).

### AR-6 · «Añadir orden» no mostraba nada en el catálogo de estados de `DeliverableEstimate` · Minor · Confirmado · Corregido

**Corrección:** el catálogo redibuja la rejilla (`5340723`). Comprobado con un test de un solo uso.

### AR-7 · Al añadir con el teclado se perdía el foco · Minor · Confirmado · Corregido

**Corrección:** el foco vuelve al desplegable, con un test en `tests/browser` (`bff2cb7`).

### AR-8 · La guía de interfaz no recogía el componente ni el cambio del patrón · Duda · Corregido

**Corrección:** `docs/interfaz.md`, §4 y §5, con el texto aprobado por el usuario.

## Mutantes

| Mutante | Estado |
|---|---|
| Refrescar solo este entregable al añadir una orden | superviviente; muerto tras AR-2 |
| `shows()` sin comparar la tarifa | superviviente; muerto tras AR-3 |
| Orden duplicada: refrescar y salir sin guardar | superviviente; muerto tras AR-4 |
| Quitar `self._saver.save()` al añadir | muerto |
| No deshabilitar las órdenes ya puestas | muerto |
| Quitar `move(target_index=…)` | muerto |
| Quitar el `return` de `_add` sin orden elegida (razonado) | sin cobertura; el botón deshabilitado lo hace casi inalcanzable |
| No vaciar la elección tras añadir (razonado) | muerto |
| No actualizar el total en `refresh` (razonado) | muerto |

## Descartados

Ninguno.

## Lo que resistió

- CA-1 a CA-6, cada uno con un test que comprueba su `THEN`.
- `:option-disable` en Chromium, también al cambiar las órdenes después de cargar la página.
- Las horas a medio escribir al pulsar «Añadir orden» se guardan y la fila conserva su valor.
- Dos pestañas: la misma orden queda una sola vez, y un entregable quitado en otra desaparece sin error.
- El dinero (RNF-3, ADR-0012), los formatos (RNF-10), el filtro de `Host` (RNF-8) y el desplegable abierto a
  1366 × 768 (RNF-9).
- Las capas, los tipos, el inglés y las citas de los tests. El diff no lleva emails, IBAN ni firmas.
