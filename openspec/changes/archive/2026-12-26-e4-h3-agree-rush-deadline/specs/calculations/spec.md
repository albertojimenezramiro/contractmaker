## ADDED Requirements

### Requirement: Plazo de realización acordado
Un encargo urgente SHALL admitir un plazo de realización acordado, un entero de días laborables
entre 1 y 9999, que sustituye al calculado, aunque cambien las horas, hasta que se quita. Un
encargo que no es urgente MUST usar el calculado, también para su plazo de cambios, MUST NOT
admitir que se ponga ni se quite el acordado, y MUST conservar el que tuviera. Un encargo con
«PDF generado» MUST NOT admitir cambios en él (RF-38, RF-40).

#### Scenario: El acordado sustituye al calculado
- **GIVEN** un encargo urgente con 33,2 horas
- **WHEN** se le pone un plazo acordado de 3 días
- **THEN** su plazo de realización es de 3 días laborables y el de cambios, de 0
- **AND** su total no cambia

#### Scenario: El acordado puede ser menor o mayor que el calculado
- **GIVEN** un encargo urgente con 33,2 horas
- **WHEN** se le pone un plazo acordado de 1 día y después de 12
- **THEN** su plazo de realización es de 1 día laborable y después de 12

#### Scenario: El acordado no cambia con las horas
- **GIVEN** un encargo urgente con 33,2 horas y un plazo acordado de 3 días
- **WHEN** sus horas bajan a 32
- **THEN** su plazo de realización sigue en 3 días laborables

#### Scenario: Al quitar el acordado vuelve el que sale de las horas
- **GIVEN** un encargo urgente con 32 horas y un plazo acordado de 3 días
- **WHEN** se quita el plazo acordado
- **THEN** su plazo de realización es de 4 días laborables

#### Scenario: Un encargo que deja de ser urgente usa el calculado y conserva el acordado
- **GIVEN** un encargo urgente con 33,2 horas y un plazo acordado de 3 días
- **WHEN** se desmarca como urgente
- **THEN** su plazo de realización es de 5 días laborables y el de cambios, de 10
- **AND** al volver a marcarlo, son de 3 y 0

#### Scenario: En un encargo no urgente no se pone un plazo acordado
- **GIVEN** un encargo que no es urgente
- **WHEN** se le intenta poner un plazo acordado de 3 días
- **THEN** no se admite y el encargo no cambia

#### Scenario: Un plazo acordado fuera de rango no se admite
- **GIVEN** un encargo urgente con un plazo acordado de 3 días
- **WHEN** se le intenta poner 0, -1 o 10000 días
- **THEN** no se admite y el plazo acordado sigue en 3 días

#### Scenario: Con «PDF generado» no se cambia
- **GIVEN** un encargo urgente con «PDF generado» y un plazo acordado de 3 días
- **WHEN** se intenta ponerle otro plazo o quitarlo
- **THEN** no se admite y el plazo acordado sigue en 3 días

## MODIFIED Requirements

### Requirement: Plazo de realización del encargo
El plazo de realización de un encargo SHALL ser, salvo en un encargo urgente con un plazo
acordado, su total de horas dividido entre 8 y redondeado hacia arriba al día entero, en días
laborables, calculado cada vez que se pide y sin guardarse (ADR-0012, ADR-0014). Un encargo sin horas MUST tener un plazo de
realización de 0 días laborables (RF-18, RNF-3).

#### Scenario: Plazo de realización del contrato 20240024
- **GIVEN** un encargo con un total de 33,2 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 5 días laborables (4,15 redondeado hacia arriba; redondeado al más cercano saldrían 4)

#### Scenario: Plazo de realización del contrato 20230023
- **GIVEN** un encargo con un total de 26,85 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 4 días laborables

#### Scenario: Unas horas justas dan días enteros, y una centésima más da otro día
- **GIVEN** un encargo cuyas únicas horas están en la 140-110
- **WHEN** se calcula su plazo de realización con 8, 8,01 y 32 horas
- **THEN** el resultado es 1, 2 y 4 días laborables, respectivamente

#### Scenario: Plazo de realización de un encargo sin horas
- **GIVEN** un encargo con un total de 0 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 0 días laborables
