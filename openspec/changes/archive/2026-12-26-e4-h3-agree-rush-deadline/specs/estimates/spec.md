## ADDED Requirements

### Requirement: Plazo de realización acordado en la página
En un encargo urgente, y solo en él, la página SHALL tener un campo «Plazo acordado (días
laborables)», aparte de la fila «Plazo de realización», que muestra siempre el plazo que cuenta.
El campo vacío significa el calculado: MUST NOT rellenarse con él. Al salir del campo, un entero
entre 1 y 9999 queda como plazo acordado, y el campo vacío lo quita. Otro valor MUST dejar un
error en castellano debajo del campo, sin cambiar el plazo (RF-38, RF-35, RNF-10).

#### Scenario: Poner un plazo acordado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y muestra 5 días laborables de realización
- **WHEN** el diseñador escribe 3 en el plazo acordado y sale del campo
- **THEN** ve un plazo de realización de 3 días laborables
- **AND** el plazo de cambios sigue en 0 días y el total en 672,28 €

#### Scenario: Un plazo menor o mayor que el calculado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador pone 1, y después 12
- **THEN** ve 1 día laborable y después 12 días laborables

#### Scenario: Un plazo no válido no se acepta
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador escribe `0`, `-1`, `2,5` o `tres` en el plazo acordado y sale del campo
- **THEN** ve «Escribe un número entero de días, 1 o más» debajo del campo, que conserva lo escrito
- **AND** al volver a abrir el encargo, el plazo sigue siendo de 3 días laborables

#### Scenario: Un plazo demasiado grande no se acepta
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador escribe 10000 y sale del campo
- **THEN** ve «Escribe como mucho 9999 días» y el plazo sigue siendo de 3 días laborables

#### Scenario: El plazo acordado no cambia al cambiar las horas
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas
- **THEN** ve un total de 32 horas y un plazo de realización de 3 días laborables

#### Scenario: Al borrar el plazo acordado vuelve el calculado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días, tras bajar a 32 horas
- **WHEN** el diseñador borra el plazo acordado y sale del campo
- **THEN** ve, sin ningún error, un plazo de realización de 4 días laborables
- **AND** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 5

#### Scenario: Entrar y salir del campo vacío no acuerda nada
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador entra en el plazo acordado, sale sin escribir y cambia después las horas
- **THEN** el plazo de realización sigue saliendo de las horas y el campo sigue vacío

#### Scenario: En un encargo no urgente no hay campo
- **GIVEN** que el encargo 20260031 no es urgente
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún campo en el que escribir el plazo de realización

#### Scenario: Desmarcar la urgencia no borra el plazo acordado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador lo desmarca como urgente
- **THEN** ve 5 días laborables de realización y 10 de cambios, sin el campo
- **AND** al volver a marcarlo, ve 3 y 0, con el 3 en el campo

## MODIFIED Requirements

### Requirement: El total de horas y los plazos no se escriben a mano
El total de horas, el plazo de realización y el plazo de cambios del encargo MUST NOT poder
escribirse ni cambiarse directamente en la página, salvo el plazo de realización de un encargo
urgente, con el plazo acordado (RF-38): solo cambian al cambiar las horas, las
órdenes o los entregables y, el plazo de cambios, también la marca de urgente (RF-35). El plazo
de cambios manual de RF-20 queda fuera de esta regla y llega con E6.

#### Scenario: El total de horas y los plazos solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador, sin que el encargo sea urgente, intenta cambiar directamente el total de horas, el plazo de realización o el plazo de cambios
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes, los entregables y, el plazo de cambios, la marca de urgente
