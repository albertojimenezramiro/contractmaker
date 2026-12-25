# Spec Delta

## MODIFIED Requirements

### Requirement: Horas cuyo importe no se puede calcular
Unas horas con formato válido SHALL rechazarse como las no válidas si su importe, el del
entregable o los del encargo, sea o no urgente en ese momento, no se pueden calcular al
céntimo con la urgencia marcada y sin marcar. El campo MUST mostrar debajo un error en
castellano y la orden MUST conservar sus horas y su importe. No hay un máximo de horas: lo
pone el importe y depende de la tarifa de la orden (RF-14, RF-17, RF-37, RNF-3, RNF-10).

#### Scenario: Unas horas cuyo importe no se puede calcular no cambian la orden
- **GIVEN** que la 140-100 de un entregable del encargo 20260031 tiene 8 horas y 176,00 €, a 22,00 €/h
- **WHEN** el diseñador escribe en ella un 1 seguido de 25 ceros, sin separadores, y sale del campo
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 176,00 €
- **AND** al volver a abrir el encargo, la orden tiene 8 horas

#### Scenario: Unas horas cuyo total del encargo no se puede calcular no cambian la orden
- **GIVEN** que la 140-100 de un entregable del encargo 20260031, el único con horas, tiene 8 horas y 176,00 €, a 22,00 €/h
- **WHEN** el diseñador escribe en ella un 4 seguido de 24 ceros, sin separadores, y sale del campo (su importe, 88.000.000.000.000.000.000.000.000,00 €, cabe, pero el total con el IVA no)
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 176,00 €
- **AND** la lista de encargos se abre y muestra para el encargo un total de 212,96 €

#### Scenario: Unas horas con las que dos entregables no caben juntos no cambian la orden
- **GIVEN** que un entregable del encargo 20260031 tiene la 140-110, a 7,00 €/h, con un 78 seguido de 23 ceros de horas (54.600.000.000.000.000.000.000.000,00 €), y otro entregable tiene la 140-110 sin horas
- **WHEN** el diseñador escribe en la del otro entregable un 78 seguido de 23 ceros, sin separadores, y sale del campo (cada entregable cabe por separado, pero el subtotal de los dos no)
- **THEN** ve un error en el campo, en castellano, y la orden sigue sin horas

#### Scenario: Unas horas que solo caben si el encargo no es urgente no cambian la orden
- **GIVEN** que la 140-110 de un entregable del encargo 20260031, que no es urgente, tiene 8 horas y 56,00 €, a 7,00 €/h, y es la única orden con horas
- **WHEN** el diseñador escribe en ella un 1 seguido de 25 ceros, sin separadores, y sale del campo (el total sin recargo cabe, pero con él no)
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €

### Requirement: Los importes no se escriben a mano
El importe de cada orden, el del entregable y los del encargo (el subtotal, el recargo por
urgencia, el IVA, el total, el anticipo y el último pago) MUST NOT poder escribirse ni
cambiarse directamente: solo cambian al cambiar las horas, las órdenes, los entregables o la
marca de urgente (RF-35).

#### Scenario: Los importes solo se leen
- **GIVEN** que el encargo 20260031 tiene un entregable con horas
- **WHEN** el diseñador intenta cambiar directamente el importe de una orden o el del entregable
- **THEN** no puede: no hay ningún campo en el que escribirlos

#### Scenario: Los importes del encargo solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador intenta cambiar directamente el subtotal, el IVA, el total, el anticipo o el último pago
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes, los entregables y la marca de urgente

#### Scenario: El recargo solo se lee
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador intenta cambiar directamente el recargo por urgencia
- **THEN** no puede: no hay ningún campo en el que escribirlo, y solo cambia a través de las horas, las órdenes, los entregables y la marca de urgente

### Requirement: Precio del encargo en su página
La página del encargo SHALL mostrar el subtotal, el IVA, el importe total, el anticipo y el
último pago del encargo, sin generar el PDF y con el importe total en negrita. Si el encargo
es urgente, SHALL mostrar además «Recargo por urgencia (50 %)» entre el subtotal y el IVA,
también cuando es de 0,00 €; si no lo es, MUST NOT aparecer esa línea (RF-17, RF-21, RF-37,
RNF-3).

#### Scenario: El precio del encargo cuadra con el contrato 20240024
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador abre el encargo, sin generar el PDF
- **THEN** ve un subtotal de 370,40 €, IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

#### Scenario: El precio del encargo cuadra con el contrato 20230023
- **GIVEN** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV (373,50 €), y la «Perspectiva 1080 – detalle mueble de tv», con el aparador (82,20 €)
- **WHEN** el diseñador abre el encargo
- **THEN** ve un subtotal de 455,70 €, IVA 95,70 €, total 551,40 €, anticipo 275,70 € y último pago 275,70 €

#### Scenario: El IVA y el anticipo se redondean con el medio céntimo hacia arriba
- **GIVEN** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,5 en la 140-110 (subtotal 102,50 €)
- **WHEN** el diseñador abre el encargo
- **THEN** ve IVA 21,53 €, total 124,03 €, anticipo 62,02 € y último pago 62,01 €

#### Scenario: Un encargo sin horas tiene todos los importes a cero
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas
- **WHEN** el diseñador abre el encargo
- **THEN** ve un subtotal, IVA, total, anticipo y último pago de 0,00 €

#### Scenario: El precio de un encargo urgente lleva la línea del recargo
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador lo abre
- **THEN** ve, en este orden, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

### Requirement: El precio del encargo se pone al día solo
Cada cambio confirmado en la página del encargo que mueve un importe (unas horas, quitar un
entregable, quitar una orden, o marcar o desmarcar la urgencia) SHALL poner al día el
subtotal, el recargo por urgencia si lo hay, el IVA, el total, el anticipo y el último pago,
sin ningún paso más del diseñador, sin volver a cargar la página y en 1 segundo o menos con 10
entregables de 12 órdenes (RF-17, RF-37, RNF-5, RNF-7).

#### Scenario: Al quitar un entregable, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador quita la «Perspectiva inodoro 4K» y lo confirma
- **THEN** ve, sin hacer nada más, un subtotal de 277,00 €, IVA 58,17 €, total 335,17 €, anticipo 167,59 € y último pago 167,58 €

#### Scenario: Al cambiar unas horas, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas
- **THEN** ve, sin hacer nada más, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

#### Scenario: Al quitar una orden con horas, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador quita la 140-109, con 0,2 horas a 22,00 €/h, de la «Perspectiva baño 4K»
- **THEN** ve, sin hacer nada más, un subtotal de 366,00 €, IVA 76,86 €, total 442,86 €, anticipo 221,43 € y último pago 221,43 €

#### Scenario: El precio se actualiza en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador cambia las horas de una orden
- **THEN** ve los importes del encargo actualizados en 1 segundo o menos

#### Scenario: El precio recalculado incluye lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas y, después, quita en la segunda la 140-109 de la «Perspectiva baño 4K»
- **THEN** la segunda pestaña muestra un subtotal de 359,00 €, IVA 75,39 €, total 434,39 €, anticipo 217,20 € y último pago 217,19 €

#### Scenario: Al marcar la urgencia, el precio lleva el recargo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y no es urgente
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve, sin hacer nada más, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

#### Scenario: Al desmarcar la urgencia, vuelve el precio de antes
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y está marcado como urgente
- **WHEN** el diseñador lo desmarca
- **THEN** no aparece ningún recargo, y ve IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

#### Scenario: El recargo se redondea con el medio céntimo hacia arriba
- **GIVEN** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,11 en la 140-110 (subtotal 99,77 €)
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve un recargo de 49,89 €, IVA 31,43 €, total 181,09 €, anticipo 90,55 € y último pago 90,54 €

#### Scenario: En un encargo urgente, cambiar unas horas recalcula también el recargo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y está marcado como urgente
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas
- **THEN** ve, sin hacer nada más, un subtotal de 363,40 €, un recargo de 181,70 €, IVA 114,47 €, total 659,57 €, anticipo 329,79 € y último pago 329,78 €

#### Scenario: Un encargo urgente sin horas muestra el recargo a cero
- **GIVEN** un encargo con una «Perspectiva peatonal interior» sin horas
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve un recargo por urgencia de 0,00 € y un total de 0,00 €

#### Scenario: La urgencia se aplica en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador lo marca como urgente y después lo desmarca
- **THEN** las dos veces ve los importes y los plazos actualizados en 1 segundo o menos

