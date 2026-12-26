# Spec Delta

## ADDED Requirements

### Requirement: La tarifa de un encargo con «PDF generado»
En un encargo con «PDF generado», la tarifa de cada orden SHALL verse en su campo en solo lectura, y
MUST NOT poder cambiarse desde ninguna ventana hasta que el encargo vuelva a ponerse en preparación
(RF-16, RF-40).

#### Scenario: Con «PDF generado» no se cambia la tarifa
- **GIVEN** un encargo con «PDF generado»
- **WHEN** el diseñador intenta cambiar una tarifa
- **THEN** no puede

#### Scenario: De vuelta en preparación, la tarifa se puede cambiar
- **GIVEN** un encargo con «PDF generado»
- **WHEN** el diseñador lo pone en preparación y cambia una tarifa
- **THEN** la tarifa cambia

#### Scenario: Otra ventana abierta no cambia la tarifa
- **GIVEN** un encargo abierto en dos ventanas, y que en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador cambia una tarifa
- **THEN** el encargo no cambia, y la segunda ventana avisa de que tiene el PDF generado

### Requirement: Una ventana atrasada no deshace la tarifa pactada
Una ventana abierta antes de cambiar una tarifa en otra MUST NOT devolver la tarifa anterior al guardar
otros datos ni al salir de un campo de tarifa sin cambiarlo (RF-16, RNF-7).

#### Scenario: Cambiar las horas en una ventana atrasada conserva la tarifa
- **GIVEN** un encargo abierto en dos ventanas, y que en la primera se ha cambiado a 30 la tarifa de la 140-100
- **WHEN** en la segunda el diseñador entra y sale del campo de esa tarifa sin tocarlo y cambia unas horas
- **THEN** el encargo conserva la 140-100 a 30,00 €/h, y la segunda ventana pasa a mostrarla
