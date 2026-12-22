# Design

## Context

El motivo está en `proposal.md`. Lo que dejó E2-H1 y condiciona el enfoque:

- `Job` es el agregado. Cada `Deliverable` tiene sus `EstimateLine` (`work_order` y
  `hours`), ordenadas por la `position` de su `WorkOrder` y, si empatan, por código; su
  constructor rechaza dos líneas con el mismo código. Solo el encargo las cambia, con
  métodos privados del entregable (`_set_hours`, `_replace_work_order`).
- Las órdenes fijadas en el encargo no son un estado aparte: `Job._pinned_work_orders()`
  las saca de las líneas. Una orden que ningún entregable tiene se olvida sola (RF-39).
- `add_deliverable` usa el `WorkOrder` fijado si el encargo ya tiene la orden, pero con la
  `position` del catálogo actual, y la pone al día en todos los entregables que la tienen
  (hallazgo AR-3 de E2-H1.T1). El design de E2-H1 dejó dicho que E2-H2 debía tenerlo en
  cuenta al añadir una orden de otra categoría.
- `set_hours` da `UnknownWorkOrderError` si el entregable no tiene la orden. En la
  interfaz nadie la captura: hasta ahora una orden no podía desaparecer.
- Guardar borra y vuelve a escribir las líneas, los entregables y las órdenes fijadas del
  encargo (ADR-0022); cualquier orden en cualquier entregable ya se guarda.
- En la página, `DeliverableEstimate` es una rejilla de cinco columnas con una
  `EstimateLineRow` por orden. Su `refresh()` repinta la rejilla entera si las órdenes, o su
  orden, no son las dibujadas. `DeliverableList` no repinta nunca una fila de entregable:
  quita las que se van y añade las nuevas, porque el clic de «Quitar» puede llegar antes de
  que se salga del campo de otra fila.
- `JobPage` tiene el catálogo, pero a `DeliverableList` solo le pasa el encargo.
- El catálogo de ejemplo solo tiene la categoría 140, con 12 órdenes. La plantilla de
  presupuesto tiene 29 en 7 categorías, y ya da el código 110-101 a «Presupuestos –
  presupuesto para futuro cliente»: la repetición del 110-100 solo está en la copia de la
  hoja del ejemplo 20240024 (H-57).
- La guía de interfaz tiene el patrón «Añadir desde el catálogo» (desplegable y botón
  secundario, elegir no añade) y dice que quitar una orden no pide confirmación.

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E2-H2 tenga su scenario y su test (tabla al final).
- Que añadir o quitar una orden no repinte las demás filas del entregable, para no perder
  lo que se está escribiendo en otra.

**Non-Goals:**

- Las horas totales del encargo: la aceptación de RF-42 dice que bajan al quitar una orden,
  pero el total de horas llega con E2-H3, que lo prueba.
- Buscar una orden escribiendo en el desplegable: con 29 órdenes no hace falta, y ningún
  criterio lo pide.
- Poner al día el lugar de las órdenes que no se añaden: como en E2-H1, solo se pone al día
  la orden que entra (límite conocido de la decisión 2 de E2-H1). Tras reordenar categorías,
  la orden que entra puede quedar entre órdenes de otra: se acepta (decidido el 22/12/2026,
  al revisar E2-H2.T3).
- Añadir o quitar órdenes con «PDF generado» en la página: el dominio lo rechaza
  (`JobLockedError`), y la página en solo lectura llega con E3 y E5.

## Decisions

### 1. `Job.add_work_order` y `Job.remove_work_order`

En `domain/job.py`, con la misma forma que `set_hours`:

- `add_work_order(deliverable, work_order) -> EstimateLine` comprueba el bloqueo, que el
  entregable está (`UnknownDeliverableError`) y que no tiene ya esa orden
  (`DuplicateWorkOrderError`, nueva, como `DuplicateRequiredDocumentError`). La línea entra
  sin horas. Si algún entregable del encargo ya tiene la orden, usa su `WorkOrder` con la
  `position` del que recibe, y la pone al día en todos los que la tienen, sin tocar sus
  horas; si no, el que recibe, que es el del catálogo (RF-39). Es la regla de
  `add_deliverable` aplicada a una orden: las dos comparten el código que la aplica.
- `remove_work_order(deliverable, code)` comprueba el bloqueo, que el entregable está y que
  tiene la orden (`UnknownWorkOrderError`), y quita su línea con sus horas.
