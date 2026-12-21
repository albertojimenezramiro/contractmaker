# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` es el agregado: sus entregables solo cambian con métodos que comprueban el
  bloqueo, y los ya guardados entran por el constructor. `Deliverable` se compara por
  identidad.
- El catálogo ya carga y valida las órdenes habituales de cada tipo, pero
  `DeliverableType.default_work_orders` solo guarda sus códigos. `WorkOrder` (código,
  descripción y tarifa) es una `@dataclass(frozen=True)`.
- `calculation.py` es el único sitio que redondea. Tiene `work_order_amount` y
  `validate_quantity`, e importa `Job` para `job_total`, que devuelve siempre 0,00 €.
- Guardar un encargo es una transacción que borra sus entregables y su documentación y los
  vuelve a insertar en orden; el `id` de cada entregable cambia en cada guardado y se
  reutiliza. SQLite no comprueba las claves foráneas (AR-2 de E1-H4.T2).
- El modelo de datos del `README.md` (§3) propone `JobWorkOrder`, una por orden y encargo,
  con la descripción y la tarifa, y `EstimateLine`, con las horas de una orden en un
  entregable.
- La guía de interfaz reserva `HoursField` y `ConfirmDialog` para E2, y dice que las filas
  que se editan, como las órdenes de un entregable, son un componente por fila.
- `saved_field` y `DateField` ya resuelven guardar al salir del campo solo si ha cambiado,
  el reintento y el error debajo del campo.

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E2-H1 tenga su scenario y su test (tabla al final).
- Que E2-H2, E2-H3 y E3 reciban las órdenes de cada entregable, fijadas en el encargo, con
  sus importes ya calculados por el dominio.

**Non-Goals:**

- El total del encargo: `job_total` sigue devolviendo 0,00 €, también en la lista, hasta
  E2-H3, que lo calcula con el subtotal, el IVA y los pagos.
- Repintar las demás pestañas cuando cambian unas horas (ADR-0016): cada una muestra lo
  que tenía hasta que actúa sobre ello.
- Un máximo de horas: el PRD no lo fija (README de E2). Solo se rechazan unas horas cuyo
  importe, o el del entregable, no se puede calcular exactamente al céntimo con la precisión
  de `Decimal`, además de lo que ya rechaza `validate_quantity`: el límite depende de la
  tarifa de la orden.

## Decisions

### 1. La orden fijada en el encargo es el mismo `WorkOrder` del catálogo

`WorkOrder` es un valor inmutable: el encargo fija una orden guardando el valor que tenía
el catálogo al entrar, sin una clase nueva. Además de su código, su descripción y su
tarifa, el valor lleva su `position`: el lugar de la orden entre todas las del fichero,
contado desde 1 categoría tras categoría, que pone el cargador (decisión 2). `JobWorkOrder`, que el `README.md` dejaba como
propuesta, queda como el nombre de la tabla (`job_work_orders`), no de una clase. El
glosario no cambia: `WorkOrder` es la orden de trabajo y `EstimateLine`, sus horas en un
entregable.

- **Alternativa:** una clase `JobWorkOrder` con los mismos campos. Duplica `WorkOrder`
  sin ninguna regla propia hasta RF-16 (E6), que puede añadirla si la necesita.

### 2. Las órdenes de un entregable, dentro del agregado

- `EstimateLine`, en `domain/job.py`, es una `@dataclass(frozen=True)` con `work_order` y
  `hours` (`Decimal`; 0 es «sin horas»). `amount()` llama a
  `calculation.work_order_amount`.
- `Deliverable` recibe en su constructor sus `estimate_lines` y las da en el orden del
  catálogo: por `position` de su `WorkOrder` y, si dos empatan, por código. El constructor
  rechaza con `ValueError` dos líneas con el mismo código.
  `amount()` suma los importes de sus líneas sin volver a redondear, y `has_hours` dice si
  alguna tiene horas. Cambiar unas horas sustituye la línea; solo lo hace su encargo.
- `Job.add_deliverable(deliverable_type)` crea una línea sin horas por cada orden habitual
  del tipo. Si algún entregable del encargo ya tiene esa orden, usa su `WorkOrder`; si no,
  el del catálogo (RF-39).
- `Job.set_hours(deliverable, code, hours)` comprueba el bloqueo, que el entregable está
  (`UnknownDeliverableError`) y tiene la orden (`UnknownWorkOrderError`, nuevo), y valida
  las horas con `validate_quantity` (`InvalidQuantityError`). Antes de cambiar nada calcula
  con las horas nuevas el importe de la orden y el del entregable, y si no se pueden
  calcular exactamente da el mismo `InvalidQuantityError` («es demasiado grande»).
- Unas horas válidas por sí solas pueden dar un importe que no cabe en la precisión de
  `Decimal` (hallazgo R-1 de la revisión adversarial de E2-H1.T1). `calculation.py` lo trata
  como una cantidad no válida: `work_order_amount` multiplica sin dejar que el producto se
  redondee en silencio y da `InvalidQuantityError` si no es exacto o si el importe no cabe
  al céntimo, y `sum_amounts` hace lo mismo con la suma de un entregable (ningún importe es
  negativo: si la suma cabe, no se perdió ningún céntimo por el camino). `Deliverable.amount()`
  usa `sum_amounts`.
- Las órdenes fijadas no son un estado aparte: son las de las líneas de sus entregables.
  Así, cuando ningún entregable tiene ya una orden, se olvida sola. El constructor de `Job`
  rechaza con `ValueError` dos líneas de la misma orden con distinta descripción o tarifa.

Las órdenes van en el orden del catálogo, el de las órdenes en el fichero, y no en el de la
lista `ordenes_habituales` del tipo, porque E2-H2 añade órdenes de otras categorías que no
están en esa lista (CA-3, CA-8). Como la documentación (RF-12), cada orden guarda su
`position`. Lo decidió el usuario el 21/12/2026, al revisar E2-H1.T1 (hallazgo
R-2), para que el ticket, las specs y el diseño digan lo mismo; en el catálogo de ejemplo
coincide con el orden por código.

Al contrario que la descripción y la tarifa, el lugar no se queda fijado: si el encargo ya
tiene una orden con otro lugar, `add_deliverable` pone el del catálogo actual en esa orden en
todos los entregables que la tienen, sin tocar sus horas (hallazgo AR-3 de la segunda
revisión de E2-H1.T1). Si no, el entregable nuevo saldría ordenado con lugares de dos
versiones del fichero, que no son el orden de ninguno. Lo decidió el usuario el 21/12/2026,
y el PRD recoge la excepción en RF-39: a diferencia de la documentación, cuyo lugar queda
fijado al añadirla (RF-12), el de una orden se pone al día. No cambia ningún importe.
Un empate solo puede salir si el catálogo ha cambiado y la orden aún no ha vuelto a entrar,
y lo deshace el código.

- **Límite conocido:** se ponen al día las órdenes habituales del tipo que entra, que es lo
  que `add_deliverable` conoce. Las demás órdenes del encargo conservan su lugar hasta que
  una operación que conozca el catálogo entero las ponga al día. Lo tiene que tener en
  cuenta E2-H2 al añadir una orden de otra categoría (CA-3).
- **Alternativa:** dejar el lugar fijado, como la descripción y la tarifa. Descartada: con
  un catálogo que gana órdenes por delante, un entregable nuevo sale con un orden mezclado.

- **Alternativa:** ordenar por código, sin guardar nada más. Es lo que decía E2-H2 (CA-3),
  pero el ticket de E2-H1 ya decía «en el orden del catálogo».

- **Alternativa:** guardar en `Job` un diccionario de órdenes fijadas. Habría que
  mantenerlo al quitar un entregable (y en E2-H2, una orden), y podría quedar una orden
  fijada que ya no usa nadie.

### 3. Cada tipo de entregable trae sus órdenes habituales completas

`DeliverableType.default_work_orders` pasa a ser una tupla de `WorkOrder`. El cargador ya
comprueba que cada código existe y no se repite: ahora, además, pone en su lugar la orden.
Así `add_deliverable` sigue recibiendo solo el tipo, y la página no necesita el catálogo
entero para añadir un entregable. No hay ninguna clave ni regla nueva en el fichero.

- **Alternativa:** dejar los códigos y buscar las órdenes en `Catalog` al añadir. Obliga a
  pasar el catálogo hasta `DeliverableList`, y un tipo dejaría de bastar por sí solo.

### 4. Cada objeto da su importe; solo `calculation.py` redondea

Resuelve la nota de E1-H2 del README de E2: el importe de la línea y el del entregable los
dan sus objetos (`line.amount()`, `deliverable.amount()`), y el redondeo sigue en
`calculation.py` (ADR-0012). Para que `job.py` pueda importar `calculation.py`, este importa
`Job` solo para las anotaciones (`TYPE_CHECKING`). Con el mismo criterio, E2-H3 decidirá
si el total pasa a ser `job.total()`.

### 5. `format_amount` con el -0 y los importes no finitos

Resuelve la otra nota de E1-H2: el -0 se escribe «0,00 €», y un importe infinito, que no
es un número o que no cabe al redondear da `ValueError`, como uno que no está redondeado al
céntimo, en lugar de `InvalidOperation`. En E2-H1 ningún importe es negativo, porque horas
y tarifas no lo son.

### 6. Las horas como texto: `parse_hours` y `format_hours`

En `domain/formats.py`, junto a las fechas:

- `parse_hours(text)` quita los espacios de los extremos; vacío es 0. Solo acepta cifras
  con una coma opcional y una o dos cifras detrás (`[0-9]+(,[0-9]{1,2})?`); si no, lanza
  `InvalidHoursError` con «Escribe las horas con coma y como mucho 2 decimales, por
  ejemplo 0,5». Luego pasa `validate_quantity`. Así `0.5` no entra por `Decimal("0.5")`.
- `format_hours(hours)` escribe con coma y sin ceros de más («8», «0,7», «0,25»), y vacío
  para 0.

### 7. Dos tablas y claves foráneas comprobadas

La migración 5 crea, como en el modelo del `README.md`:

- `job_work_orders`: `contract_number` (referencia a `jobs`), `code`, `description`,
  `rate` como texto (ADR-0012) y `position` como entero, con clave primaria
  `(contract_number, code)`;
- `estimate_lines`: `deliverable_id` (referencia a `deliverables`), `contract_number`,
  `code` y `hours` como texto, con clave primaria `(deliverable_id, code)` y referencia
  `(contract_number, code)` a `job_work_orders`, con su índice (ADR-0022).

La conexión activa `PRAGMA foreign_keys` al abrirse, antes de migrar (ADR-0022). Una
violación es un error de programación: llega como `IntegrityError` y no como
`JobNotSavedError`. Guardar borra en orden líneas, entregables y órdenes fijadas del
encargo, y vuelve a insertar órdenes fijadas, entregables y, con el `id` que acaba de
recibir cada uno, sus líneas. Todas las líneas se guardan, también las que no tienen horas.
No se usa `ON DELETE CASCADE`: un borrado olvidado debe fallar, no arrastrar horas.

`get` lee con una consulta más y `list_jobs` también con una, sea cual sea el número de
encargos (RNF-6): las líneas se leen unidas a la orden fijada de su encargo, y una orden que
ningún entregable usa no se guarda. El repositorio en memoria copia también las líneas.

Los entregables que ya había quedan sin órdenes (decidido por el usuario el 21/12/2026):
no se les ponen las del catálogo actual, que puede no ser el que había al añadirlos.

### 8. Las órdenes en la página: `DeliverableEstimate` y `EstimateLineRow`

En `ui/estimate.py`:

- `DeliverableEstimate` va debajo de la fila de cada entregable en `DeliverableList`. Es una
  rejilla de cinco columnas (código, descripción, horas, tarifa e importe), con la cabecera
  y una `EstimateLineRow` por orden, y al final el importe del entregable con `Amount`. Sin
  órdenes, muestra «Este entregable no tiene órdenes de trabajo.» con `EmptyState`.
- `EstimateLineRow` pone sus celdas en la rejilla de su entregable (`display: contents`),
  para que las columnas se alineen. La descripción se parte en varias líneas; la tarifa se
  escribe «7,00 €/h». En E2-H1.T3 las horas son texto («8 h»); en E2-H1.T4 pasan a
  `HoursField`.
