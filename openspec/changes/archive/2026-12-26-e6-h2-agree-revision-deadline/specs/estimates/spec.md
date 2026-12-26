## ADDED Requirements

### Requirement: Plazo de cambios acordado en la página
En un encargo no urgente, y solo en él, la página SHALL tener un campo «Plazo de cambios acordado (días
laborables)», aparte de la fila «Plazo de cambios», que muestra siempre el plazo que cuenta. El campo
vacío significa el calculado: MUST NOT rellenarse con él. Al salir del campo, un entero entre 1 y 9999
queda como acordado, y vacío lo quita. Otro valor MUST dejar un error en castellano debajo del campo,
sin cambiar el plazo (RF-20, RNF-10).

#### Scenario: Poner un plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador escribe 7 en el plazo de cambios acordado y sale del campo
- **THEN** ve un plazo de cambios de 7 días laborables
- **AND** el de realización sigue en 5 días laborables y el total en 448,18 €

#### Scenario: Un plazo menor o mayor que el calculado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador pone 1, y después 30
- **THEN** ve 1 día laborable y después 30 días laborables

#### Scenario: Un plazo de cambios no válido no se acepta
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador escribe `0`, `-1`, `2,5` o `tres` en el plazo de cambios acordado y sale del campo
- **THEN** ve «Escribe un número entero de días, 1 o más» debajo del campo, que conserva lo escrito
- **AND** al volver a abrir el encargo, el plazo de cambios sigue siendo de 7 días laborables

#### Scenario: Un plazo de cambios demasiado grande no se acepta
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador escribe 10000 y sale del campo
- **THEN** ve «Escribe como mucho 9999 días» y el plazo de cambios sigue siendo de 7 días laborables

#### Scenario: El plazo de cambios acordado no cambia al cambiar las horas
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas
- **THEN** ve un total de 32 horas, 4 días laborables de realización y 7 de cambios

#### Scenario: Al borrar el plazo de cambios acordado vuelve el calculado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días, tras bajar a 32 horas
- **WHEN** el diseñador borra el plazo de cambios acordado y sale del campo
- **THEN** ve, sin ningún error, un plazo de cambios de 8 días laborables
- **AND** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 10

#### Scenario: Entrar y salir del campo vacío no acuerda ningún plazo de cambios
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador entra en el plazo de cambios acordado, sale sin escribir y cambia después las horas
- **THEN** el plazo de cambios sigue saliendo de las horas y el campo sigue vacío

#### Scenario: El plazo acordado es solo de su encargo
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **AND** otro encargo, el 20260032, tiene 10 días laborables de cambios
- **WHEN** el diseñador pone 7 en el 20260031
- **THEN** el 20260032 sigue con 10 días laborables de cambios

#### Scenario: En un encargo urgente no hay campo del plazo de cambios
- **GIVEN** que el encargo 20260031 es urgente
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún campo en el que escribir el plazo de cambios, y ve 0 días laborables de cambios

#### Scenario: Marcar urgente no borra el plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve 0 días laborables de cambios, sin el campo
- **AND** al desmarcarlo, ve 7, con el 7 en el campo

## MODIFIED Requirements

### Requirement: El total de horas y los plazos no se escriben a mano
El total de horas, el plazo de realización y el plazo de cambios del encargo MUST NOT poder
escribirse ni cambiarse directamente en la página, salvo con un plazo acordado: el de realización en
un encargo urgente (RF-38) y el de cambios en uno no urgente (RF-20). Sin él, solo cambian al cambiar
las horas, las órdenes o los entregables y, el plazo de cambios, también la marca de urgente (RF-35).

#### Scenario: El total de horas y los plazos solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador, sin que el encargo sea urgente, intenta cambiar directamente el total de horas o el plazo de realización
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes y los entregables
- **AND** el único campo de los plazos es el del plazo de cambios acordado, vacío
