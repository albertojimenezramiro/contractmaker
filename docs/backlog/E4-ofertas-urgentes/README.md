# E4 · Preparar ofertas urgentes

**Resultado:** un encargo urgente lleva su recargo, su cláusula y un plazo acordado, y
uno no urgente no lleva nada de eso.
**Jobs:** JTBD-2, JTBD-3
**Depende de:** E3
**Terminada cuando:** al marcar urgente un encargo, el total incluye el recargo del 50 %,
el plazo de cambios pasa a 0, el diseñador fija a mano el plazo de realización y el PDF
lleva la cláusula de urgencias; al desmarcarlo, el recargo y la cláusula desaparecen.
(recorrido: marco si es urgente)

| Origen | Elementos |
|---|---|
| Alcance | Marcar el encargo como urgente (Must); Ajustar a mano el plazo de realización de un encargo urgente (Must) |
| RF | RF-13, RF-27, RF-37, RF-38 |
| RNF | — |

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E4-H1 · Poner precio a un encargo urgente](E4-H1-poner-precio-a-un-encargo-urgente.md) | E3-H3, E5-H1 |
| 2 | [E4-H2 · Enviar un contrato con las condiciones de urgencia](E4-H2-enviar-un-contrato-con-las-condiciones-de-urgencia.md) | E4-H1 |
| 3 | [E4-H3 · Acordar el plazo de un encargo urgente](E4-H3-acordar-el-plazo-de-un-encargo-urgente.md) | E4-H1 |

**Hasta E4-H2.** El contrato de un encargo urgente sale con los importes del recargo, pero
sin su línea, con un plazo de cambios de 0 días laborables y sin la cláusula «Urgencias».
No se envían contratos urgentes reales hasta entonces.