- Al confirmar unas horas, la fila hace lo mismo que `saved_field`: si el texto no ha
  cambiado, solo reintenta; si no vale, muestra el error y no toca el encargo; si vale,
  llama a `set_hours`, pone en el campo lo que tiene el encargo, actualiza su importe y
  avisa a su `DeliverableEstimate`, que actualiza el del entregable, y guarda. Nada se
  repinta: `Amount` gana un método para cambiar su valor. La excepción es el orden: al añadir un
  entregable, `DeliverableList` llama a `refresh()` de todos los `DeliverableEstimate`, que
  se repinta solo si sus órdenes o su orden ya no son los dibujados, porque el encargo pone al día
  el lugar de las órdenes de los demás entregables (RF-41); un cambio de horas no lo repinta. Si el entregable ya no está,
  `DeliverableList` quita su fila, como con la nota.

### 9. Las piezas base `HoursField` y `ConfirmDialog`

En `ui/base.py`, como reserva la guía:

- `HoursField`: un campo con la etiqueta «Horas», alineado a la derecha con cifras del
  mismo ancho, `inputmode="decimal"`, `on_commit` al salir del campo y `show_error` y
  `hide_error`, como `DateField`. Estados: vacías, con horas, no válidas.
- `ConfirmDialog`: un diálogo con la pregunta y dos botones, «Cancelar» (secundario) y el
  de la acción (principal), que devuelve si se ha confirmado. Estado: abierto. Al quitar un
  entregable con horas pregunta «¿Quitar «Perspectiva peatonal interior» y sus horas? Se
  pierde su estimación.», con el botón «Quitar». `DeliverableList` espera la respuesta;
  después, si el entregable ya no está porque lo quitó otra pestaña, sigue como hoy.

### 10. Catálogo de estados

- `DeliverableEstimate`: sin horas, con horas, sin órdenes.
- `HoursField`: vacías, con horas, no válidas. `ConfirmDialog`: abierto.
- `DeliverableList` y `JobPage`: «con entregables» y «con datos» pasan a tener órdenes y
  horas.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- Las decisiones 1, 2, 4, 5 y 6 son del dominio y se deshacen sin tocar datos guardados.
- La 3 cambia un tipo del dominio, no el formato del fichero del catálogo (ADR-0009).
- La 7 crea tablas como dice el modelo del `README.md`, con texto para las cantidades
  (ADR-0012) y la transacción de ADR-0016. Activar `PRAGMA foreign_keys` fija una regla
  que seguirán las historias siguientes, así que se decidió aparte, en ADR-0022 (D-18),
  el 21/12/2026.
- Las 8 y 9 aplican piezas y patrones que la guía de interfaz ya reserva. Lo que añaden
  (la rejilla de una fila por componente, los textos de las piezas) entra en la guía con la
  aprobación del usuario, en los tickets de interfaz (C-UI-5).
- No hay dependencias nuevas.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Un entregable nuevo trae las órdenes habituales de su tipo, sin horas» (`estimates`) | interfaz, leyendo la base de datos; dominio | E2-H1.T3 |
| CA-2 | «Las órdenes habituales son las que dice el fichero del catálogo» (`estimates`) | interfaz, con un catálogo propio | E2-H1.T3 |
| CA-3 | «Con las horas sale el importe de cada orden y del entregable» (`estimates`) | interfaz; dominio | E2-H1.T4 |
| CA-4 | «Las horas se pueden cambiar» (`estimates`) | interfaz, leyendo la base de datos | E2-H1.T4 |
| CA-5 | «El importe de una orden se redondea al céntimo, y el medio céntimo hacia arriba» (`estimates`) | interfaz, con un catálogo propio; dominio | E2-H1.T4 |
| CA-6 | «El importe del entregable suma los importes ya redondeados» (`estimates`) y «Se suman los importes ya redondeados» (`calculations`) | interfaz, con un catálogo propio; dominio | E2-H1.T4 |
| CA-7 | «El desglose del entregable se ve dentro del encargo» (`estimates`) | interfaz; dominio | E2-H1.T3 |
| CA-8 | «Unas horas no válidas no cambian la orden» (`estimates`) | interfaz, las cuatro entradas; dominio | E2-H1.T4 |
| CA-9 | «Borrar las horas deja la orden sin horas» (`estimates`) | interfaz, vaciando y con 0 | E2-H1.T4 |
| CA-10 | «Los importes solo se leen» (`estimates`) | interfaz: ningún campo en importes ni tarifas | E2-H1.T3 |
| CA-11 | «Cada entregable tiene su propia estimación» (`estimates`) | interfaz, leyendo la base de datos; dominio | E2-H1.T4 |
| CA-12 | «Cierre forzado después de escribir unas horas» (`job-storage`) | integración, con `SIGKILL`; que salir del campo guarda, en interfaz | E2-H1.T4 |
| CA-13 | «Si no se pueden guardar las horas, se avisa» (`jobs`) | interfaz | E2-H1.T4 |
| CA-14 | «Quitar un entregable con horas pide confirmación, que se puede cancelar», «Al confirmar, el entregable con horas se quita» y «Un entregable sin horas se quita sin preguntar» (`jobs`) | interfaz, leyendo la base de datos | E2-H1.T5 |

