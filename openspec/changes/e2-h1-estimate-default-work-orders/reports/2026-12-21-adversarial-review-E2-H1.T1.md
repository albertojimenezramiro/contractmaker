# Revisión adversarial · E2-H1.T1

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major y una duda).
**Estado tras resolverlos:** AR-1 corregido y AR-2 decidido por el usuario; los dos cerrados.
**Rango revisado:** `12a0058..037a987`, los siete commits con el ámbito `E2-H1.T1` hasta la
tarea 1.7. Las correcciones (commits `12ea8a0`, `56373f1` y `5f18d3a`) no han pasado por una
segunda revisión adversarial.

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
