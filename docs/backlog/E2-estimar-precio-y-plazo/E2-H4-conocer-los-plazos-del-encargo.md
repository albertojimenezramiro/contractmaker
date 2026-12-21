# E2-H4 - Conocer los plazos del encargo

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-18, RF-19, RF-21, RF-35 \
**Pendiente de incorporar al PRD**: H-55

## Historia

**Como** diseñador que ha terminado de estimar los entregables, \
**quiero** ver el total de horas del encargo y los plazos de realización y de cambios que salen de ellas, \
**para** comprometer con el cliente un plazo que cubra el trabajo real.

## Criterios de aceptación

**CA-1 — Los plazos cuadran con el contrato 20240024** \
**DADO** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario, la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K» \
**CUANDO** el diseñador mira el encargo, sin generar el PDF \
**ENTONCES** ve un total de 33,2 horas, un plazo de realización de 5 días laborables y un plazo de cambios de 10 días laborables

**CA-2 — Los plazos cuadran con el contrato 20230023** \
**DADO** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV, y la «Perspectiva 1080 – detalle mueble de tv», con el aparador \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un total de 26,85 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

**CA-3 — El plazo de realización redondea hacia arriba, y el de cambios es el doble** \
**DADO** que el único entregable de un encargo tiene horas solo en la 140-110 \
**CUANDO** el diseñador le pone 8, 8,01 o 32 horas \
**ENTONCES** ve un plazo de realización de 1 día laborable, 2 o 4 días laborables, y un plazo de cambios de 2, 4 u 8 días laborables, respectivamente

**CA-4 — Un encargo sin horas tiene los plazos a cero** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un total de 0 horas, un plazo de realización de 0 días laborables y un plazo de cambios de 0 días laborables

**CA-5 — Las horas de una orden a 0 €/h cuentan para el plazo** \
**DADO** que el único entregable de un encargo no tiene horas \
**CUANDO** el diseñador escribe 1 hora en la 140-107 «Render – Adquisición de mapas o texturas», a 0,00 €/h \
**ENTONCES** el importe del encargo sigue en 0,00 €, el total pasa a 1 hora y el plazo de realización, a 1 día laborable

**CA-6 — Al quitar una orden, el total de horas baja** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la 140-109, con 0,2 horas, de la «Perspectiva baño 4K» \
**ENTONCES** ve un total de 33 horas y sigue con 5 días laborables de realización

**CA-7 — Al cambiar unas horas, los plazos se recalculan solos** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas \
**ENTONCES** ve, sin hacer nada más, un total de 32 horas, 4 días laborables de realización y 8 de cambios

**CA-8 — El total de horas y el plazo de realización no se escriben a mano** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador intenta cambiar directamente el total de horas o el plazo de realización \
**ENTONCES** no puede: solo cambian a través de las horas de las órdenes

**CA-9 — Los plazos se actualizan en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador cambia las horas de una orden \
**ENTONCES** ve el total de horas y los plazos actualizados en 1 segundo o menos
