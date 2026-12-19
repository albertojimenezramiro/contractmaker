# Spec Delta

## MODIFIED Requirements

### Requirement: Importe total del encargo
El importe total de un encargo SHALL calcularlo el dominio, en el mismo sitio que los
demás cálculos, cada vez que se pide, y MUST NOT guardarse ya calculado (ADR-0014). Es
un importe con IVA, al céntimo. Mientras un encargo no tenga entregables, o sus
entregables no tengan órdenes de trabajo, su importe total MUST ser 0,00 €.

#### Scenario: Encargo sin entregables
- **GIVEN** que existe el encargo 20260031, sin entregables
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Entregables sin órdenes de trabajo
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior», sin órdenes de trabajo
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante
