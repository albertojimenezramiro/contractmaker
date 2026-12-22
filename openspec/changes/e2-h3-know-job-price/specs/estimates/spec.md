## ADDED Requirements

### Requirement: Precio del encargo en su página
La página del encargo SHALL mostrar el subtotal, el IVA, el importe total, el anticipo y
el último pago del encargo, sin generar el PDF y con el importe total en negrita (RF-17,
RF-21, RNF-3).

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

### Requirement: El precio del encargo se pone al día solo
Cada cambio confirmado en la página del encargo que mueve un importe (unas horas, quitar un
entregable o quitar una orden) SHALL poner al día el subtotal, el IVA, el total, el
anticipo y el último pago, sin ningún paso más del diseñador, sin volver a cargar la
página y en 1 segundo o menos con 10 entregables de 12 órdenes (RF-17, RNF-5, RNF-7).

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

### Requirement: El precio al salir de un campo sin cambiarlo
Al salir de un campo sin haberlo cambiado, los cinco importes SHALL mostrar lo que el encargo
tiene en ese momento, incluido lo confirmado en otra pestaña (RNF-7).

#### Scenario: Al salir de un campo sin tocarlo, el precio incluye lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas y, después, en la segunda sale del campo de la 140-100 de ese entregable sin tocarlo
- **THEN** la segunda pestaña muestra 110,60 € en el entregable, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

## MODIFIED Requirements

### Requirement: Los importes no se escriben a mano
El importe de cada orden, el del entregable y los del encargo (el subtotal, el IVA, el
total, el anticipo y el último pago) MUST NOT poder escribirse ni cambiarse directamente:
solo cambian al cambiar las horas, las órdenes o los entregables (RF-35).

#### Scenario: Los importes solo se leen
- **GIVEN** que el encargo 20260031 tiene un entregable con horas
- **WHEN** el diseñador intenta cambiar directamente el importe de una orden o el del entregable
- **THEN** no puede: no hay ningún campo en el que escribirlos

#### Scenario: Los importes del encargo solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador intenta cambiar directamente el subtotal, el IVA, el total, el anticipo o el último pago
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes y los entregables

### Requirement: Horas cuyo importe no se puede calcular
Unas horas que cumplen el formato, pero cuyo importe, el del entregable o los del encargo
(subtotal, IVA, total y pagos) no se pueden calcular exactamente al céntimo, SHALL
rechazarse como las no válidas: el campo MUST mostrar debajo un error en castellano y la
orden MUST conservar sus horas y su importe anteriores. No hay un máximo de horas: lo pone
el importe y depende de la tarifa de la orden (RF-14, RF-17, RNF-3, RNF-10).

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
- **GIVEN** que un entregable del encargo 20260031 tiene la 140-110, a 7,00 €/h, con un 1 seguido de 25 ceros de horas (70.000.000.000.000.000.000.000.000,00 €), y otro entregable tiene la 140-110 sin horas
- **WHEN** el diseñador escribe en la del otro entregable un 1 seguido de 25 ceros, sin separadores, y sale del campo (cada entregable cabe por separado, pero el subtotal de los dos no)
- **THEN** ve un error en el campo, en castellano, y la orden sigue sin horas