- El entregable gana `_add_line` y `_remove_line`, solo para su encargo, que mantienen el
  orden del catálogo. Quitar la última línea de una orden en el encargo la olvida sola,
  porque las órdenes fijadas salen de las líneas: CA-11 no necesita código propio.

- **Alternativa:** `add_work_order` recibe el código y busca la orden en el catálogo. El
  dominio no tiene el catálogo, y el encargo tendría que recibirlo; la página ya tiene el
  `WorkOrder` que ha elegido el diseñador.

### 2. El catálogo de ejemplo copia la plantilla de presupuesto

`config-sample/catalogos.toml` pasa a tener las 7 categorías, en el orden de la plantilla
(100, 110, 120, 130, 140, 150 y 160), con sus 29 órdenes, sus descripciones tal cual
(también los guiones cortos de la 140-100, la 130-101 y la 160-100) y sus tarifas. El
nombre de cada categoría empieza con mayúscula, como ya hace la 140 «Imagen estática,
render» y el glosario: la plantilla los escribe en minúscula. No cambia ninguna clave del
fichero ni el cargador.

La 140-100 pasa de la posición 1 a la 11. Los tests que comprueban las posiciones con el
catálogo de ejemplo se ajustan; los que usan un catálogo propio no cambian.

### 3. `WorkOrderPicker`: un desplegable con las órdenes agrupadas

Un componente del dominio en `ui/estimate.py`, al final de la rejilla de cada
`DeliverableEstimate` (ocupa todas sus columnas). Sigue el patrón «Añadir desde el
catálogo»: un `ui.select` con la etiqueta «Orden de trabajo» y el botón secundario «Añadir
orden», deshabilitado hasta que se elige una orden. Elegir no añade nada.

- Las opciones son, en el orden del catálogo, una cabecera por categoría («140 · Imagen
  estática, render») seguida de sus órdenes, cada una con su código, su descripción y su
  tarifa («140-110 · Render – Renderizado · 7,00 €/h»).
- Las cabeceras y las órdenes que el entregable ya tiene están deshabilitadas: Quasar no
  deja elegirlas. NiceGUI 4.1 envía cada opción como `{value, label}` sin ningún campo más,
  así que se marcan con la prop `:option-disable` de Quasar, una expresión que compara el
  valor de la opción con la lista de las deshabilitadas. La lista se pone al día cada vez
  que cambian las órdenes del entregable.
- Además, una cabecera no corresponde a ningún `WorkOrder`: aunque el navegador la
  enviara, el botón no se habilita y no se añade nada. Una orden repetida la rechaza el
  dominio.
- La tarifa de cada opción es la del catálogo. Si otro entregable del encargo ya tiene la
  orden, entra con la tarifa fijada (RF-39), que puede ser otra: la fila muestra la que se
  aplica. Es un límite aceptado (decidido el 22/12/2026, al revisar E2-H2.T3).
- Después de añadir, la elección se vacía y el botón se deshabilita, porque la orden
  elegida ya no se puede elegir. Es lo único que cambia respecto al patrón, donde el tipo
  se queda elegido para repetirlo.

Si al empezar E2-H2.T3 la prop `:option-disable` no deja las opciones sin poder elegirse en
un navegador real, el ticket pasa a XL (nota de riesgo): se para y se propone separar el
desplegable en un ticket aparte. El componente y el patrón entran en la guía de interfaz con
la aprobación del usuario (C-UI-5).

- **Alternativa:** elegir la orden la añade, sin botón. Un clic menos, pero no sigue el
  patrón de la guía, y un error al elegir añade una orden.
- **Alternativa:** una pieza base `GroupedSelect`, genérica. Las piezas base las decide el
  usuario, y de momento solo hay un desplegable agrupado.

### 4. `DeliverableEstimate` deja de repintar las filas que ya tiene

`refresh()` pasa a funcionar como `_update_rows` de `DeliverableList`, con las filas por
código de orden:

- quita las filas de las órdenes que el entregable ya no tiene, y las de una orden cuyo
  `WorkOrder` ha cambiado de descripción o de tarifa (solo pasa si se quitó y volvió a
  entrar desde otra pestaña con otro catálogo);
- añade las de las órdenes nuevas;
- y las mueve al orden del catálogo (`move(target_index=…)`), detrás de la cabecera.

