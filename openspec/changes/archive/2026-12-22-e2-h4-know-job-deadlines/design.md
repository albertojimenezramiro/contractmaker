# Design

## Context

El motivo está en `proposal.md`. Lo que dejan E2-H1, E2-H2 y E2-H3 (este último, según su
`design.md`, aún sin implementar) y condiciona el enfoque:

- `calculation.py` es el único sitio que redondea (ADR-0012). ADR-0012 ya fija la fórmula
  del plazo: `(horas / 8).to_integral_value(ROUND_CEILING)`; una cantidad con 2 decimales
  entre 8 da siempre un decimal exacto.
- Las horas de cada `EstimateLine` ya están validadas (no negativas, 2 decimales como
  mucho) y se guardan; los plazos no se guardan (ADR-0014).
- E2-H3 (decisión 1) hace que el encargo dé sus importes con métodos (`subtotal()`,
  `vat()`, `total()`…) que se calculan cada vez que se piden, con las reglas que redondean
  en `calculation.py`.
- E2-H3 (decisión 2) pone en la página, detrás de la documentación requerida, el bloque
  `JobAmounts`, con el título «Importes del encargo» y una rejilla de etiqueta e importe.
- E2-H3 (decisión 3) da a `JobSaver` un `on_save(callback)` al que llama después de cada
  `save()`, vaya bien o mal, y deja la regla «lo que la página calcula se pone al día cuando
  la página guarda», pensada también para los plazos.
- E2-H3 (decisión 4) monta en `tests/` los encargos de los contratos 20240024 y 20230023
  con todas sus horas, para el dominio y la interfaz.
- `format_hours` escribe unas horas como «0,7» y nada para 0, porque es el texto del campo
  de horas; no sirve para un total que tiene que decir «0 horas».
- «Total de horas» no está en el glosario. Los plazos sí: `turnaround_days` y
  `revision_days`.

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E2-H4 tenga su scenario y su test (tabla al final).
- Que los plazos se pongan al día por el mismo aviso que el precio, sin un segundo camino.

**Non-Goals:**

- El plazo de cambios a 0 de un encargo urgente y el plazo de realización manual (RF-19,
  RF-38): llegan con E4. Las reglas quedan de forma que la urgencia se decida en el encargo
  sin cambiar las de esta historia.
- El plazo de cambios manual (RF-20): llega con E6.
- Que una pestaña muestre al momento lo que se cambia en otra, como con el precio de
  E2-H3.

## Decisions

### 1. El encargo da su total de horas y sus plazos; `calculation.py` tiene las reglas

Con el mismo criterio que la decisión 1 de E2-H3:

- `calculation.py` gana dos reglas puras: `turnaround_days(total_hours) -> int`, el total
  entre 8 redondeado hacia arriba con `ROUND_CEILING` (ADR-0012), y
  `revision_days(turnaround_days) -> int`, el doble. Los plazos son días enteros: un `int`,
  no un `Decimal`.
- `Job` gana `total_hours()` (la suma de las horas de todas las líneas de todos sus
  entregables, sin redondear: horas de 2 decimales suman siempre exacto),
  `turnaround_days()` y `revision_days()`, que llaman a esas reglas. Los nombres de los
  plazos son los de «En código» del glosario.
- `total_hours` es un término nuevo en el código: entra en el glosario como «Total de
  horas», con la aprobación del usuario, en la tarea 1.1 (RF-18 y RF-21 ya lo usan).

Cada método vuelve a calcular lo que necesita, como los importes: no hay nada que guardar ni
que se quede antiguo (ADR-0014). En E4, `revision_days()` del encargo devolverá 0 si es
urgente y `turnaround_days()` el valor acordado; las reglas de `calculation.py` no cambian.

- **Alternativa:** sumar las horas con `Deliverable.hours()` y que el encargo sume las de
  los entregables. Es otro término nuevo y ningún criterio ni RF pide las horas de un
  entregable.
- **Alternativa:** que el total de horas sume solo las órdenes con importe. Pierde las de
  0 €/h, y CA-5 dice que cuentan.

### 2. `JobDeadlines`: un bloque propio, junto al del precio

Un componente del dominio en `contractmaker/ui/job_deadlines.py`, en la página del encargo
justo detrás de `JobAmounts`, con el título «Plazos del encargo» y la misma rejilla de dos
columnas, con la etiqueta a la izquierda y el valor alineado a la derecha con las clases de
`Amount` (`AMOUNT_CLASSES`, como la tarifa de una orden):

| Etiqueta | Valor |
|---|---|
| Total de horas | «33,2 horas» |
| Plazo de realización | «5 días laborables» |
| Plazo de cambios | «10 días laborables» |

Todo son etiquetas: no hay ningún campo (RF-35). Su método `refresh()` vuelve a pedir los
tres valores al encargo y cambia el texto de sus etiquetas, sin volver a pintar el bloque.

El texto lo da el dominio, en `formats.py`, como el de los importes (guía, §4,
«Formatos»): `format_total_hours(hours)` («1 hora», «33,2 horas», «0 horas») y
`format_working_days(days)` («1 día laborable», «5 días laborables», «0 días
laborables»). También los usará el PDF de E3.

- **Alternativa:** tres filas más en `JobAmounts`, como dice la entrega del ticket («el
  bloque del precio, donde van los plazos»). Cabe, pero `JobAmounts` dejaría de ser solo
  importes, su nombre y su título («Importes del encargo») ya no dirían lo que tiene, y
  cada historia que toque los plazos (E4, E6) tocaría el componente del precio. Un bloque
  propio, en el mismo sitio de la página, entrega lo mismo al diseñador.
