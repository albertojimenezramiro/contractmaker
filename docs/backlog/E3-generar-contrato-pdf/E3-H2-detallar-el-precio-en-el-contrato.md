# E3-H2 - Detallar el precio en el contrato

**Épica**: E3 - Generar el contrato en PDF firmado \
**Job**: JTBD-1, JTBD-2 \
**RF**: RF-28, RF-33 \
**Pendiente de incorporar al PRD**: H-68

## Historia

**Como** diseñador cuyo cliente va a decidir si acepta el precio, \
**quiero** que el contrato detalle lo que cuesta cada entregable y cómo se llega al total, sin revelar mis horas ni mis tarifas, \
**para** dar una imagen profesional con un precio que coincide con lo acordado.

## Criterios de aceptación

**El encargo de referencia** es el de E3-H1. Sus tres entregables son del tipo «Perspectiva peatonal interior con iluminación diurna y artificial»: el primero sin nota y con 159,40 €, el segundo con «Vista de zona de baño» y 117,60 €, y el tercero con «Vista de zona privada» y 93,40 €.

**CA-1 — El presupuesto tiene una línea por entregable** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el presupuesto tiene, bajo las cabeceras «Concepto» e «Importe», exactamente estas líneas y en este orden

| Concepto | Importe |
|---|---|
| Perspectiva peatonal interior con iluminación diurna y artificial | 159,40 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona de baño | 117,60 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona privada | 93,40 € |

**CA-2 — De las líneas se llega al total** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** debajo de las líneas aparecen «Subtotal» con 370,40 €, que es su suma, «IVA (21 %)» con 77,78 € y «Total» con 448,18 € \
**Y** no aparece ninguna línea de recargo por urgencia

**CA-3 — El presupuesto muestra los pagos y los plazos** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el presupuesto muestra «Anticipo» con 224,09 €, «Último pago» con 224,09 €, «Plazo de realización» con 5 días laborables y «Plazo de cambios» con 10 días laborables \
**Y** son los mismos valores que en las condiciones particulares

**CA-4 — El cliente no ve cómo se ha estimado el precio** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el PDF no contiene ningún código ni descripción de las órdenes de trabajo del encargo, ni sus horas, ni sus tarifas por hora

**CA-5 — Un nombre corto cambiado en el catálogo solo afecta a los entregables nuevos** \
**DADO** que un encargo tiene un entregable «Perspectiva peatonal interior», y que después el diseñador cambia ese nombre corto a «Vista interior» en el fichero del catálogo y reinicia la herramienta \
**CUANDO** añade otro entregable de ese tipo, le pone horas y genera el contrato \
**ENTONCES** el presupuesto muestra la primera línea como «Perspectiva peatonal interior» y la segunda como «Vista interior»

**CA-6 — Un entregable de 0 € también tiene su línea** \
**DADO** que un encargo tiene dos entregables con horas, y las del segundo son solo de la orden 140-107, a 0 €/h \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el presupuesto tiene dos líneas, y la segunda muestra 0,00 €

**CA-7 — El presupuesto nunca se parte entre dos páginas** \
**DADO** encargos de 1 a 10 entregables, todos con notas de 140 caracteres \
**CUANDO** el diseñador genera sus contratos \
**ENTONCES** en cada uno, el título «Presupuesto», la frase de su validez y la tabla entera, hasta los plazos, están en la misma página y dentro de los márgenes