La cabecera, el `EmptyState` de «sin órdenes», el importe del entregable y el
`WorkOrderPicker` se dibujan una vez y se muestran u ocultan. Así añadir o quitar una orden,
y el cambio de lugar de E2-H1 al añadir un entregable, no repintan las demás filas, y el
campo de horas que se estaba escribiendo en otra sigue ahí cuando llega su salida.

- **Alternativa:** repintar la rejilla entera, como ahora. Se perdería lo escrito en una
  fila si el clic de «Quitar» o de «Añadir orden» llega antes que su salida del campo, que es
  la nota de riesgo de E2-H2.T4.

Las filas que siguen se ponen al día con las horas del encargo, que otra pestaña puede haber
cambiado, salvo las que tienen algo escrito que el encargo aún no tiene. También después de
escribir unas horas, para que el importe del entregable sea la suma de las filas que se ven
(decidido el 22/12/2026, al revisar E2-H2.T3).

### 5. «Quitar» en cada orden

`EstimateLineRow` gana una sexta celda con el botón secundario «Quitar», sin cabecera. Lo
quita al momento, sin confirmación (guía de interfaz, «Confirmaciones»), y guarda. Como el
«Quitar» de un entregable, solo responde al primer clic de un doble clic, porque la fila de
abajo sube y el segundo clic la quitaría también: la expresión `_NOT_THE_SECOND_CLICK` pasa
de `deliverable_list.py` a `ui/base.py`, que la comparten los dos.

Pulsarlo con el ratón no quita el foco del campo que se está escribiendo: si sus horas no
valen, el error saldría debajo, las filas se moverían antes de soltar el botón y el clic se
perdería. Esas horas se toman al salir de su campo (hallazgo de la revisión de E2-H2.T4).

El botón queda en el orden del tabulador, después de las horas de su fila: de unas horas a
las de la orden siguiente hacen falta dos Tab, y no uno como en E2-H1 (decidido el
22/12/2026, al implementar E2-H2.T4).

- **Alternativa:** sacarlo del orden del tabulador. Sin ratón no se podría quitar una orden.
- **Alternativa:** que Tab salte de unas horas a las siguientes. Pide código propio en el
  navegador y deja un orden de foco que no es el de la pantalla.

### 6. Dos pestañas

Cada caso sigue la regla de los documentos y de los entregables: lo que la otra pestaña ya
hizo no es un error, la página se pone al día y se guarda igual, para que un fallo de
guardado de la otra se avise también en esta.

- Añadir una orden que ya se añadió en otra: `DuplicateWorkOrderError` se ignora, y
  `refresh()` muestra la fila que faltaba.
- Quitar una orden que ya se quitó: `UnknownWorkOrderError` se ignora, y la fila se va.
- Escribir horas en una orden quitada en otra: `DeliverableEstimate` captura
  `UnknownWorkOrderError` en `_change_hours`, hace `refresh()` y la fila se va, como con un
  entregable quitado.
- En los tres, si lo que falta es el entregable, `UnknownDeliverableError` llama a
  `on_removed`, como hoy.

### 7. El catálogo llega a cada entregable

`JobPage` pasa `catalog.categories` a `DeliverableList`, y esta a cada `DeliverableEstimate`.
No hace falta el catálogo entero: el desplegable solo necesita las categorías con sus
órdenes.

### 8. Catálogo de estados

- `WorkOrderPicker`: sin elegir, orden elegida.
- `DeliverableEstimate`: los tres de E2-H1, ahora con el desplegable y el «Quitar» de cada
  orden; «sin órdenes» muestra que se pueden añadir.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- La 1 es del dominio y se deshace sin tocar datos guardados: no hay migración.
- La 2 cambia el contenido del fichero de ejemplo, no su formato (ADR-0009).
- Las 3, 4 y 5 aplican el patrón «Añadir desde el catálogo» y la regla de no repintar filas
  de `DeliverableList`. Lo que añaden (el desplegable agrupado, la elección que se vacía,
  «Quitar» en cada orden) entra en la guía con la aprobación del usuario (C-UI-5).
