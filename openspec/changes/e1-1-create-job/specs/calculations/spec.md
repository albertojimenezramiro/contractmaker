# Spec Delta

## MODIFIED Requirements

### Requirement: Número de contrato
El número de un encargo nuevo SHALL formarse con el año de creación (4 cifras) y un
correlativo de 4 cifras que continúa el del último encargo, sin reiniciarse al cambiar de
año. Sin encargos previos, el correlativo MUST empezar en 25. El año MUST ser el de la
hora de España en el momento de crearlo (RF-2).

#### Scenario: Primer encargo
- **GIVEN** que no hay encargos
- **WHEN** se crea un encargo en 2026
- **THEN** su número es 20260025

#### Scenario: Siguiente encargo
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador crea otro encargo en 2026
- **THEN** le corresponde el 20260032

#### Scenario: Cambio de año
- **GIVEN** que existen los encargos 20260031 y 20260032
- **WHEN** el diseñador crea un encargo en 2027
- **THEN** le corresponde el 20270033

#### Scenario: El año es el de España
- **GIVEN** que existe el encargo 20260032
- **WHEN** el diseñador crea un encargo el 01/01/2027 a las 00:30, hora de España (31/12/2026 a las 23:30 UTC)
- **THEN** le corresponde el 20270033
