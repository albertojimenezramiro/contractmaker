# E4-H1 - Poner precio a un encargo urgente

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-3 \
**RF**: RF-13, RF-17, RF-19, RF-21, RF-35, RF-37, RF-40

## Historia

**Como** diseñador al que un cliente pide el trabajo antes de lo que yo propongo, \
**quiero** que el precio y los plazos del encargo tengan en cuenta que es urgente, \
**para** dar un precio que cubra el esfuerzo de entregarlo antes.

## Criterios de aceptación

**El encargo de referencia** es el 20260031, en preparación, con las horas del contrato 20240024 en tres entregables: 33,2 horas, un subtotal de 370,40 € y, sin ser urgente, un total de 448,18 €.

### El precio y los plazos

**CA-1 — Un encargo urgente lleva un recargo del 50 % del subtotal** \
**DADO** el encargo de referencia, que no es urgente \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve, sin hacer nada más, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

**CA-2 — Un encargo urgente no tiene plazo de cambios** \
**DADO** el encargo de referencia, con 5 días laborables de realización y 10 de cambios \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve, sin hacer nada más, un plazo de cambios de 0 días laborables, y el de realización sigue en 5

**CA-3 — Al desmarcarlo, vuelven el precio y el plazo de cambios de antes** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador lo desmarca \
**ENTONCES** no aparece ningún recargo, y ve IVA 77,78 €, total 448,18 €, anticipo 224,09 €, último pago 224,09 € y un plazo de cambios de 10 días laborables

**CA-4 — El recargo se redondea con el medio céntimo hacia arriba, y los dos pagos suman el total** \
**DADO** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,11 en la 140-110 (subtotal 99,77 €) \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve un recargo de 49,89 €, IVA 31,43 €, total 181,09 €, anticipo 90,55 € y último pago 90,54 €

**CA-5 — En un encargo urgente, cambiar unas horas recalcula también el recargo** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 7 horas \
**ENTONCES** ve, sin hacer nada más, un subtotal de 363,40 €, un recargo de 181,70 €, IVA 114,47 €, total 659,57 €, anticipo 329,79 € y último pago 329,78 €

**CA-6 — Un encargo urgente sin horas muestra el recargo a cero** \
**DADO** un encargo con una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve un recargo por urgencia de 0,00 € y un total de 0,00 €

**CA-7 — La lista de encargos muestra el total con el recargo** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador vuelve a la lista de encargos \
**ENTONCES** la fila del 20260031 muestra 672,28 €

**CA-8 — El recargo no se escribe a mano** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador intenta cambiar directamente el recargo \
**ENTONCES** no puede: solo cambia a través de las horas, de los entregables y de la marca de urgente

**CA-9 — El precio y los plazos se actualizan en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador lo marca como urgente, y después lo desmarca \
**ENTONCES** las dos veces ve los importes y los plazos actualizados en 1 segundo o menos

### La marca

**CA-10 — Un encargo no es urgente hasta que se marca** \
**DADO** un encargo recién creado, y otro con un total de 448,18 € creado antes de que la herramienta permitiera marcar la urgencia \
**CUANDO** el diseñador los abre \
**ENTONCES** ninguno está marcado como urgente ni muestra recargo, y el segundo sigue con un total de 448,18 €

**CA-11 — La marca se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de marcar como urgente el encargo de referencia \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo sigue marcado como urgente, con un total de 672,28 €

**CA-12 — Si no se puede guardar la marca, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador marca como urgente el encargo de referencia \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-13 — Una ventana atrasada no quita la marca, y se pone al día** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera el diseñador lo marca como urgente \
**CUANDO** en la segunda cambia la 140-110 del segundo entregable de 8 a 7 horas \
**ENTONCES** la segunda ventana muestra el encargo marcado como urgente y un total de 659,57 € \
**Y** al volver a abrir el encargo se ven los dos cambios

### Con el PDF generado

**CA-14 — Con «PDF generado», la marca se ve, pero no se cambia** \
**DADO** el encargo de referencia, marcado como urgente y con «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve que es urgente y su recargo de 185,20 €, y no puede desmarcarlo

**CA-15 — Otra ventana abierta tampoco puede cambiar la marca** \
**DADO** que el encargo de referencia, que no es urgente, está abierto en dos ventanas, y que en la primera se genera el contrato \
**CUANDO** en la segunda el diseñador lo marca como urgente \
**ENTONCES** el encargo sigue sin ser urgente, con un total de 448,18 €, y la segunda ventana avisa de que tiene el PDF generado

**CA-16 — De vuelta en preparación, la marca se conserva y se puede cambiar** \
**DADO** el encargo de referencia, marcado como urgente y con «PDF generado» \
**CUANDO** el diseñador lo pone en preparación \
**ENTONCES** sigue marcado como urgente, y puede desmarcarlo
