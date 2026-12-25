# E6 · Ajustar lo negociado con el cliente

**Resultado:** la tarifa de una orden y el plazo de cambios se adaptan a lo negociado en
un encargo.
**Jobs:** JTBD-3, JTBD-4
**Depende de:** E4
**Terminada cuando:** el diseñador baja la tarifa de una orden en un encargo y todos sus
entregables se recalculan sin que cambie otro encargo; pone el plazo de cambios a 7
días, al marcar urgente pasa a 0 y al desmarcarlo vuelve a 7. (recorrido: estimo cada
entregable; reviso el desglose y los totales; lo corrijo)

| Origen | Elementos |
|---|---|
| Alcance | Cambiar la tarifa de una orden en un encargo (Should); Ajustar a mano el plazo de cambios (Should) |
| RF | RF-16, RF-20 |
| RNF | — |

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E6-H1 · Ajustar la tarifa a lo negociado](E6-H1-ajustar-la-tarifa-a-lo-negociado.md) | E2-H2, E5-H1 |
| 2 | [E6-H2 · Acordar el plazo de cambios](E6-H2-acordar-el-plazo-de-cambios.md) | E2-H4, E4-H1, E4-H3 |
