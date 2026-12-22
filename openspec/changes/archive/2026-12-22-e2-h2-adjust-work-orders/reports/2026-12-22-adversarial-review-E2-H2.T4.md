# Revisión adversarial · E2-H2.T4

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS (tres Minor; ningún Blocker ni Major).
**Estado tras resolverlos:** los tres hallazgos están cerrados, con la decisión del usuario. Los arreglos no han
pasado por otra revisión; el test de AR-1 se vio fallar sin el arreglo.
**Rango revisado:** `13c6f49..fdbdc59`, los commits del ticket con el ámbito `E2-H2.T4`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `fdbdc59` | verde: 776 tests, prueba de humo y comprobaciones de la imagen bien |
| `./tests-browser.sh` en `fdbdc59` | verde: 14 tests |
| 5 sondas en Chromium, del revisor | AR-1 reproducido; el resto aguanta |
| 7 mutantes | 7 muertos |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verde: 776 y 15 tests |

## Hallazgos

### AR-1 · Un clic en «Quitar» podía perderse, y repetirlo quitaba otra orden · Minor · Confirmado · Corregido

Con unas horas no válidas sin tomar (`0.5`), al pulsar «Quitar» en una orden de más abajo salía el error del
campo, las filas bajaban unos 37 px antes de soltar el botón y el clic se perdía. Un segundo clic en el mismo
sitio quitaba la orden de encima, sin confirmación.

**Corrección:** pulsar «Quitar» con el ratón no quita el foco del campo, así que el error no sale en ese momento
(`5bf1ad1`, anotado en la decisión 5 del diseño), con un test en `tests/browser`.

### AR-2 · La guía de interfaz describía la rejilla sin «Quitar» · Minor · Confirmado · Corregido

`docs/interfaz.md` decía cinco columnas. Corregido con el texto que aprobó el usuario (`9a8bb9a`).

### AR-3 · El test de CA-11 no comprobaba en disco la tarifa · Minor · Confirmado · Corregido

Volvía a abrir la página, que enseña el encargo que ya está en memoria. Ahora lee la tarifa con un repositorio
nuevo (`32092b2`).

## Mutantes

| Mutante | Estado |
|---|---|
| Quitar una orden sin guardar | muerto |
| Orden ya quitada en otra pestaña: refrescar y salir sin guardar | muerto |
| Entregable quitado en otra pestaña: no poner la página al día | muerto |
| Horas en una orden quitada: no quitar la fila | muerto |
| Horas en una orden quitada: no guardar | muerto |
| El filtro del doble clic emite siempre | muerto, en Chromium |
| No borrar las órdenes fijadas al guardar (código anterior al rango) | muerto, por otros tests que el de CA-11 (AR-3) |
| El desplegable ocupa 5 columnas en lugar de 6 (razonado) | equivalente en la práctica: solo cambia su ancho |

## Descartados

Ninguno.

## Lo que resistió

- CA-7 a CA-11 y los dos scenarios de dos pestañas del ticket, cada uno con un test que comprueba su `THEN`.
- En Chromium, pulsar «Quitar» con 8 horas a medio escribir en otra fila las conserva y las guarda; quitar la
  propia fila, o las 12, no da errores.
- Con el teclado, tras quitar con Enter el foco pasa al cuerpo de la página, pero el siguiente Tab cae en las horas
  de la fila que ocupa su sitio.
- El cierre forzado (RNF-7), el bloqueo (RF-40), el dinero (ADR-0012), el filtro de `Host` (RNF-8) y el catálogo de
  estados (este, leído).
- Las capas, los tipos, el inglés, las citas de los tests y la privacidad.