### Requirement: El precio al salir de un campo sin cambiarlo
Al salir de un campo sin haberlo cambiado, los importes SHALL mostrar lo que el encargo tiene
en ese momento, incluido lo confirmado en otra pestaña, también si en ella se ha marcado o
desmarcado la urgencia (RNF-7).

#### Scenario: Al salir de un campo sin tocarlo, el precio incluye lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas y, después, en la segunda sale del campo de la 140-100 de ese entregable sin tocarlo
- **THEN** la segunda pestaña muestra 110,60 € en el entregable, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

#### Scenario: Al salir de un campo sin tocarlo, se ve la urgencia marcada en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda sale de un campo sin tocarlo
- **THEN** la segunda pestaña muestra la casilla «Urgente» marcada, un recargo de 185,20 €, un total de 672,28 € y un plazo de cambios de 0 días laborables

### Requirement: Los plazos del encargo se ponen al día solos
Cada cambio confirmado en la página del encargo que mueve un plazo (cambiar unas horas, quitar
un entregable, quitar una orden, o marcar o desmarcar la urgencia) SHALL poner al día el total
de horas, el plazo de realización y el plazo de cambios, sin ningún paso más del diseñador, sin
volver a cargar la página y en 1 segundo o menos con 10 entregables de 12 órdenes (RF-18,
RF-19, RNF-5, RNF-7).

#### Scenario: El plazo de realización redondea hacia arriba, y el de cambios es el doble
- **GIVEN** que el único entregable de un encargo no tiene horas
- **WHEN** el diseñador escribe en la 140-110 8 horas, después 8,01 y después 32, confirmando cada una
- **THEN** ve, sin hacer nada más, un plazo de realización de 1 día laborable y de cambios de 2 días laborables; después, de 2 y 4 días laborables; y, por último, de 4 y 8 días laborables

#### Scenario: Las horas de una orden a 0 €/h cuentan para el plazo
- **GIVEN** que el único entregable de un encargo, una «Perspectiva peatonal interior», no tiene horas
- **WHEN** el diseñador escribe 1 hora en la 140-107 «Render – Adquisición de mapas o texturas», a 0,00 €/h, y lo confirma
- **THEN** ve, sin hacer nada más, el importe total del encargo en 0,00 €, un total de 1 hora y un plazo de realización de 1 día laborable

#### Scenario: Al quitar una orden, el total de horas baja
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador quita la 140-109, con 0,2 horas, de la «Perspectiva baño 4K»
- **THEN** ve, sin hacer nada más, un total de 33 horas, un plazo de realización de 5 días laborables y un plazo de cambios de 10 días laborables

#### Scenario: Al cambiar unas horas, los plazos se recalculan solos
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas
- **THEN** ve, sin hacer nada más, un total de 32 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

#### Scenario: Al quitar un entregable, los plazos se recalculan solos
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador quita la «Perspectiva inodoro 4K», con 9,7 horas, y lo confirma
- **THEN** ve, sin hacer nada más, un total de 23,5 horas, un plazo de realización de 3 días laborables y un plazo de cambios de 6 días laborables

#### Scenario: Los plazos se actualizan en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador cambia las horas de una orden
- **THEN** ve el total de horas y los plazos actualizados en 1 segundo o menos

#### Scenario: Los plazos recalculados incluyen lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas y, después, quita en la segunda la 140-109 de la «Perspectiva baño 4K»
- **THEN** la segunda pestaña muestra un total de 31,8 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

#### Scenario: Al marcar la urgencia, el plazo de cambios pasa a cero
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, tiene 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve, sin hacer nada más, un plazo de cambios de 0 días laborables, y el de realización sigue en 5

#### Scenario: Al desmarcar la urgencia, vuelve el plazo de cambios
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador lo desmarca
- **THEN** ve, sin hacer nada más, un plazo de cambios de 10 días laborables

### Requirement: El total de horas y los plazos no se escriben a mano
El total de horas, el plazo de realización y el plazo de cambios del encargo MUST NOT poder
escribirse ni cambiarse directamente en la página: solo cambian al cambiar las horas, las
órdenes o los entregables y, el plazo de cambios, también la marca de urgente (RF-35). El plazo
de cambios manual de RF-20 queda fuera de esta regla y llega con E6.

#### Scenario: El total de horas y los plazos solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador intenta cambiar directamente el total de horas, el plazo de realización o el plazo de cambios
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes, los entregables y, el plazo de cambios, la marca de urgente
