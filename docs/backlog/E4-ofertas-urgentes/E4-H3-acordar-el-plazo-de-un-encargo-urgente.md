# E4-H3 - Acordar el plazo de un encargo urgente

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-2 \
**RF**: RF-18, RF-21, RF-22, RF-24, RF-28, RF-35, RF-38, RF-40 \
**Pendiente de incorporar al PRD**: H-73

## Historia

**Como** diseñador que sabe cuántas horas al día puede dedicar a un encargo urgente, \
**quiero** que el encargo y su contrato lleven el plazo de realización que acuerde con el cliente, \
**para** no comprometerme a una entrega que no puedo cumplir o que el cliente no espera.

## Criterios de aceptación

**El encargo de referencia** es el de E4-H2, completo y marcado como urgente: el 20260031, con 33,2 horas, que dan un plazo de realización calculado de 5 días laborables, y un total de 672,28 €.

### El plazo acordado

**CA-1 — En un encargo urgente se puede poner a mano el plazo de realización** \
**DADO** el encargo de referencia, que muestra 5 días laborables de realización \
**CUANDO** el diseñador pone un plazo de realización de 3 días \
**ENTONCES** ve un plazo de realización de 3 días laborables, y siguen igual el plazo de cambios, de 0 días, y el total, de 672,28 €

**CA-2 — El plazo acordado puede ser cualquier entero desde 1, también mayor que el calculado** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de realización de 1 día, o de 12 \
**ENTONCES** ve 1 día laborable o 12 días laborables, respectivamente

**CA-3 — Un plazo no válido no se acepta** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador escribe en el plazo `0`, `-1`, `2,5` o `tres` \
**ENTONCES** ve un error en castellano, y al volver a abrir el encargo el plazo sigue siendo de 3 días laborables

**CA-4 — El plazo acordado no cambia al cambiar las horas** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas \
**ENTONCES** ve un total de 32 horas, y el plazo de realización sigue en 3 días laborables

**CA-5 — Al borrar el plazo acordado, vuelve el que sale de las horas** \
**DADO** el encargo de referencia, con 32 horas y un plazo acordado de 3 días \
**CUANDO** el diseñador borra el plazo \
**ENTONCES** ve, sin ningún error, un plazo de realización de 4 días laborables \
**Y** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 5

### Al cambiar la urgencia

**CA-6 — En un encargo no urgente, el plazo de realización no se escribe a mano** \
**DADO** el encargo de referencia, desmarcado como urgente \
**CUANDO** el diseñador intenta cambiar directamente el plazo de realización \
**ENTONCES** no puede: solo cambia a través de las horas

**CA-7 — Desmarcar urgente no borra el plazo acordado** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador lo desmarca como urgente, y después lo vuelve a marcar \
**ENTONCES** al desmarcarlo ve 5 días laborables de realización y 10 de cambios; al marcarlo, 3 y 0

### El contrato

**CA-8 — El contrato lleva el plazo acordado** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días, o de 1 \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares dicen «3 días laborables, que empezarán a contar» o «1 día laborable, que empezará a contar», y el presupuesto muestra el mismo plazo

**CA-9 — Con un plazo no válido en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `0` en el plazo de realización del encargo de referencia \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir el plazo de realización

**CA-10 — Al desmarcar urgente, un plazo no válido deja de contar** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días y un `0` escrito encima, sin corregir \
**CUANDO** el diseñador lo desmarca como urgente y genera el contrato \
**ENTONCES** el contrato se genera, con 5 días laborables de realización \
**Y** si lo pone en preparación y lo vuelve a marcar como urgente, ve 3 días laborables

### Conservar el plazo

**CA-11 — El plazo acordado se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha puesto un plazo de 3 días en el encargo de referencia y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo tiene un plazo de realización de 3 días laborables

**CA-12 — Si no se puede guardar el plazo, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador pone un plazo de 3 días en el encargo de referencia \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-13 — Una ventana atrasada no deshace el plazo acordado** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera el diseñador pone un plazo de 3 días \
**CUANDO** en la segunda cambia el proyecto a «Reforma de baño y aseo» \
**ENTONCES** al volver a abrir el encargo se ven los dos cambios

### Con el PDF generado

**CA-14 — Con «PDF generado», el plazo acordado se ve, pero no se cambia** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días y «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve 3 días laborables de realización y no puede cambiarlos \
**Y** si lo pone en preparación, siguen siendo 3 y ya puede cambiarlos

**CA-15 — Otra ventana abierta tampoco puede cambiar el plazo** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera se genera el contrato con 5 días laborables \
**CUANDO** en la segunda el diseñador pone un plazo de 3 días \
**ENTONCES** el encargo sigue con 5 días laborables, y la segunda ventana avisa de que tiene el PDF generado
