# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- Cada `EstimateLine` lleva un `WorkOrder` con la descripción, la tarifa y el lugar que el encargo
  conserva (RF-39). Todas las líneas con el mismo código tienen la misma versión, y `Job` lo exige.
- El encargo no guarda una lista aparte de órdenes fijadas: salen de sus líneas. Por eso olvidar una
  orden que ya no está en ningún entregable, y dar la tarifa que se conserva a la que entra después, ya
  funcionan.
- `job_work_orders.rate` ya se guarda, y `SqliteJobRepository.save` reescribe las órdenes en cada
  guardado.
- `DeliverableEstimate.refresh()` borra y vuelve a pintar la fila cuya tarifa o descripción no es la del
  encargo (`EstimateLineRow.shows`). Con un campo de tarifa en la fila, eso perdería lo escrito en ella.

## Goals / Non-Goals

**Goals:**

- Que cambiar una tarifa no borre nada de lo escrito y aún sin tomar, en ninguna fila.

**Non-Goals:**

- Marcar en la página qué tarifas son pactadas, o volver a la del catálogo. Ningún criterio lo pide.
- El plazo de cambios manual (E6-H2).
- Que una ventana se ponga al día sin que el diseñador haga nada en ella.

## Decisions

### 1. La tarifa se cambia en el encargo, por código

`Job.set_rate(code, rate)` comprueba el bloqueo, valida la cantidad y sustituye, en todos los
entregables que tienen la orden, su `WorkOrder` por el mismo con la tarifa nueva. Las horas y el lugar no
cambian. Después comprueba, como `set_hours`, que el encargo se puede calcular como urgente y sin serlo;
si no, restaura las líneas de todos y da `InvalidQuantityError`. Si ningún entregable tiene la orden, da
`UnknownWorkOrderError`.

- **Alternativa:** guardar en el encargo un diccionario de tarifas pactadas por código. Sobreviviría a
  quitar la orden de todo el encargo (contra CA-5) y pediría un dato guardado nuevo.

### 2. Sin cambios de persistencia

La tarifa pactada es la tarifa de la orden que ya se guarda. No hay migración: una base de datos anterior
sigue igual, y la versión anterior de la herramienta abre la nueva.

### 3. Leer y escribir una tarifa, en el dominio

`formats.py` gana `parse_rate(text)`, con la forma de `parse_hours` pero sin admitir el campo vacío, y
`format_rate_field(rate)`, que da «22,00»: siempre 2 decimales y sin separador de miles, para que
`parse_rate` lo vuelva a leer.

### 4. `RateField`: una pieza base nueva (aprobada el 25/12/2026)

Un campo con la etiqueta «Tarifa», el sufijo «€/h», el texto a la derecha y el error debajo, en cada fila,
en la columna «Tarifa». Comparte con `HoursField` la implementación.

- **Alternativa:** dejar el texto y un botón que abra un diálogo. Más pasos (RNF-1) y un patrón más.
- **Alternativa:** una lista aparte de tarifas del encargo, una por orden. Deja claro que el cambio es de
  todo el encargo, pero los criterios piden cambiarla «en uno de sus entregables».

**Consecuencia para el teclado:** de unas horas a las de la orden siguiente pasan a ser tres Tab (tarifa,
«Quitar», horas) en lugar de dos.

**Texto aprobado para la guía** (escrito en E6-H1.T2): en §4, `RateField` («Tarifa
con coma decimal y hasta 2 decimales, en €/h»; estados: con tarifa, no válida, solo lectura) y, en §5:

> - **Tarifa de una orden.** Cada fila la tiene en un campo, con dos decimales. Es del encargo, no del
>   entregable: al salir del campo cambia en todas las filas de esa orden. Vacía no vale.

Y en «Tablas»: «con el teclado, de unas horas a las de la orden siguiente hay tres Tab».

### 5. La fila se pone al día campo a campo

`EstimateLineRow` recuerda el último texto tomado de cada campo por separado. `shows` pasa a mirar solo la
descripción. Al ponerse al día, cada campo toma el valor del encargo salvo que en esta página tenga algo
sin tomar, y el importe sale siempre del encargo. Al tomar una tarifa se llama a `on_job_changed`, que ya
pone al día todos los entregables. Un campo sin tocar no escribe nada (ADR-0016).

La tarifa que la fila da por conocida es siempre la del encargo, aunque el campo conserve lo escrito: se
puede pactar en otra fila, y lo que se escriba después se compara con ella (E6-H1.T2, AR-1).

### 6. Una tarifa no válida se apunta como corrección

Cada campo de tarifa se apunta en `PageFields` con su `Correction`, «la tarifa de la orden 140-100 del
entregable 1 …», sin `replaces`, y colocada detrás de las horas de su fila.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

No sale ningún ADR: no cambia el formato guardado ni entra una dependencia; la 1 aplica ADR-0012 y
ADR-0014, y la 4 es un patrón de interfaz, que va a la guía.

## Risks / Trade-offs

- [Volver a pintar una fila perdería las horas a medio escribir] → Decisión 5, con su scenario.
- [Una ventana atrasada muestra la tarifa anterior hasta que en ella se cambian o repasan las horas, las
  órdenes o los entregables, o se sale de un campo de tarifa] → No puede devolverla. Al ponerse al día lo
  hace en todos los entregables, para que una orden no muestre dos tarifas.
- [La columna del campo estrecha la descripción a 1366 × 768] → Los tests de `tests/browser` de
  desplazamiento horizontal, con un error a la vista.
- [E4-H3 toca `job.py`, la guía y el catálogo] → Traer `main` antes de cada ticket y resolver los
  conflictos.
