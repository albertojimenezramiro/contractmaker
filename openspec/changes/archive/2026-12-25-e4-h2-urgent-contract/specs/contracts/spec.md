# Spec Delta

## ADDED Requirements

### Requirement: Condiciones de urgencia en el contrato
Las condiciones particulares del contrato de un encargo urgente SHALL llevar la cláusula «Urgencias» de la
plantilla actual, entre «Documentación requerida» y «Tarifa y forma de pago», y MUST NOT llevar el párrafo
que empieza por «El tiempo para cambios es de». Las de un encargo que no es urgente MUST llevar ese párrafo y
no la cláusula. Lo que decide MUST ser la marca del encargo al generar, no sus importes (RF-27).

#### Scenario: Las condiciones particulares llevan la cláusula «Urgencias»
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares tienen, entre «Documentación requerida» y «Tarifa y forma de pago», la cláusula «Urgencias» con este texto: «Debido al carácter de urgencia del servicio, no se aceptarán cambios ni modificaciones de ningún tipo. El cliente no tendrá derecho a realizar ninguna reclamación por el resultado. Ver cláusula de “urgencias” de las condiciones del servicio para saber más sobre las particularidades de un trabajo calificado como urgente.»

#### Scenario: El contrato urgente no da ningún plazo de cambios
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares no tienen el párrafo que empieza por «El tiempo para cambios es de», y el presupuesto no tiene la fila «Plazo de cambios»
- **AND** las dos partes muestran un plazo de realización de 5 días laborables

#### Scenario: Al desmarcarlo y generar de nuevo, no queda nada de la urgencia
- **GIVEN** que el diseñador ha generado el contrato del encargo de referencia marcado como urgente, lo ha puesto en preparación y lo ha desmarcado
- **WHEN** genera el contrato de nuevo
- **THEN** las condiciones particulares no tienen la cláusula «Urgencias» y dan un plazo de cambios de 10 días laborables
- **AND** el presupuesto no tiene la línea del recargo, tiene la fila «Plazo de cambios» con 10 días laborables y muestra un total de 448,18 €

### Requirement: El resto del texto fijo no depende de la urgencia
Aparte de la cláusula «Urgencias» y del párrafo del plazo de cambios de las condiciones particulares, el
texto fijo del contrato MUST ser el mismo sea o no urgente el encargo. Las condiciones generales SHALL llevar
siempre su propia cláusula «Urgencias» (RF-27).

#### Scenario: El resto del texto fijo no cambia con la urgencia
- **GIVEN** el encargo de referencia, marcado como urgente, y otro igual, pero no urgente
- **WHEN** el diseñador genera los dos contratos el mismo día
- **THEN** sus condiciones particulares solo se diferencian en el número de contrato, los importes, la cláusula «Urgencias» y el párrafo del plazo de cambios
- **AND** sus condiciones generales son iguales, y las dos tienen su propia cláusula «Urgencias»

## MODIFIED Requirements

### Requirement: Datos del encargo en el contrato
El contrato SHALL mostrar, en los mismos sitios que la plantilla, el número, el cliente, el
proyecto, la fecha del contrato, el importe total, el anticipo, el último pago, la fecha de
comienzo, el plazo de realización, el plazo de cambios si el encargo no es urgente y la validez del
presupuesto. Los importes MUST ir como «1.234,56 €» y las fechas como «dd/mm/aaaa». MUST NOT quedar
ningún dato de la plantilla sin sustituir: si falta uno, el contrato no se genera (RF-24, RNF-10).

#### Scenario: El contrato lleva los datos del encargo
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato el 01/02/2027
- **THEN** el PDF muestra el número 20260031, el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho», la fecha 01/02/2027, un importe total de 448,18 €, un anticipo de 224,09 €, un último pago de 224,09 €, el comienzo el 05/02/2027, un plazo de realización de 5 días laborables y uno de cambios de 10 días laborables
- **AND** no queda ningún dato de la plantilla sin sustituir

#### Scenario: Un nombre con caracteres especiales sale tal como se escribió
- **GIVEN** el encargo de referencia, con el cliente «García & <Hijos>»
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF muestra «García & <Hijos>» en todos los sitios donde aparece el cliente, y el resto del texto no cambia

