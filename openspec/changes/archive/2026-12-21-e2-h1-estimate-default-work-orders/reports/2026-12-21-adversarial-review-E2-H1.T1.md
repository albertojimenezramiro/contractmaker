# Revisión adversarial · E2-H1.T1

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major y una duda).
**Estado tras resolverlos:** AR-1 corregido y AR-2 decidido por el usuario; los dos cerrados.
**Rango revisado:** `12a0058..037a987`, los siete commits con el ámbito `E2-H1.T1` hasta la
tarea 1.7. Las correcciones (commits `12ea8a0`, `56373f1` y `5f18d3a`) pasaron por una
segunda revisión, que está al final de este informe.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `037a987` | verde: 586 tests, cobertura del 100 %, Ruff limpio, prueba de humo bien |
| `parse_hours("1" + "0"*25)`, `Job.set_hours(...)` y después `Deliverable.amount()` | las horas se aceptan y `amount()` lanza `InvalidOperation` |
| 8 mutantes ejecutados en un worktree temporal (borrado) | los 8 muertos |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Se aceptan horas cuyo importe no se puede calcular · Major · Confirmado · Corregido

`validate_quantity` solo mira si las horas caben con sus céntimos, pero `work_order_amount`
multiplica por la tarifa y el producto puede pasar de los 28 dígitos de `Decimal`. Ejecutado:
10^25 horas se aceptan y, a 22,00 €/h, el importe lanza `InvalidOperation`. En T2 y T4 esas
horas se guardarían y el encargo ya no se podría abrir.

**Decisión del usuario (opción 1):** `Job.set_hours` rechaza con `InvalidQuantityError` unas
horas cuyo importe, o el del entregable, no se puede calcular exactamente; sin inventar un
máximo de horas.

**Corrección:** requirement «Horas cuyo importe no se puede calcular» (`estimates`) y tres
scenarios en `calculations`; decisión 2 del diseño; tarea 1.8. Código: `work_order_amount`
multiplica sin permitir un redondeo del producto, `sum_amounts` para la suma del entregable,
y `Deliverable._set_hours` calcula antes de cambiar nada. Commits `12ea8a0` y `56373f1`.

### AR-2 · «En el orden del catálogo» (ticket) frente a «ordenadas por código» (spec) · Dudoso · Decidido

El CA-1 del ticket pedía el orden del catálogo, y la spec, el diseño, el código y E2-H2 CA-3
decían «por código». Con el catálogo de ejemplo coinciden.

**Decisión del usuario:** por posición en el catálogo, el criterio de la documentación (RF-12),
para que todas las fuentes digan lo mismo.

**Corrección:** `WorkOrder` gana `position` (lugar entre todas las órdenes del fichero,
categoría tras categoría); `Deliverable` ordena por `(position, code)`; spec `estimates` con
dos scenarios y `job-storage` con el lugar fijado en el encargo; decisiones 1, 2 y 7 del
diseño; tareas 1.9, 2.3, 2.4 y 3.2; título de E2-H2 CA-3 («van en el orden del catálogo»).
Commits `12ea8a0` y `5f18d3a`.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Redondear la suma exacta en vez de sumar importes redondeados | `job.py` `Deliverable.amount` | sí | Muerto (14,86 €) |
| No fijar la orden en el encargo (`pinned.get(code, work_order)` por `work_order`) | `job.py` `add_deliverable` | sí | Muerto |
| Quitar la normalización del -0 | `formats.py` `format_amount` | sí | Muerto |
| Quitar `validate_quantity(hours)` | `job.py` `set_hours` | sí | Muerto |
| Quitar `self._pinned_work_orders()` del constructor | `job.py` `Job.__init__` | sí | Muerto |
| Quitar `continue` tras «no está en ninguna categoría» | `loader.py` | sí | Muerto |
| Quitar `_check_contains` | `job.py` `set_hours` | sí | Muerto |
| Comparar solo la tarifa, no la descripción | `job.py` `_pinned_work_orders` | sí | Muerto |
| Quitar `_check_unlocked` en `set_hours` | `job.py` | razonado | Muerto |
| `any` por `all` en `has_hours` | `job.py` | razonado | Muerto |
| Quitar `sorted` en `Deliverable` | `job.py` | razonado | Muerto |
| Quitar la guarda `if "." in text` | `formats.py` `format_hours` | razonado | Muerto |
| `{1,2}` por `{1,3}` en `_HOURS_PATTERN` | `formats.py` | razonado | Muerto |
| `ROUND_HALF_UP` por `ROUND_HALF_EVEN` | `calculation.py` | razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Dinero (RNF-3, ADR-0012): sin `float`; solo redondea `calculation.py`; `Deliverable.amount()`
  suma sin volver a redondear; la trampa `FloatOperation` sigue activa.
