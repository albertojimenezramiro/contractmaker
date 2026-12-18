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