### Requirement: Los plazos concuerdan con su número de días
El texto que acompaña a cada plazo MUST concordar con su número de días. Es, con las condiciones de
urgencia, la única variación del texto de la plantilla (RF-24, RF-27).

#### Scenario: Un plazo de un solo día se escribe en singular
- **GIVEN** que el encargo tiene 8 horas en total
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF dice que el tiempo de realización es de «1 día laborable, que empezará a contar», y el de cambios, de «2 días laborables, que empezarán a contar»

### Requirement: Del importe de las líneas se llega al total
Debajo de las líneas, el presupuesto SHALL mostrar «Subtotal», que es la suma de sus importes; si el
encargo es urgente, «Recargo por urgencia (50 %)»; «IVA (21 %)» y «Total», en ese orden. La línea del
recargo MUST salir en todo encargo urgente, también si es de 0,00 €. Un encargo que no es urgente MUST NOT
llevar ninguna línea de recargo por urgencia (RF-28, RF-17, RF-37).

#### Scenario: De las líneas se llega al total
- **GIVEN** el encargo de referencia, que no es urgente
- **WHEN** el diseñador genera el contrato
- **THEN** debajo de las líneas aparecen «Subtotal» con 370,40 €, que es su suma, «IVA (21 %)» con 77,78 € y «Total» con 448,18 €
- **AND** no aparece ninguna línea de recargo por urgencia

#### Scenario: El recargo por urgencia va entre el subtotal y el IVA
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** debajo de las líneas aparecen, en este orden, «Subtotal» con 370,40 €, «Recargo por urgencia (50 %)» con 185,20 €, «IVA (21 %)» con 116,68 € y «Total» con 672,28 €

#### Scenario: Un recargo de 0 € también tiene su línea
- **GIVEN** un encargo completo, marcado como urgente, con todas sus horas en órdenes de 0 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra «Recargo por urgencia (50 %)» con 0,00 €
- **AND** las condiciones particulares tienen la cláusula «Urgencias» y no dan ningún plazo de cambios

### Requirement: Pagos y plazos en el presupuesto
Debajo del total, el presupuesto SHALL mostrar «Anticipo», «Último pago», «Plazo de realización» y, si el
encargo no es urgente, «Plazo de cambios», en ese orden. Sus valores MUST ser los mismos que en las
condiciones particulares (RF-28).

#### Scenario: El presupuesto muestra los pagos y los plazos
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra «Anticipo» con 224,09 €, «Último pago» con 224,09 €, «Plazo de realización» con 5 días laborables y «Plazo de cambios» con 10 días laborables
- **AND** son los mismos valores que en las condiciones particulares

#### Scenario: El anticipo y el último pago no se intercambian
- **GIVEN** un encargo completo con un total de 448,45 €
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto y las condiciones particulares muestran un anticipo de 224,23 € y un último pago de 224,22 €

#### Scenario: En un encargo urgente, las dos partes dan los mismos importes
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares y el presupuesto muestran un total de 672,28 €, un anticipo de 336,14 € y un último pago de 336,14 €

### Requirement: Contrato sin defectos de maquetación
El contrato MUST NOT tener texto fuera de los márgenes ni un título de cláusula solo al final
de una página, sea o no urgente el encargo, con 1 a 10 entregables y notas de hasta 140 caracteres,
aunque el cliente, el proyecto o una nota sean una sola palabra larga (RNF-4).

#### Scenario: El contrato no tiene defectos de maquetación
- **GIVEN** un encargo con 1 entregable y otro con 10, todos con notas de 140 caracteres, los 6 tipos de documentación y un cliente y un proyecto de 100 caracteres
- **WHEN** el diseñador genera los dos contratos
- **THEN** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página

#### Scenario: El contrato urgente no tiene defectos de maquetación
- **GIVEN** diez encargos completos, marcados como urgentes, de 1 a 10 entregables, todos con notas de 140 caracteres
- **WHEN** el diseñador genera sus contratos
- **THEN** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página
- **AND** en cada contrato, el presupuesto está entero en una sola página, y el apartado «Conformidad», también