- `format_amount`: infinito, NaN, sNaN y 1E+30 dan `ValueError`; -0 se escribe «0,00 €».
- Bloqueo (RF-40): `set_hours` lo comprueba primero y no hay otro camino para cambiar las horas.
- RF-39: la orden fijada, el otro encargo, el olvido al quitar el último entregable y el
  constructor con dos versiones tienen test.
- Formato de las horas (RNF-10): `[0-9]` y no `\d`; se rechazan el punto, el signo, `1e2`, `NaN`
  y los espacios internos; lo escrito se lee igual.
- Configuración (ADR-0009): los códigos desconocidos o repetidos siguen dando su error.
- Reglas de `CLAUDE.md` y glosario: capas, idioma, tipos y citas de los tests.
- Privacidad: ni emails, ni IBAN, ni firmas en el diff.
- Los repositorios aún no guardan `estimate_lines`: es el estado previsto hasta T2, y la rama
  solo se fusiona al terminar la historia.

---

# Segunda revisión adversarial · E2-H1.T1

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS (solo hallazgos Minor).
**Estado tras resolverlos:** AR-3, AR-4 y AR-5 corregidos; los tres cerrados.
**Rango revisado:** `12a0058..d2d3f6c`, los diez commits con el ámbito `E2-H1.T1`, con las
correcciones de AR-1 y AR-2.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `d2d3f6c` | verde: 600 tests, cobertura del 100 %, Ruff limpio, prueba de humo bien |
| 7 mutantes ejecutados en un worktree temporal (borrado) | los 7 muertos |
| Un catálogo que pone dos órdenes delante de la 140-103, en un encargo que ya la tenía | el entregable nuevo sale `['140-103', '140-104']` en ese encargo y `['140-104', '140-103']` en otro |
| `sum_amounts([99999999999999999999999999.99, 0.02, -1.00])` | `...99.00`; el exacto es `...99.01` |
| `Deliverable` con dos líneas de la 140-110 de 8 h | se acepta, con 2 líneas y 112,00 € |

## Hallazgos

### AR-3 · El lugar fijado en el encargo y el del catálogo actual se mezclan · Minor · Confirmado · Corregido

`add_deliverable` mezclaba `position` de dos versiones del fichero: la fijada en el encargo y
la del catálogo actual. El entregable nuevo salía en un orden que no era el de ninguno de
los dos, y con E2-H2 la 130-102 podía quedar entre la 140-102 y la 140-103 (CA-3).

**Decisión del usuario (opción 1):** el lugar se pone al día con el del catálogo actual al
añadir un entregable, en todos los entregables del encargo y sin tocar sus horas; la
descripción y la tarifa siguen fijadas (RF-39).

**Corrección:** requirement «El lugar de una orden se pone al día con el catálogo»
(`estimates`), decisión 2 del diseño, tarea 1.10. Commits `eaa4ddc` y `c16fc21`.

**Límite conocido:** solo se ponen al día las órdenes habituales del tipo que entra, que es lo
que `add_deliverable` conoce. E2-H2, que sí conoce el catálogo entero al añadir una orden,
tiene que poner al día las demás.

### AR-4 · `Deliverable` acepta la misma orden dos veces · Minor · Confirmado · Corregido

Dos líneas de la 140-110 con 8 h daban 2 líneas y 112,00 €. RF-14 dice que una orden no puede
estar dos veces en un mismo entregable. **Corrección:** el constructor lanza `ValueError`
(tarea 1.11, commit `ae03487`).

### AR-5 · `sum_amounts` dependía de que no hubiera importes negativos · Minor · Confirmado · Corregido

Con un importe negativo, la suma redondeaba una suma parcial y perdía un céntimo sin avisar
(RNF-3, ADR-0012). **Corrección:** `sum_amounts` suma con la trampa `Inexact`, sobre una lista
ya calculada para no atrapar el redondeo legítimo de cada importe (tarea 1.12, commit
`1481cfa`).

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `traps[Inexact] = False` (el producto se redondea en silencio) | `calculation.py` `work_order_amount` | sí | Muerto |
| `_fit_to_cent(product)` por `round_to_cent(product)` | `calculation.py` `work_order_amount` | sí | Muerto |
| `sum_amounts` sin `_fit_to_cent` | `calculation.py` | sí | Muerto |
| Quitar la comprobación `sum_amounts(...)` de `_set_hours` | `job.py` | sí | Muerto |
| Ordenar solo por `position`, sin desempatar por código | `job.py` | sí | Muerto |
| Posición contada por categoría y no en todo el fichero | `loader.py` | sí | Muerto |
| `_pinned_work_orders` sin comparar `position` | `job.py` | sí | Muerto |
| `sum(...)` empezando en `Decimal(0)` en lugar de `0.00` | `calculation.py` | razonado | Equivalente |
| Quitar el filtro `if order.code` del diccionario `orders` | `loader.py` | razonado | Equivalente |

