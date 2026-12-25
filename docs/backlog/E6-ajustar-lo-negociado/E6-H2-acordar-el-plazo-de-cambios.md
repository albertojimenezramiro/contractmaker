# E6-H2 - Acordar el plazo de cambios

**Épica**: E6 - Ajustar lo negociado con el cliente \
**Job**: JTBD-4 \
**RF**: RF-20, RF-22

## Historia

**Como** diseñador que ha pactado con un cliente un plazo de cambios que no es el de la fórmula, \
**quiero** que el encargo y su contrato lleven el plazo pactado, \
**para** reenviar enseguida una versión correcta.

## Criterios de aceptación

**El encargo de referencia** es el 20260031 de «Interiorismos García», completo, no urgente y en preparación, con 33,2 horas, 5 días de realización y 10 de cambios.

### El plazo acordado

**CA-1 — Se puede poner a mano el plazo de cambios** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** ve 7 días laborables de cambios, con 5 de realización y un total de 448,18 €

**CA-2 — Puede ser cualquier entero desde 1, también mayor que el calculado** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de cambios de 1 día, o de 30 \
**ENTONCES** ve 1 día laborable o 30 días laborables, respectivamente

**CA-3 — No cambia al cambiar las horas** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas \
**ENTONCES** ve 32 horas y 4 días de realización, y el plazo de cambios sigue en 7

**CA-4 — Al borrar el plazo acordado, vuelve el calculado** \
**DADO** el encargo de referencia, con 32 horas y un plazo de cambios de 7 días \
**CUANDO** el diseñador lo borra \
**ENTONCES** ve, sin ningún error, 8 días laborables de cambios \
**Y** si después devuelve la 140-110 a 8 horas, ve 10

**CA-5 — No cambia ningún otro encargo** \
**DADO** otro encargo, el 20260032, con 10 días de cambios \
**CUANDO** el diseñador pone 7 en el encargo de referencia \
**ENTONCES** el 20260032 sigue con 10

### Al cambiar la urgencia

**CA-6 — En un encargo urgente no se pone a mano** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador intenta poner un plazo de cambios \
**ENTONCES** no puede, y ve 0 días laborables

**CA-7 — Marcar urgente no borra el plazo acordado** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador lo marca como urgente y después lo desmarca \
**ENTONCES** al marcarlo ve 0 días, y al desmarcarlo, 7

### Valores no válidos

**CA-8 — Un plazo no válido no se acepta** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador escribe `0`, `-1`, `2,5` o `tres` \
**ENTONCES** ve un error en castellano, y al volver a abrir el encargo el plazo sigue en 7

**CA-9 — Con un plazo no válido en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `0` en el plazo de cambios \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir el plazo de cambios

**CA-10 — Al marcar urgente, un plazo no válido deja de contar** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días y un `0` escrito encima, sin corregir \
**CUANDO** el diseñador lo marca como urgente y genera el contrato \
**ENTONCES** el contrato se genera \
**Y** si lo pone en preparación y lo desmarca, ve 7 días

### El contrato

**CA-11 — El contrato lleva el plazo acordado** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares y el presupuesto dicen 7 días laborables de cambios

**CA-12 — Un plazo de cambios menor que el de realización impide generar** \
**DADO** el encargo de referencia, con 5 días de realización y un plazo de cambios de 4 \
**CUANDO** el diseñador intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que el plazo de cambios, de 4 días, es menor que el de realización, de 5 \
**Y** si pone 5, se genera

**CA-13 — También si las horas crecen después** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 32 horas e intenta generar el contrato \
**ENTONCES** el plazo de cambios sigue en 7, con 8 días de realización, y el contrato no se genera

**CA-14 — En un encargo urgente no se comprueba** \
**DADO** el encargo de referencia, con un plazo de cambios de 4 días y marcado como urgente \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** se genera, sin ningún plazo de cambios

### Estado y conservación

**CA-15 — Con «PDF generado», el plazo se ve, pero no se cambia** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días y «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve 7 días y no puede cambiarlos \
**Y** si lo pone en preparación, siguen siendo 7 y ya puede cambiarlos

**CA-16 — Otra ventana abierta tampoco puede cambiarlo** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera se genera el contrato \
**CUANDO** en la segunda el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** el encargo sigue con 10, y la segunda ventana avisa de que tiene el PDF generado

**CA-17 — Se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha puesto un plazo de cambios de 7 días y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y la vuelve a abrir \
**ENTONCES** el encargo tiene 7 días de cambios

**CA-18 — Si no se puede guardar, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado
