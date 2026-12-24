# E4-H2 - Enviar un contrato con las condiciones de urgencia

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-2 \
**RF**: RF-24, RF-27, RF-28

## Historia

**Como** diseñador que va a enviar la oferta de un encargo urgente, \
**quiero** que el contrato recoja las condiciones de la urgencia y su recargo, \
**para** no comprometerme a aceptar cambios ni reclamaciones que no entran en lo pactado.

## Criterios de aceptación

**El encargo de referencia** es el de E3-H1 y E3-H2, completo y marcado como urgente: el 20260031 de «Interiorismos García», con tres entregables, 5 días laborables de realización, un subtotal de 370,40 € y un total de 672,28 €.

### El contrato urgente

**CA-1 — Las condiciones particulares llevan la cláusula «Urgencias»** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares tienen, entre «Documentación requerida» y «Tarifa y forma de pago», la cláusula «Urgencias» con este texto:

> Debido al carácter de urgencia del servicio, no se aceptarán cambios ni modificaciones de ningún tipo. El cliente no tendrá derecho a realizar ninguna reclamación por el resultado. Ver cláusula de “urgencias” de las condiciones del servicio para saber más sobre las particularidades de un trabajo calificado como urgente.

**CA-2 — El contrato no da ningún plazo de cambios** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares no tienen el párrafo que empieza por «El tiempo para cambios es de», y el presupuesto no tiene la fila «Plazo de cambios» \
**Y** las dos partes siguen mostrando un plazo de realización de 5 días laborables

**CA-3 — El presupuesto muestra el recargo entre el subtotal y el IVA** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** debajo de las líneas de los entregables aparecen, en este orden, «Subtotal» con 370,40 €, «Recargo por urgencia (50 %)» con 185,20 €, «IVA (21 %)» con 116,68 € y «Total» con 672,28 €

**CA-4 — Las condiciones particulares y el presupuesto dan los mismos importes** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las dos partes muestran un total de 672,28 €, un anticipo de 336,14 € y un último pago de 336,14 €

**CA-5 — El resto del texto fijo no cambia con la urgencia** \
**DADO** el encargo de referencia y otro igual, pero no urgente \
**CUANDO** el diseñador genera los dos contratos el mismo día \
**ENTONCES** sus condiciones particulares solo se diferencian en el número de contrato, los importes, la cláusula «Urgencias» y el párrafo del plazo de cambios \
**Y** sus condiciones generales son iguales, y las dos tienen su propia cláusula «Urgencias»

**CA-6 — El contrato urgente no tiene defectos de maquetación** \
**DADO** encargos urgentes de 1 a 10 entregables, todos con notas de 140 caracteres \
**CUANDO** el diseñador genera sus contratos \
**ENTONCES** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página \
**Y** el presupuesto y el apartado «Conformidad» están cada uno entero en una sola página

### Cuando deja de ser urgente

**CA-7 — Al desmarcarlo y generar de nuevo, no queda nada de la urgencia** \
**DADO** que el diseñador ha generado el contrato del encargo de referencia, lo ha puesto en preparación y lo ha desmarcado como urgente \
**CUANDO** genera el contrato de nuevo \
**ENTONCES** las condiciones particulares del PDF no tienen la cláusula «Urgencias» y dan un plazo de cambios de 10 días laborables, y el presupuesto no tiene la línea del recargo y muestra un total de 448,18 €