## Descartados

Ninguno.

## Lo que resistió

- Los 7 scenarios de `calculations` y los de dominio de `estimates` tienen su test con el
  `THEN` comprobado.
- Dinero (RNF-3, ADR-0012): sin `float`, solo `calculation.py` cuantiza, `ROUND_HALF_UP` y la
  trampa `FloatOperation` intactos, `format_amount` con -0 y no finitos.
- Bloqueo (RF-40): `set_hours` y `add_deliverable` lo comprueban primero.
- Configuración (ADR-0009), formatos de horas (RNF-10), capas (ADR-0003) y reglas de
  `CLAUDE.md`.
- La nota de E5 coincide con el texto aprobado y el título de E2-H2 CA-3 está actualizado.
- Privacidad: ni emails, ni IBAN, ni firmas en el diff.

---

# Tercera revisión adversarial · E2-H1.T1

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS (una duda y un Minor, ningún Major).
**Estado tras resolverlos:** AR-6 y AR-7 resueltos con documentación; cerrados.
**Rango revisado:** `12a0058..6e69287`, con las correcciones de AR-3 a AR-5 y el glosario.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `6e69287` | verde: 605 tests, cobertura del 100 %, Ruff limpio, prueba de humo bien |
| 6 mutantes ejecutados en un worktree temporal (borrado) | los 6 muertos |
| Búsqueda de `@`, IBAN y firmas en las líneas añadidas | ninguno |

## Hallazgos

### AR-6 · Poner al día el lugar contradice el texto de RF-39 y el motivo de RF-12 · Dudoso · Confirmado · Resuelto

RF-39 decía que cambiar el catálogo no cambia lo ya añadido, y el motivo de RF-12 que se toma el
orden al añadir para no alterar un encargo preparado. La decisión AR-3 hacía lo contrario con el
lugar de las órdenes, sin que el PRD lo recogiera, y el diseño citaba RF-12 como precedente.
Con un encargo reabierto tras el PDF (E5) y el catálogo reordenado, el desglose de los
entregables que ya estaban saldría ordenado distinto; los importes no cambian.

**Decisión del usuario:** mantener AR-3 y cambiar el PRD. **Corrección:** RF-39 recoge la
excepción («El lugar de una orden en el catálogo es la excepción: se pone al día en el encargo
al añadir un entregable con esa orden, sin tocar sus horas, y no cambia ningún importe»); el
diseño ya no presenta RF-12 como precedente, sino como la diferencia; el requirement de
`estimates` cita RF-39.

### AR-7 · El glosario daba `position` como único nombre en código · Minor · Confirmado · Resuelto

`RequiredDocument.catalog_position` y su columna `required_documents.catalog_position` ya
existían con el mismo significado. **Corrección:** «Lugar en el catálogo» recoge los dos
nombres y dice que el de la documentación queda fijado al añadirla y el de una orden se pone al
día.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `_replace_work_order` no reordena | `job.py` | sí | Muerto |
| Quitar el bucle que pone al día el lugar en los entregables existentes | `job.py` `add_deliverable` | sí | Muerto |
| `codes.count(code) > 1` por `> 2` | `job.py` `Deliverable.__init__` | sí | Muerto |
| `traps[Inexact] = False` en la suma | `calculation.py` `sum_amounts` | sí | Muerto |
| Poner las horas a 0 al cambiar el lugar | `job.py` `_replace_work_order` | sí | Muerto |
| No poner el lugar del catálogo actual en el entregable nuevo | `job.py` `add_deliverable` | sí | Muerto |
| Calcular los importes dentro del contexto con `Inexact` | `calculation.py` `sum_amounts` | razonado | Muerto |
| `has_hours` mirando solo la primera línea | `job.py` | razonado | Muerto |
| Comprobar el duplicado antes o después de ordenar | `job.py` | razonado | Equivalente |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de `calculations` y los de dominio de `estimates`, con su `THEN` comprobado.
- Dinero (RNF-3, ADR-0012): sin `float`; solo `calculation.py` cuantiza; `work_order_amount` y
  `sum_amounts` atrapan `Inexact`; los casos frontera a mano.
- Atomicidad del agregado: `set_hours` valida antes de cambiar nada y `add_deliverable`
  construye el entregable antes de tocar los demás.
- Bloqueo (RF-40), configuración (ADR-0009), formatos de horas (RNF-10), capas (ADR-0003) y
  reglas de `CLAUDE.md`.
- La nota de E5, las notas de E1-H2 quitadas y E2-H2 CA-3.
- Privacidad: ni emails, ni IBAN, ni firmas en el diff.
