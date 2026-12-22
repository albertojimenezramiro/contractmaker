# Design

## Context

El motivo está en `proposal.md`. Lo que dejaron E2-H1 y E2-H2 y condiciona el enfoque:

- `Deliverable.amount()` suma los importes de sus `EstimateLine` con `sum_amounts`, sin
  volver a redondear. El redondeo está solo en `calculation.py` (ADR-0012), que importa
  `Job` solo para las anotaciones.
- `calculation.job_total(job)` devuelve siempre 0,00 €, y `JobList` lo pinta en la columna
  «Importe total». La decisión 4 de E2-H1 dejó a esta historia decidir «si el total pasa
  a ser `job.total()`», con el mismo criterio que el importe del entregable: cada objeto
  da su importe y solo `calculation.py` redondea.
- `calculation.py` ya tiene `VAT_RATE`, `RUSH_SURCHARGE_RATE` y `DEPOSIT_RATE`, sin usar.
- En la página, todo cambio confirmado acaba en `JobSaver.save()`: la salida del campo de
  horas (`EstimateLineRow._take`), quitar un entregable (`DeliverableList._remove`), los
  datos del encargo, la nota, la documentación y, con E2-H2, añadir y quitar una orden
  (decisiones 1 y 5 de su diseño). Si el guardado falla, el cambio se queda en el encargo
  y `JobSaver` muestra el aviso (RNF-7).
- `Amount.set_value()` cambia el texto de un importe sin volver a pintarlo (E2-H1,
  decisión 8). `DeliverableEstimate` ya lo usa para el importe del entregable.
- `OpenJobs` da a todas las pestañas la misma instancia de cada encargo (`job-storage`,
  «Una sola instancia de cada encargo»): lo que una pestaña calcula ya incluye lo que
  confirmó la otra.
- Las horas de los contratos 20240024 y 20230023 están en
  `docs/flujo actual/ejemplos/presupuestos/`, y el CA-1 de E2-H2 ya copia las de la
  «Perspectiva frontal desde la puerta 4K».

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E2-H3 tenga su scenario y su test (tabla al final).
- Que ningún cambio que mueve un importe pueda olvidarse de poner al día el precio: un solo
  punto de aviso, y no uno por componente.
- Que el aviso sirva tal cual a E2-H4 para el total de horas y los plazos.

**Non-Goals:**

- El recargo por urgencia (RF-37): llega con E4. Las reglas quedan de forma que el recargo
  se sume al subtotal antes del IVA sin cambiar las de esta historia.
- Que una pestaña muestre al momento lo que se cambia en otra: cada pestaña pone al día su
  precio con sus propios cambios y al salir de un campo, como el resto de la página (RNF-7 y ADR-0016 no lo
  piden).
- Un precio distinto con «PDF generado»: la página en solo lectura llega con E3 y E5.

## Decisions

### 1. El encargo da sus importes; `calculation.py` tiene las reglas que redondean

Resuelve la pregunta que E2-H1 (decisión 4) dejó a esta historia, con el mismo criterio:

- `calculation.py` gana dos reglas puras: `vat(base)`, el 21 % redondeado al céntimo, y
  `deposit(total)`, el 50 % redondeado al céntimo. Las dos usan `_fit_to_cent`, como
  `work_order_amount`, para que un importe que no cabe dé `InvalidQuantityError` y no
  `InvalidOperation`. Sale `job_total`.
- `Job` gana `subtotal()` (la suma de `deliverable.amount()` con `sum_amounts`), `vat()`,
  `total()` (subtotal más IVA con `sum_amounts`, que no vuelve a redondear),
  `deposit()` y `final_payment()` (`total() - deposit()`, que es exacto y no se redondea).
  Los nombres son los de «En código» del glosario (`subtotal`, `vat`, `total`, `deposit`,
  `final_payment`): no entra ningún término nuevo.
- `JobList` pinta `job.total()`.

Para que la lista de encargos y el bloque del precio se puedan pintar siempre, `Job.set_hours`
rechaza con `InvalidQuantityError`, sin cambiar nada, unas horas con las que el subtotal, el
IVA, el total o los pagos del encargo no se podrían calcular, además de las que no caben en
la orden o en el entregable. Sin esa comprobación, un encargo guardado con esas horas dejaría
la lista sin abrir, también tras reiniciar (hallazgo AR-1 de la revisión adversarial de
E2-H3.T1). El campo ya muestra ese error con el aviso de las horas demasiado grandes.

Cada método vuelve a calcular lo que necesita: con 120 líneas son microsegundos, y así no
hay nada que guardar ni que se quede antiguo (ADR-0014). En E4, `vat()` y `total()`
sumarán `rush_surcharge()` al subtotal; nada de lo de esta historia tendrá que cambiar de
sitio.

- **Alternativa:** dejar `job_total(job)` y añadir `job_vat(job)`, `job_deposit(job)`…
  en `calculation.py`. Es lo que E2-H1 pidió no tomar como precedente: el encargo dejaría
  de dar sus propios importes, mientras el entregable sí los da.
