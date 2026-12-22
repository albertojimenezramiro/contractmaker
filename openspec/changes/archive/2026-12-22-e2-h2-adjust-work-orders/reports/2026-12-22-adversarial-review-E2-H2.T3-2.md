# Revisión adversarial · E2-H2.T3 (segunda)

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major de tests, dos Minor y una duda; ningún Blocker).
**Estado tras resolverlos:** los cuatro hallazgos están cerrados, cada uno con la decisión del usuario. Los
arreglos no han pasado por otra revisión; cada test nuevo se vio fallar contra el código sin el arreglo o
contra el mutante que sobrevivía.
**Rango revisado:** `5cd5b56..debd76d`, los commits del ticket con el ámbito `E2-H2.T3`, incluidos los arreglos
de la primera revisión. La numeración sigue la de la primera.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `debd76d` | verde: 758 tests, prueba de humo y comprobaciones de la imagen bien |
| `./tests-browser.sh` en `debd76d` | verde: 13 tests |
| 4 sondas de `tests/ui` y 1 en Chromium, del revisor | AR-10 y AR-11 reproducidos; AR-12 observado |
| 5 mutantes con la suite completa | 3 muertos y 2 supervivientes (uno, en código anterior al rango) |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verde: 762 y 13 tests |

## Hallazgos

### AR-9 · Ningún test fijaba que una fila puesta al día no devolviera después unas horas antiguas · Major · Confirmado · Corregido

Sin `self._known =` en `bring_up_to_date`, los 758 tests seguían en verde, y una pestaña podía guardar las 8 horas
antiguas sobre las 7 corregidas en otra.

**Corrección:** un test de dos pestañas, comprobado contra el mutante.

### AR-10 · Una fila podía quedarse sin horas mientras el entregable las contaba · Minor · Confirmado · Corregido

Al escribir sin salir del campo, guardar otra pestaña horas en esa orden, añadir una orden y después deshacer lo
escrito, la fila no se ponía al día. No se guardaba nada incorrecto.

**Corrección:** al salir de un campo con el texto que tenía, las filas se ponen al día con el encargo, con un test.

### AR-11 · Añadir una orden a un entregable quitado en otra pestaña no guardaba ni avisaba · Minor · Confirmado · Corregido

Si la otra pestaña no había podido guardar, esta no lo decía, y además usaba el desplegable ya borrado. Escribir
horas en un entregable quitado hacía lo mismo desde E2-H1.

**Corrección:** en los dos casos se guarda igual, y no se toca el desplegable borrado, con un test de cada uno.

### AR-12 · El desplegable enseña una tarifa y la orden puede entrar con otra · Duda · Aceptado

El desplegable muestra la tarifa del catálogo y la orden conserva la fijada en el encargo (RF-39).

**Decisión del usuario:** se acepta como límite, anotado en la decisión 3 del diseño.

## Mutantes

| Mutante | Estado |
|---|---|
| No actualizar `_known` al poner la fila al día | superviviente; muerto tras AR-9 |
| Quitar la protección de la fila que se está editando | muerto |
| Actualizar solo el total al cambiar las horas | muerto |
| No refrescar la página si falta el entregable al añadir | muerto |
| `has_written_hours` devuelve `False` con horas demasiado grandes (código de E2-H1) | superviviente, fuera del rango, sin corregir |
| Quitar el `return` de `_add` sin orden elegida (razonado) | sin cobertura; el botón deshabilitado lo hace casi inalcanzable |
| No devolver el foco al desplegable (razonado) | muerto |
| `shows()` sin comparar la tarifa o la descripción (razonado) | muerto |
| Orden duplicada: salir sin guardar (razonado) | muerto |

Sobre el superviviente fuera del rango: `test_removing_a_deliverable_with_hours_too_big_to_take_written_asks_first`
dice probar esa rama, pero su valor no llega a ejecutarla.

## Descartados

Ninguno.

## Lo que resistió

- CA-1 a CA-6 y «Dos pestañas añaden la misma orden», cada uno con un test que comprueba su `THEN`.
- Las correcciones de la primera revisión; a la de AR-5 le quedaban AR-9 y AR-10.
- En Chromium, abrir la lista y elegir con horas a medio escribir, y pulsar «Añadir orden» con ellas.
- El dinero (RNF-3, ADR-0012), el bloqueo (RF-40), los formatos (RNF-10), el filtro de `Host` (RNF-8) y la
  configuración (códigos repetidos).
- Las capas, los tipos, el inglés, las citas de los tests y la guía de interfaz. El diff no lleva emails, IBAN ni
  imágenes.
- No se ha repetido la medición de RNF-5 (62 a 162 ms, con un umbral de 1 s), anterior a las correcciones.
