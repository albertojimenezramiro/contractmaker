# Spec Delta

## ADDED Requirements

### Requirement: Importe total del encargo
El importe total de un encargo SHALL calcularlo el dominio, en el mismo sitio que los
demás cálculos, cada vez que se pide, y MUST NOT guardarse ya calculado (ADR-0014). Es
un importe con IVA, al céntimo. Mientras un encargo no tenga entregables, su importe
total MUST ser 0,00 €.

#### Scenario: Encargo sin entregables
- **GIVEN** que existe el encargo 20260031, sin entregables
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

### Requirement: Importes con formato español
Un importe MUST escribirse para el diseñador con el punto de los miles, la coma decimal,
dos decimales y el símbolo del euro detrás, separado por un espacio (RNF-10).

#### Scenario: Importe cero
- **WHEN** se escribe el importe 0
- **THEN** el resultado es «0,00 €»

#### Scenario: Importe con miles
- **WHEN** se escribe el importe 1234,56
- **THEN** el resultado es «1.234,56 €»

#### Scenario: Importe con millones
- **WHEN** se escribe el importe 1234567,8
- **THEN** el resultado es «1.234.567,80 €»
