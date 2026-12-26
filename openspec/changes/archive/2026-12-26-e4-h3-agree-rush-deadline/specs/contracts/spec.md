## ADDED Requirements

### Requirement: El contrato lleva el plazo acordado
El contrato de un encargo urgente con plazo acordado SHALL dar ese plazo en las condiciones
particulares y en el presupuesto (RF-38, RF-24, RF-28).

#### Scenario: Un plazo acordado de varios días
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares dicen «3 días laborables, que empezarán a contar»
- **AND** el presupuesto muestra el mismo plazo

#### Scenario: Un plazo acordado de un día
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo acordado de 1 día
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares dicen «1 día laborable, que empezará a contar»
- **AND** el presupuesto muestra el mismo plazo

#### Scenario: Lo escrito y sin salir del campo llega al contrato
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador escribe 3 en el plazo acordado y, sin salir del campo, pulsa «Generar contrato»
- **THEN** el contrato dice 3 días laborables

### Requirement: Un plazo acordado no válido impide generar mientras el encargo es urgente
Con un valor no válido sin corregir en el plazo acordado de un encargo urgente, el contrato MUST
NOT generarse, y el aviso SHALL pedir que se corrija. En un encargo no urgente, lo escrito
antes en ese campo MUST NOT contar (RF-22, RF-38).

#### Scenario: Con un plazo no válido en pantalla no se genera
- **GIVEN** que el diseñador ha escrito `0` en el plazo acordado del encargo 20260031, urgente y completo
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice «Corrige el plazo de realización.»

#### Scenario: Al desmarcar urgente, un plazo no válido deja de contar
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días, con un `0` escrito encima sin corregir
- **WHEN** el diseñador lo desmarca como urgente y genera el contrato
- **THEN** el contrato se genera, con 5 días laborables de realización
- **AND** si lo pone en preparación y lo vuelve a marcar como urgente, ve 3 días laborables