- **Alternativa:** un objeto de valor `JobAmounts` con los cinco importes, que el encargo
  devuelve de una vez. Calcula una sola vez, pero mete un término que no está en el
  glosario, y la lista solo necesita el total.

### 2. `JobAmounts`: el bloque del precio en la página

Un componente del dominio en `contractmaker/ui/job_amounts.py`, en la página del encargo
detrás de la documentación requerida, en el orden de la guía de interfaz (§2: «Sus datos,
entregables, documentación, desglose y totales»). Es una rejilla de dos columnas, con la
etiqueta a la izquierda y el importe con la pieza `Amount` a la derecha:

| Etiqueta | Importe |
|---|---|
| Subtotal | `job.subtotal()` |
| IVA (21 %) | `job.vat()` |
| Total | `job.total()`, en negrita (guía, §3) |
| Anticipo (50 %) | `job.deposit()` |
| Último pago | `job.final_payment()` |

Encima, el título «Importes del encargo», como «Entregables». Todo son etiquetas: no hay
ningún campo (RF-35). Su método `refresh()` vuelve a pedir los cinco importes al encargo y
los pone con `Amount.set_value()`, sin volver a pintar el bloque.

Estados en el catálogo: «sin horas» (todo a 0,00 €) y «con importes» (los del contrato
20240024).

- **Alternativa:** ponerlo detrás de los entregables, antes de la documentación. Queda más
  cerca de lo que suma, pero rompe el orden de la guía; si al recorrerlo a mano se lee mal,
  es una pregunta para la guía, no para este ticket.

### 3. El precio se pone al día cuando la página guarda

`JobSaver` gana `on_save(callback)`, que apunta una función a la que llama después de
cada `save()`, vaya bien o mal el guardado: el cambio ya está en el encargo aunque no se
haya podido escribir en disco, y el precio tiene que mostrarlo, como lo muestra el importe
de la orden. `retry()` llama siempre, guarde o no: al salir de un campo sin cambios, la
página puede repintar lo confirmado en otra pestaña, y el precio tiene que cuadrar con
ello. `JobPage` apunta `JobAmounts.refresh`.

Así, cualquier cambio confirmado pone al día el precio, venga de donde venga, incluidos
los de E2-H2 y los que lleguen después, sin que cada componente tenga que acordarse. Un
cambio que no mueve importes (la nota, el cliente) también llama: `refresh()` vuelve a
poner los mismos textos, y no cuesta nada que se note.

- **Alternativa:** un `on_change` que `JobPage` pase a `DeliverableList`, y esta a cada
  `DeliverableEstimate` y a cada `EstimateLineRow`. Es más explícito, pero son tres sitios
  hoy y más con cada historia, y olvidar uno deja el precio antiguo sin ningún error: es
  justo la nota de riesgo de E2-H3.T3.
- **Alternativa:** que `JobAmounts` se ponga al día con un temporizador. Gasta trabajo sin
  cambios y deja ver un precio antiguo durante un instante.

Esta decisión fija una regla que seguirán E2-H4 (plazos), E4 (urgencia) y E6: «lo que la
página calcula se pone al día cuando la página guarda». Como es un patrón de interfaz, va
a la guía (§5, «Editar») con la aprobación del usuario, en E2-H3.T3.

### 4. Datos de prueba de los contratos de referencia

Los encargos de los contratos 20240024 y 20230023, con todas sus horas copiadas de
`docs/flujo actual/ejemplos/presupuestos/`, se montan con una sola función de ayuda en
`tests/`, que usan los tests del dominio y los de la interfaz. Así una errata en una hora
sale en todos a la vez y no deja pasar un test por el dato (nota de riesgo de E2-H3.T2).

### 5. Catálogo de estados

- `JobAmounts`: «sin horas» y «con importes».
- `JobPage`: «con datos» pasa a mostrar también el bloque del precio.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- La 1 es del dominio y se deshace sin tocar datos guardados: los importes no se guardan
  (ADR-0014). Sigue ADR-0012 (solo `calculation.py` redondea) y la decisión 4 de E2-H1.
- La 2 sigue el orden de la página y las piezas de la guía; `JobAmounts` entra en la tabla
  de componentes del dominio de la guía (C-UI-5).
- La 3 fija una regla para las historias siguientes: no contradice ningún ADR ni resuelve
  ninguna decisión del mapa, y como es de interfaz va a la guía con la aprobación del
  usuario, no a un ADR.
