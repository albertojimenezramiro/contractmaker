## ADDED Requirements

### Requirement: Plazo de cambios acordado
Un encargo no urgente SHALL admitir un plazo de cambios acordado, un entero de días laborables entre 1
y 9999, que sustituye al calculado, aunque cambien las horas, hasta que se quita. Un encargo urgente
MUST NOT admitir que se ponga ni se quite, y MUST conservar el que tuviera. Un encargo con «PDF
generado» MUST NOT admitir cambios en él (RF-20, RF-40).

#### Scenario: El plazo de cambios acordado sustituye al calculado
- **GIVEN** un encargo no urgente con 33,2 horas
- **WHEN** se le pone un plazo de cambios acordado de 7 días
- **THEN** su plazo de cambios es de 7 días laborables y el de realización sigue en 5
- **AND** su total no cambia

#### Scenario: Puede ser menor que el de realización o mayor que el calculado
- **GIVEN** un encargo no urgente con 33,2 horas
- **WHEN** se le pone un plazo de cambios acordado de 1 día y después de 30
- **THEN** su plazo de cambios es de 1 día laborable y después de 30

#### Scenario: El acordado no cambia con las horas
- **GIVEN** un encargo no urgente con 33,2 horas y un plazo de cambios acordado de 7 días
- **WHEN** sus horas bajan a 32
- **THEN** su plazo de realización es de 4 días laborables y el de cambios sigue en 7

#### Scenario: Al quitar el acordado vuelve el calculado
- **GIVEN** un encargo no urgente con 32 horas y un plazo de cambios acordado de 7 días
- **WHEN** se quita el plazo de cambios acordado
- **THEN** su plazo de cambios es de 8 días laborables

#### Scenario: Un encargo urgente no tiene plazo de cambios y conserva el acordado
- **GIVEN** un encargo no urgente con 33,2 horas y un plazo de cambios acordado de 7 días
- **WHEN** se marca como urgente
- **THEN** su plazo de cambios es de 0 días laborables
- **AND** al desmarcarlo, es de 7

#### Scenario: En un encargo urgente no se pone un plazo de cambios acordado
- **GIVEN** un encargo urgente
- **WHEN** se le intenta poner un plazo de cambios acordado de 7 días
- **THEN** no se admite y el encargo no cambia

#### Scenario: Un plazo de cambios fuera de rango no se admite
- **GIVEN** un encargo no urgente con un plazo de cambios acordado de 7 días
- **WHEN** se le intenta poner 0, -1 o 10000 días
- **THEN** no se admite y el plazo acordado sigue en 7 días

#### Scenario: Con «PDF generado» no se cambia el plazo de cambios
- **GIVEN** un encargo no urgente con «PDF generado» y un plazo de cambios acordado de 7 días
- **WHEN** se intenta ponerle otro plazo o quitarlo
- **THEN** no se admite y el plazo acordado sigue en 7 días

## MODIFIED Requirements

### Requirement: Plazo de cambios del encargo
El plazo de cambios de un encargo SHALL ser, si es urgente, 0; si no lo es y no tiene un plazo de
cambios acordado, el doble de su plazo de realización, en días laborables, calculado cada vez que
se pide y sin guardarse (RF-19, ADR-0014).

#### Scenario: Plazo de cambios del contrato 20240024
- **GIVEN** un encargo con un plazo de realización de 5 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 10 días laborables

#### Scenario: Plazo de cambios de un encargo sin horas
- **GIVEN** un encargo con un plazo de realización de 0 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 0 días laborables

#### Scenario: Plazo de cambios de un encargo urgente
- **GIVEN** un encargo urgente con un plazo de realización de 5 días laborables
- **WHEN** se calculan sus plazos
- **THEN** el plazo de cambios es de 0 días laborables, y el de realización sigue siendo de 5

### Requirement: Plazo de realización acordado
Un encargo urgente SHALL admitir un plazo de realización acordado, un entero de días laborables
entre 1 y 9999, que sustituye al calculado, aunque cambien las horas, hasta que se quita. Un
encargo que no es urgente MUST usar el calculado, del que sale su plazo de cambios calculado, MUST NOT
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