- La 6 sigue RNF-7 y ADR-0016, como E1-H4, E1-H5 y E2-H1.
- No hay dependencias nuevas, y ninguna decisión pide un ADR.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «A un entregable se le cargan órdenes de otras categorías» (`estimates`) | interfaz; dominio | E2-H2.T3 |
| CA-2 | «Una orden añadida entra sin horas, con la descripción y la tarifa del catálogo» (`estimates`) | interfaz; dominio | E2-H2.T3 |
| CA-3 | «Las órdenes de un entregable van en el orden del catálogo» (`estimates`) | interfaz; dominio | E2-H2.T3 |
| CA-4 | «Se puede elegir cualquiera de las 29 órdenes del catálogo, agrupadas en sus 7 categorías» (`estimates`) y «Catálogo de ejemplo» (`configuration`) | interfaz; integración, con el catálogo de ejemplo | E2-H2.T3 |
| CA-5 | «Una categoría no se puede estimar» (`estimates`) | navegador real; interfaz | E2-H2.T3 |
| CA-6 | «Una orden no puede estar dos veces en el mismo entregable» (`estimates`) | navegador real; interfaz; dominio | E2-H2.T3 |
| CA-7 | «Al quitar una orden desaparecen sus horas y su importe, sin pedir confirmación» (`estimates`) | interfaz, leyendo la base de datos; dominio | E2-H2.T4 |
| CA-8 | «Una orden quitada se puede volver a añadir, sin horas y en su sitio» (`estimates`) | interfaz; dominio | E2-H2.T4 |
| CA-9 | «Un entregable puede quedarse sin órdenes» (`estimates`) | interfaz; dominio | E2-H2.T4 |
| CA-10 | «Cierre forzado después de añadir y quitar órdenes» (`job-storage`) | integración, con `SIGKILL`; que añadir y quitar guardan, en interfaz | E2-H2.T4 |
| CA-11 | «Una orden vuelta a añadir toma la tarifa que otro entregable conserva» y «Una orden que ya no está en ningún entregable vuelve a entrar con la tarifa del catálogo» (`estimates`) | interfaz, con un catálogo cambiado; dominio | E2-H2.T4 |

Sin criterio propio, de la nota de riesgo de los tickets: «Un cambio de lugar en el catálogo
se aplica al añadir esa orden a otro entregable» (`estimates`, dominio, E2-H2.T1) y los tres
scenarios de dos pestañas de `job-storage` (interfaz, E2-H2.T3 y E2-H2.T4).

## Risks / Trade-offs

- [Al volver a añadir una orden se toma el `WorkOrder` del catálogo aunque otro entregable
  la tenga fijada, o al revés; no se nota hasta que el catálogo cambia] → Tests del dominio
  con un `WorkOrder` del catálogo distinto del fijado, en los dos casos de CA-11, y el test
  de interfaz con un catálogo cambiado.
- [La orden vuelve con la `position` que tenía y no con la del catálogo actual] → Test del
  dominio con el catálogo reordenado.
- [Una errata en una descripción o una tarifa de las 29 llegaría al contrato sin que nada
  fallara] → El test de integración compara las 29 órdenes con la plantilla, una por una:
  código, descripción y tarifa.
- [`:option-disable` solo actúa en el navegador: un test de `tests/ui` no ve si una opción
  se puede elegir] → Un test de `tests/browser` intenta elegir una cabecera y una orden ya
  puesta; en `tests/ui`, que la lista de deshabilitadas es la que toca y que una cabecera no
  habilita el botón.
- [Dos pestañas añaden la misma orden: fallaría sin avisar o la duplicaría] → Test de dos
  ventanas y el constructor de `Deliverable`, que ya rechaza dos líneas con el mismo código.
- [Una pestaña quita una orden mientras la otra escribe sus horas] → Test de dos ventanas:
  la fila se va sin error y no cambia ninguna otra orden.
- [Quitar o añadir una orden borra lo que se escribía en otra fila] → `refresh()` no repinta
  las filas que siguen (decisión 4); un test escribe en una fila y, sin salir del campo,
  quita otra orden.
- [Una sexta columna y un desplegable con descripciones largas a 1366 px] → El test de
  `tests/browser` sin desplazamiento horizontal pasa a incluir la columna de «Quitar» y el
  desplegable abierto.
- [Diez entregables con un desplegable de 36 opciones cada uno pueden hacer más lenta la
  página] → Se mide RNF-5 al añadir una orden en un encargo de 10 entregables con 12
  órdenes, y se anota en `docs/prd/mediciones-rnf.md`.

## Migration Plan

No hay migración de datos. Un diseñador con un `catalogos.toml` propio no ve ningún cambio;
sin él, el catálogo de ejemplo trae las 29 órdenes al arrancar. Los encargos ya guardados
conservan sus órdenes con lo que tenían fijado.
