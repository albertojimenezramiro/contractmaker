# E2 · Estimar el precio y el plazo de cada entregable

**Resultado:** las horas de cada orden de trabajo se convierten en importes, totales y
plazos, sin escribir nada calculado a mano.
**Jobs:** JTBD-3
**Depende de:** E1
**Terminada cuando:** al añadir un entregable, trae sus órdenes habituales; el diseñador
pone horas, quita una orden y añade otra de otra categoría, y el desglose muestra
importes, subtotal, IVA, total, pagos, plazo de realización y plazo de cambios, que
cuadran con el contrato 20240024. (recorrido: estimo cada entregable por órdenes de
trabajo; reviso el desglose y los totales)

| Origen | Elementos |
|---|---|
| Alcance | Órdenes habituales al añadir un entregable (Must); Estimar cada entregable por órdenes de trabajo (Must); Cálculos automáticos (Must); Ver el desglose de la estimación (Must) |
| RF | RF-14, RF-15, RF-17, RF-18, RF-19, RF-21, RF-35, RF-41, RF-42 |
| RNF | RNF-3; RNF-5 (recalcular) |

## Pendiente de E1-H2

- `format_amount` no tiene decidido qué hacer con un -0, que escribe como «-0,00 €», ni
  con un importe no finito o demasiado grande, que lanza `InvalidOperation` y no
  `ValueError`. En E1-H2 no se puede llegar a ninguno de los dos, porque el único total
  es 0,00 €. Al calcular importes con entregables, decidirlo y recogerlo en la spec de
  `calculations` (revisión adversarial de E1-H2.T1).
- `job_total(job)` está en `calculation.py` porque el diseño de E1-H2 (decisión 1)
  descartó `Job.total` al entender que ADR-0012 quiere esa regla en el módulo de cálculo.
  ADR-0012 solo dice que nadie más redondea, y el criterio «Clases y funciones» de
  `CLAUDE.md` pide que las entidades hagan cumplir sus reglas. Al añadir los
  entregables, decidir en el diseño de E2 si el importe de cada entregable y el total
  del encargo los dan sus objetos (`deliverable.amount()`, `job.total()`), delegando el
  redondeo en `calculation.py`, sin tomar aquella decisión de E1-H2 como precedente.

## Pendiente de E1-H4

- Los entregables que se añaden en E1 no llevan órdenes habituales, porque las órdenes de
  un encargo llegan con E2. Al hacer que un entregable nuevo las traiga (RF-41), decidir
  qué pasa con los que ya estaban en un encargo: si se les añaden las de su tipo, que
  puede haber cambiado o no estar ya en el catálogo, o si se quedan sin órdenes y el
  diseñador las añade o vuelve a añadir el entregable.
- SQLite no aplica las claves foráneas, porque `PRAGMA foreign_keys` no está activado: la
  referencia de `deliverables` a `jobs` es solo informativa. Las horas apuntarán al `id` de
  su entregable, que cambia en cada guardado y se reutiliza: unas horas que no se borraran
  antes podrían quedar en otro entregable, sin ningún error. Al diseñar cómo se guardan,
  decidir si se activa la comprobación (AR-2 de la revisión adversarial de E1-H4.T2).

## Pendiente de los criterios de E2

- Las horas de una orden no tienen máximo: el PRD no lo fija y se decidió no inventar
  una cifra al escribir los criterios de E2-H1. Por eso ningún criterio lo prueba.
- Con el mismo encargo abierto en dos ventanas, las horas y las órdenes siguen la regla
  de RNF-7 y de la guía de interfaz: un cambio confirmado solo sustituye el dato que
  cambia, y si las dos cambian el mismo, vale el último. Ningún criterio de E2 lo prueba,
  como en E1-H4 y E1-H5: que los tickets lo lleven en su nota de riesgo, con un test de
  dos ventanas (E1-H3, CA-11).

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E2-H1 · Estimar las órdenes habituales de un entregable](E2-H1-estimar-las-ordenes-habituales-de-un-entregable.md) | E1-H4 |
| 2 | [E2-H2 · Ajustar las órdenes de un entregable](E2-H2-ajustar-las-ordenes-de-un-entregable.md) | E2-H1 |
| 3 | [E2-H3 · Conocer el precio del encargo](E2-H3-conocer-el-precio-del-encargo.md) | E2-H2 |
| 4 | [E2-H4 · Conocer los plazos del encargo](E2-H4-conocer-los-plazos-del-encargo.md) | E2-H2 |
