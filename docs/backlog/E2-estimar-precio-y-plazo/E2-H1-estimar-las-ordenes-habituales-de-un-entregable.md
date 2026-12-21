# E2-H1 - Estimar las órdenes habituales de un entregable

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-41, RF-14, RF-15, RF-17, RF-21, RF-35

## Historia

**Como** diseñador que acaba de añadir un entregable al encargo, \
**quiero** que traiga sus órdenes habituales y poner las horas de cada una, \
**para** que de mis horas salga el precio de ese entregable sin copiar filas ni fórmulas.

## Criterios de aceptación

**CA-1 — Un entregable nuevo trae las órdenes habituales de su tipo, sin horas** \
**DADO** que el encargo 20260031 no tiene entregables \
**CUANDO** el diseñador le añade un entregable de tipo «Perspectiva peatonal interior» \
**ENTONCES** el entregable muestra las órdenes de la 140-100 «Render - Dirección creativa» a la 140-111 «Render – Postproducción y generación de entregables», en el orden del catálogo y sin horas \
**Y** cada orden y el entregable tienen un importe de 0,00 €

**CA-2 — Las órdenes habituales son las que dice el fichero del catálogo** \
**DADO** que en el fichero del catálogo la «Perspectiva de planta con corte superior» tiene como órdenes habituales solo la 140-100 y la 140-110, y se ha reiniciado la herramienta \
**CUANDO** el diseñador añade ese tipo de entregable al encargo 20260031 \
**ENTONCES** el entregable trae solo la 140-100 y la 140-110, sin horas

**CA-3 — Con las horas sale el importe de cada orden y del entregable** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida \
**CUANDO** el diseñador escribe 0,7 horas en la 140-108 y 8 horas en la 140-110 \
**ENTONCES** la 140-108 muestra 15,40 €, la 140-110 muestra 56,00 € y el entregable, 71,40 €

**CA-4 — Las horas se pueden cambiar** \
**DADO** que la 140-110 de la «Perspectiva peatonal interior» del encargo 20260031 tiene 8 horas y el entregable importa 71,40 € \
**CUANDO** el diseñador cambia sus horas a 7 \
**ENTONCES** la 140-110 muestra 49,00 € y el entregable, 64,40 €

**CA-5 — El importe de una orden se redondea al céntimo, y el medio céntimo hacia arriba** \
**DADO** que en el fichero del catálogo la 140-100 tiene una tarifa de 22,50 €/h, y se ha reiniciado la herramienta \
**CUANDO** el diseñador escribe 0,33 horas en la 140-100 de un entregable nuevo \
**ENTONCES** la orden muestra 7,43 €

**CA-6 — El importe del entregable suma los importes ya redondeados** \
**DADO** que en el fichero del catálogo la 140-100 y la 140-102 tienen una tarifa de 22,50 €/h, y se ha reiniciado la herramienta \
**CUANDO** el diseñador escribe 0,33 horas en cada una, en un entregable nuevo \
**ENTONCES** el entregable muestra 14,86 €, y no 14,85 €

**CA-7 — El desglose del entregable se ve dentro del encargo** \
**DADO** que la «Perspectiva peatonal interior» del encargo 20260031 tiene las horas de la «Perspectiva baño 4K» del contrato 20240024 (0,5 h en la 140-100, 0,3 en la 140-102, 0,2 en la 140-103, 0,5 en la 140-104, 0,4 en la 140-105, 0,2 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111) \
**CUANDO** el diseñador mira el entregable, sin generar el PDF \
**ENTONCES** cada orden muestra su código, descripción, horas, tarifa e importe; por ejemplo, 140-110 «Render – Renderizado», 8 h, 7,00 €/h, 56,00 € \
**Y** el entregable muestra 117,60 €

**CA-8 — Solo se aceptan horas no negativas, con coma y hasta 2 decimales** \
**DADO** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas \
**CUANDO** el diseñador escribe en ella `0,333`, `-1`, `abc` o `0.5` \
**ENTONCES** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €

**CA-9 — Borrar las horas deja la orden sin horas** \
**DADO** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas \
**CUANDO** el diseñador borra sus horas o escribe 0 \
**ENTONCES** la orden muestra 0,00 € y el entregable baja 56,00 €

**CA-10 — Los importes no se escriben a mano** \
**DADO** que el encargo 20260031 tiene un entregable con horas \
**CUANDO** el diseñador intenta cambiar directamente el importe de una orden o el del entregable \
**ENTONCES** no puede: solo cambian al cambiar las horas

**CA-11 — Cada entregable tiene su propia estimación** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», sin horas \
**CUANDO** el diseñador escribe 8 horas en la 140-110 del primero \
**ENTONCES** el segundo sigue sin horas y con 0,00 €

**CA-12 — Las horas se conservan aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha escrito 8 horas en la 140-110 de un entregable del encargo 20260031 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** la 140-110 de ese entregable tiene 8 horas y 56,00 €

**CA-13 — Si no se pueden guardar las horas, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador escribe horas en una orden del encargo 20260031 \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-14 — Quitar un entregable con horas pide confirmación** \
**DADO** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110 \
**CUANDO** el diseñador lo quita y cancela la confirmación \
**ENTONCES** el entregable sigue en el encargo con sus 8 horas \
**Y** si confirma, el entregable desaparece; un entregable sin horas se quita sin preguntar