- **Alternativa:** reutilizar `format_hours`. Escribe nada para 0 horas y no lleva la
  unidad: es el formato del campo, y cambiarlo rompería lo que lee `parse_hours`.

### 3. Los plazos se ponen al día con el aviso de E2-H3

`JobPage` apunta también `JobDeadlines.refresh` con `JobSaver.on_save`, igual que
`JobAmounts.refresh`. Así los plazos siguen la regla que deja E2-H3 en la guía («lo que la
página calcula se pone al día cuando la página guarda»), sin tocar `JobSaver` ni ningún
componente que cambia las horas. No hay regla nueva.

### 4. Datos de prueba

Los tests de dominio y de interfaz usan la función de ayuda de E2-H3 (decisión 4) que monta
los encargos de los contratos 20240024 y 20230023; esta historia comprueba con ella el
total de horas de cada uno (33,2 y 26,85) y no copia ninguna hora.

### 5. Catálogo de estados

- `JobDeadlines`: «sin horas» (0 horas y 0 días laborables) y «con horas» (los del contrato
  20240024).
- `JobPage`: «con datos» pasa a mostrar también el bloque de los plazos.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- La 1 es del dominio, sigue la fórmula de ADR-0012 y se deshace sin tocar datos guardados:
  los plazos no se guardan (ADR-0014). El término nuevo va al glosario, no a un ADR.
- La 2 sigue las piezas, la tipografía y el orden de la guía; `JobDeadlines` entra en la
  tabla de componentes del dominio (C-UI-5). No fija ninguna regla para otras historias.
- La 3 aplica la regla de E2-H3; no hay ninguna nueva.
- No hay dependencias nuevas ni cambios en datos guardados. Ninguna decisión pide un ADR.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Los plazos cuadran con el contrato 20240024» (`estimates`); «Total de horas del contrato 20240024», «Plazo de realización del contrato 20240024» y «Plazo de cambios del contrato 20240024» (`calculations`) | interfaz; dominio | E2-H4.T2 |
| CA-2 | «Los plazos cuadran con el contrato 20230023» (`estimates`); «Total de horas del contrato 20230023» y «Plazo de realización del contrato 20230023» (`calculations`) | interfaz; dominio | E2-H4.T2 |
| CA-3 | «El plazo de realización redondea hacia arriba, y el de cambios es el doble» (`estimates`); «Unas horas justas dan días enteros, y una centésima más da otro día» (`calculations`) | interfaz; dominio | E2-H4.T3 |
| CA-4 | «Un encargo sin horas tiene los plazos a cero» (`estimates`); «Total de horas de un encargo sin horas», «Plazo de realización de un encargo sin horas» y «Plazo de cambios de un encargo sin horas» (`calculations`) | interfaz; dominio | E2-H4.T2 |
| CA-5 | «Las horas de una orden a 0 €/h cuentan para el plazo» (`estimates`); «Las horas de una orden a 0 €/h cuentan» (`calculations`) | interfaz; dominio | E2-H4.T3 |
| CA-6 | «Al quitar una orden, el total de horas baja» (`estimates`) | interfaz; dominio | E2-H4.T3 |
| CA-7 | «Al cambiar unas horas, los plazos se recalculan solos» (`estimates`) | interfaz; dominio | E2-H4.T3 |
| CA-8 | «El total de horas y los plazos solo se leen» (`estimates`) | interfaz | E2-H4.T2 |
| CA-9 | «Los plazos se actualizan en 1 segundo o menos en un encargo grande» (`estimates`) | interfaz, que se pone al día; el tiempo, a mano, en `docs/prd/mediciones-rnf.md` | E2-H4.T3 |

Sin criterio propio, para que no se olvide ningún cambio que mueve horas: «Al quitar un
entregable, los plazos se recalculan solos» y, de la nota de riesgo de E2-H4.T3, «Los plazos
recalculados incluyen lo confirmado en otra pestaña» (`estimates`, interfaz con dos
pestañas).

## Risks / Trade-offs

- [Un error de redondeo no salta, solo da un día distinto] → Los casos 33,2, 26,85, 8,
  8,01, 32 y 0 en los tests del dominio, con `ROUND_CEILING` y no `ROUND_HALF_UP` (33,2
  daría 4) ni truncando (8,01 daría 1).
- [El total de horas pierde las órdenes a 0 €/h] → Scenario propio en `calculations` y en
  `estimates` (CA-5).
- [Si `JobDeadlines.refresh` no se apunta, los plazos se quedan antiguos sin ningún error]
  → Un test de interfaz por cada cambio que mueve horas (unas horas, quitar una orden,
  quitar un entregable), que comprueba los plazos sin volver a cargar la página.
- [Poner al día los plazos vuelve a pintar algo y se pierde lo que se escribía en otro
  campo] → `refresh()` solo cambia el texto de sus etiquetas; el test de E2-H3 que escribe
  sin salir del campo y quita un entregable comprueba también los plazos.
- [Tres filas más bajo el precio dan desplazamiento a 1366 × 768] → Se añade al test de
  `tests/browser` sin desplazamiento horizontal (C-UI-3); el vertical es el de cualquier
  página larga.
- [El diseño de E2-H3 cambia al implementarse (el bloque, `refresh()`, `on_save`)] → Antes
  de empezar E2-H4.T2 se trae el código de E2-H3 con un merge y, si algo de este diseño ya
  no encaja, se actualiza el cambio con `/openspec-update-change`.

## Migration Plan

No hay migración de datos: las horas ya se guardan y los plazos no se guardan. Al abrir un
encargo ya guardado, sus plazos salen de las horas que tiene.