## Risks / Trade-offs

- [Unas horas válidas con un importe que no cabe en `Decimal` darían `InvalidOperation` al
  calcular, y si se guardaran, el encargo no se podría abrir] → `set_hours` calcula antes de
  cambiar nada y rechaza con `InvalidQuantityError`; tests con un 1 seguido de 25 ceros a
  22,00 €/h, con la suma de dos órdenes que no cabe y con un producto que se redondearía en
  silencio.
- [Las órdenes de un entregable podrían salir en otro orden al leerlas, o moverse si se
  reordena el catálogo] → Cada orden guarda su `position` y `add_deliverable` la pone al día;
  tests con un catálogo en el que la 140-102 va antes que la 140-101, con el orden de la lista
  del tipo distinto, y con un catálogo reordenado después de añadir un entregable.
- [Un céntimo de diferencia no hace fallar nada] → Los casos de 7,425, 14,86 € y 117,60 €
  están en los tests del dominio, no solo en pantalla.
- [Si la tarifa se leyera del catálogo cada vez, todo funcionaría hasta que cambiara] →
  Tests con un catálogo cambiado después de añadir la orden, con otro entregable del mismo
  encargo y con otro encargo.
- [Unas horas podrían acabar en otro entregable al reutilizarse los `id`] → Claves
  foráneas comprobadas, borrado en orden y el test de quitar el primero de tres.
- [Horas o tarifas guardadas como número pasarían por `float` sin error] → Columnas de
  texto y un test que relee 0,33 y 22,50 exactos.
- [`Decimal("0.5")` acepta el punto] → `parse_hours` comprueba el formato antes de
  convertir, con las cuatro entradas de CA-8 en sus tests.
- [Repintar una fila al recalcular perdería lo que se escribe en otra] → Las filas no se
  repintan; un test escribe en dos órdenes seguidas.
- [El diálogo espera la respuesta y la otra pestaña puede quitar el entregable mientras]
  → Test con dos pestañas: al confirmar no falla ni quita otro.
- [Cinco columnas y descripciones largas a 1366 px; doce campos con su etiqueta y su error]
  → El test de `tests/browser` sin desplazamiento horizontal pasa a incluir un entregable con
  sus órdenes y un error de horas.
- [Más filas en cada guardado y en la lista] → Se mide RNF-6 con 500 encargos de 10
  entregables con 12 órdenes, y RNF-5 con un encargo de 10 entregables con 12 órdenes, y se
  anotan en `docs/prd/mediciones-rnf.md`.
- [Activar las claves foráneas sobre datos antiguos con referencias rotas haría fallar el
  guardado] → La herramienta siempre las ha escrito bien; el test de la migración
  comprueba `PRAGMA foreign_key_check` vacío sobre una base de datos en la versión 4.

## Migration Plan

Al arrancar, la base de datos pasa a la versión 5 después de copiarse junto a ella. Los
entregables que había se quedan sin órdenes. Para volver a una versión anterior de la
herramienta hay que recuperar esa copia, y se pierde lo hecho después.
