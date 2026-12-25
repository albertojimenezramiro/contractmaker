# E6-H1 - Ajustar la tarifa a lo negociado

**Épica**: E6 - Ajustar lo negociado con el cliente \
**Job**: JTBD-3 \
**RF**: RF-16, RF-39

## Historia

**Como** diseñador que ha pactado con un cliente un precio por hora distinto en una orden de trabajo, \
**quiero** que ese encargo se calcule con la tarifa pactada, \
**para** dar un precio ajustado a lo negociado sin falsear mis horas ni tocar mi catálogo.

## Criterios de aceptación

**El encargo de referencia** es el 20260031 de «Interiorismos García», completo y en preparación, con un total de 448,18 €. Sus tres entregables tienen la 140-100 a 22,00 €/h, con 1, 0,5 y 0,2 horas.

### La tarifa pactada

**CA-1 — La tarifa cambia en todos los entregables del encargo** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia a 30 la tarifa de la 140-100 en uno de sus entregables \
**ENTONCES** la 140-100 está a 30,00 €/h en los tres, que importan 167,40 €, 121,60 € y 95,00 € \
**Y** ve un subtotal de 384,00 €, un total de 464,64 € y un anticipo y un último pago de 232,32 €, también el total en la lista, con las mismas horas y los mismos plazos

**CA-2 — No cambian los demás encargos ni el catálogo** \
**DADO** otro encargo, el 20260032, con la 140-100 a 22,00 €/h \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a 30 en el encargo de referencia \
**ENTONCES** el 20260032 sigue a 22,00 €/h y con el mismo total \
**Y** un encargo nuevo toma la 140-100 a 22,00 €/h

**CA-3 — Un cambio posterior del catálogo no pisa la tarifa pactada** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador cambia su tarifa a 25 €/h en el fichero del catálogo y reinicia la herramienta \
**ENTONCES** el encargo sigue con la 140-100 a 30,00 €/h y un total de 464,64 €

**CA-4 — Lo que se añade después entra con la tarifa pactada** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador quita la 140-100 de un entregable y la vuelve a añadir, o añade un entregable que la trae entre sus órdenes habituales \
**ENTONCES** la orden entra a 30,00 €/h

**CA-5 — Si la orden sale de todo el encargo, la tarifa pactada se olvida** \
**DADO** el encargo de referencia, con la 150-102, que solo está en el primer entregable, cambiada a 30 €/h \
**CUANDO** el diseñador quita ese entregable y después añade la 150-102 a otro \
**ENTONCES** entra a 22,00 €/h, sin ningún aviso sobre la tarifa \
**Y** lo mismo pasa con la 140-100 a 30 €/h si la quita de los tres entregables y la vuelve a añadir a uno

### Valores

**CA-6 — La tarifa admite hasta 2 decimales** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a `22,50` \
**ENTONCES** ve un subtotal de 371,25 € y un total de 449,21 €

**CA-7 — Una orden puede quedar a 0 €/h** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a `0` \
**ENTONCES** sus importes son 0,00 € y el total, 402,93 € \
**Y** siguen igual el total de 33,2 horas y los plazos

**CA-8 — Una tarifa no válida no se acepta** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador escribe en su tarifa `-1`, `22,505`, `abc` o `22.5`, o la deja vacía \
**ENTONCES** ve un error en el campo, en castellano, y al volver a abrir el encargo la tarifa sigue en 30,00 €/h

**CA-9 — Con una tarifa no válida en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `-1` en la tarifa de la 140-100 del encargo de referencia \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir esa tarifa

### El contrato y el estado

**CA-10 — El contrato lleva los importes nuevos y ninguna tarifa** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el presupuesto muestra 167,40 €, 121,60 € y 95,00 €, y un total de 464,64 € \
**Y** no muestra ninguna tarifa por hora

**CA-11 — Con «PDF generado» no se cambia la tarifa** \
**DADO** el encargo de referencia, con «PDF generado» \
**CUANDO** el diseñador intenta cambiar una tarifa \
**ENTONCES** no puede \
**Y** después de ponerlo en preparación, sí

**CA-12 — En un encargo urgente, el recargo sale de los importes nuevos** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a 30 \
**ENTONCES** ve un recargo de 192,00 € y un total de 696,96 €

**CA-13 — La tarifa pactada se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha cambiado a 30 la tarifa de la 140-100 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y la vuelve a abrir \
**ENTONCES** el encargo tiene la 140-100 a 30,00 €/h y un total de 464,64 €
