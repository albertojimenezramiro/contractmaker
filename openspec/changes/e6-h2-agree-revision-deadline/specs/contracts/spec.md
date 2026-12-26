## ADDED Requirements

### Requirement: El contrato lleva el plazo de cambios acordado
El contrato de un encargo no urgente con plazo de cambios acordado SHALL dar ese plazo en las
condiciones particulares y en el presupuesto (RF-20, RF-24, RF-28).

#### Scenario: El contrato dice el plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares y el presupuesto dan un plazo de cambios de 7 días laborables

### Requirement: Un plazo de cambios menor que el de realización impide generar
En un encargo no urgente, con un plazo de cambios menor que el de realización, el contrato MUST NOT
generarse, y el aviso SHALL decir los dos plazos, junto a lo demás que falte. En un encargo urgente
MUST NOT comprobarse (RF-22, RF-20).

#### Scenario: Un plazo de cambios menor que el de realización
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 4 días
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no se genera, y el aviso dice «El plazo de cambios, de 4 días, es menor que el de realización, de 5.»
- **AND** si pone 5 y genera, el contrato se genera

#### Scenario: Las horas crecen después de acordar el plazo
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 32 horas e intenta generar el contrato
- **THEN** ve 8 días laborables de realización y 7 de cambios, y el contrato no se genera
- **AND** el aviso dice «El plazo de cambios, de 7 días, es menor que el de realización, de 8.»

#### Scenario: En un encargo urgente no se comprueba
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 4 días
- **WHEN** el diseñador lo marca como urgente y genera el contrato
- **THEN** el contrato se genera, sin ningún plazo de cambios

### Requirement: Un plazo de cambios no válido impide generar mientras el encargo no es urgente
Con un valor no válido sin corregir en el plazo de cambios acordado de un encargo no urgente, el
contrato MUST NOT generarse, y el aviso SHALL pedir que se corrija. En un encargo urgente, lo escrito
antes en ese campo MUST NOT contar (RF-22, RF-20).

#### Scenario: Con un plazo de cambios no válido en pantalla no se genera
- **GIVEN** que el diseñador ha escrito `0` en el plazo de cambios acordado del encargo 20260031, completo y no urgente
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice «Corrige el plazo de cambios.»

#### Scenario: Al marcar urgente, un plazo de cambios no válido deja de contar
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días, con un `0` escrito encima sin corregir
- **WHEN** el diseñador lo marca como urgente y genera el contrato
- **THEN** el contrato se genera
- **AND** si lo pone en preparación y lo desmarca, ve 7 días laborables de cambios