- No hay dependencias nuevas ni cambios en datos guardados.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «El precio del encargo cuadra con el contrato 20240024» (`estimates`); «Importe total del contrato 20240024», «Subtotal del contrato 20240024», «IVA del contrato 20240024» y «Pagos del contrato 20240024» (`calculations`) | interfaz; dominio | E2-H3.T2 |
| CA-2 | «El precio del encargo cuadra con el contrato 20230023» (`estimates`); «IVA del contrato 20230023» (`calculations`) | interfaz; dominio | E2-H3.T2 |
| CA-3 | «El IVA y el anticipo se redondean con el medio céntimo hacia arriba» (`estimates`); «IVA con el medio céntimo», «Importe total con el IVA redondeado hacia arriba» y «Un total con céntimo impar» (`calculations`) | interfaz; dominio | E2-H3.T2 |
| CA-4 | «Al quitar un entregable, el precio se recalcula solo» (`estimates`) | interfaz; dominio | E2-H3.T3 |
| CA-5 | «Al cambiar unas horas, el precio se recalcula solo» (`estimates`) | interfaz; dominio | E2-H3.T3 |
| CA-6 | «Un encargo sin horas tiene todos los importes a cero» (`estimates`); «Subtotal de un encargo sin horas» y «Pagos de un encargo sin horas» (`calculations`) | interfaz; dominio | E2-H3.T2 |
| CA-7 | «La lista muestra el total calculado del encargo» (`jobs`) | interfaz | E2-H3.T2 |
| CA-8 | «Los importes del encargo solo se leen» (`estimates`) | interfaz | E2-H3.T2 |
| CA-9 | «El precio se actualiza en 1 segundo o menos en un encargo grande» (`estimates`) | interfaz, que se pone al día; el tiempo, a mano, en `docs/prd/mediciones-rnf.md` | E2-H3.T3 |
| CA-10 | «Al quitar una orden con horas, el precio se recalcula solo» (`estimates`) | interfaz; dominio | E2-H3.T3 |

Sin criterio propio, de la nota de riesgo de E2-H3.T3: «El precio recalculado incluye lo
confirmado en otra pestaña» (`estimates`, interfaz con dos pestañas).

Sin criterio propio, de lo que trajo E2-H2 (una pestaña repinta sus órdenes al salir de un
campo sin tocarlo): «Al salir de un campo sin tocarlo, el precio incluye lo confirmado en
otra pestaña» (`estimates`, interfaz con dos pestañas, E2-H3.T3).

Sin criterio propio, del hallazgo AR-1 de E2-H3.T1: «Unas horas cuyo total del encargo no se
puede calcular no cambian la orden» y «Unas horas con las que dos entregables no caben
juntos no cambian la orden» (`estimates`; dominio e interfaz, E2-H3.T1).

## Risks / Trade-offs

- [Un error de redondeo solo cambia un céntimo, y no salta] → Los casos de 21,525 →
  21,53, 62,015 → 62,02 / 62,01 y 77,784 → 77,78 en los tests del dominio, y que los dos
  pagos sumen siempre el total.
- [Una errata en las horas de los contratos de referencia hace fallar o pasar un test por
  el dato] → Una sola fuente de datos de prueba (decisión 4), comprobada contra los
  importes de los entregables que dan los criterios (159,40 €, 117,60 €, 93,40 €, 373,50 €
  y 82,20 €).
- [Un cambio de la página que no pasa por `JobSaver.save()` dejaría el precio antiguo] →
  La regla va a la guía, y E2-H3.T3 tiene un test por cada uno de los tres cambios del
  criterio, que comprueba el precio sin volver a cargar la página.
- [Poner al día el precio vuelve a pintar algo y se pierde lo que se escribía en otro
  campo] → `refresh()` solo usa `Amount.set_value()`; un test escribe horas en una orden y,
  sin salir del campo, quita otra orden o un entregable, y comprueba que lo escrito sigue.
- [Con dos pestañas, una muestra un precio antiguo hasta su siguiente cambio] → Es la
  regla de RNF-7 para toda la página; el scenario de dos pestañas comprueba que, al poner
  al día, el precio incluye lo que confirmó la otra.
- [La lista calcula el total de cada encargo con todas sus órdenes] → Se vuelve a medir
  RNF-6 con 500 encargos de 10 entregables con 12 órdenes y horas, como pide
  `docs/prd/mediciones-rnf.md`, y se anota.
- [Poner al día el precio tarda con 10 entregables de 12 órdenes] → Se mide RNF-5 desde que
  se sale del campo de horas hasta que se ve el total nuevo, y se anota.

- [Con dos pestañas, al salir sin cambios de un campo que no es de horas de un entregable
  cambiado en la otra, como «Cliente», el precio se pone al día y los entregables de arriba
  no, así que el subtotal no cuadra con ellos (hallazgo AR-1 de la revisión adversarial de
  E2-H3.T3)] → Se acepta: se corrige al recargar o al tocar el entregable, y ADR-0016 ya
  admite que otra pestaña muestre datos antiguos. Repintar los entregables en cada guardado
  tocaría lo que se está escribiendo.

## Migration Plan

No hay migración de datos: los importes no se guardan. Al abrir un encargo ya guardado,
su precio sale de las horas que tiene, y la lista deja de mostrar 0,00 € en los encargos
con horas.
