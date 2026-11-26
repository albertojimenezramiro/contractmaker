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
