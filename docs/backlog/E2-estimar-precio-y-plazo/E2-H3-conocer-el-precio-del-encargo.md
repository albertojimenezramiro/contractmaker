# E2-H3 - Conocer el precio del encargo

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-17, RF-21, RF-35

## Historia

**Como** diseñador que ha terminado de estimar los entregables, \
**quiero** ver el subtotal, el IVA, el total, el anticipo y el último pago del encargo, actualizados con cada cambio, \
**para** dar al cliente un precio que cubra el trabajo real.

## Criterios de aceptación

**CA-1 — El precio del encargo cuadra con el contrato 20240024** \
**DADO** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €) \
**CUANDO** el diseñador mira el encargo, sin generar el PDF \
**ENTONCES** ve un subtotal de 370,40 €, IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

**CA-2 — El precio del encargo cuadra con el contrato 20230023** \
**DADO** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV (373,50 €), y la «Perspectiva 1080 – detalle mueble de tv», con el aparador (82,20 €) \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un subtotal de 455,70 €, IVA 95,70 €, total 551,40 €, anticipo 275,70 € y último pago 275,70 €

**CA-3 — El IVA y el anticipo se redondean con el medio céntimo hacia arriba, y los dos pagos suman el total** \
**DADO** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,5 en la 140-110 (subtotal 102,50 €) \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve IVA 21,53 €, total 124,03 €, anticipo 62,02 € y último pago 62,01 €

**CA-4 — Al quitar un entregable, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la «Perspectiva inodoro 4K» y lo confirma \
**ENTONCES** ve, sin hacer nada más, un subtotal de 277,00 €, IVA 58,17 €, total 335,17 €, anticipo 167,59 € y último pago 167,58 €

**CA-5 — Al cambiar unas horas, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas \
**ENTONCES** ve, sin hacer nada más, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

**CA-6 — Un encargo sin horas tiene todos los importes a cero** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un subtotal, IVA, total, anticipo y último pago de 0,00 €

**CA-7 — La lista de encargos muestra el total del encargo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador vuelve a la lista de encargos \
**ENTONCES** la fila del 20260031 muestra 448,18 €

**CA-8 — Los importes del encargo no se escriben a mano** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador intenta cambiar directamente el subtotal, el IVA, el total, el anticipo o el último pago \
**ENTONCES** no puede: solo cambian a través de las horas y de los entregables

**CA-9 — El precio se actualiza en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador cambia las horas de una orden \
**ENTONCES** ve los importes del encargo actualizados en 1 segundo o menos

**CA-10 — Al quitar una orden con horas, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la 140-109, con 0,2 horas a 22,00 €/h, de la «Perspectiva baño 4K» \
**ENTONCES** ve, sin hacer nada más, un subtotal de 366,00 €, IVA 76,86 €, total 442,86 €, anticipo 221,43 € y último pago 221,43 €
