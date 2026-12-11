# jobs Specification

## Purpose

Crear encargos, conocer su estado y verlos en una lista. En I0 es una porción mínima;
E1 completa la creación y la lista (RF-1, RF-5, RF-6).

## Requirements

### Requirement: Crear un encargo con el nombre del cliente
La página de inicio SHALL permitir crear un encargo escribiendo el nombre del cliente,
que puede quedar vacío. El encargo nuevo MUST recibir su número de contrato y quedar «en
preparación».

#### Scenario: Crear un encargo
- **GIVEN** que no hay encargos
- **WHEN** se escribe «Interiorismos García» y se pulsa «Crear encargo» en 2026
- **THEN** existe el encargo 20260025 de «Interiorismos García», en preparación

#### Scenario: Cliente vacío
- **WHEN** se pulsa «Crear encargo» sin escribir el cliente
- **THEN** se crea el encargo con el cliente vacío

### Requirement: Lista de encargos
La página de inicio SHALL mostrar los encargos con su número de contrato, cliente y
estado, del número más alto al más bajo.

#### Scenario: Tres encargos
- **GIVEN** los encargos 20260025, 20260026 y 20260027
- **WHEN** se abre la página de inicio
- **THEN** se ven los tres en el orden 20260027, 20260026, 20260025, con su cliente y «en preparación»

#### Scenario: Encargo recién creado
- **WHEN** se crea un encargo desde la página de inicio
- **THEN** aparece en la lista sin recargar la página

### Requirement: Bloqueo con «PDF generado»
Un encargo con «PDF generado» MUST rechazar cualquier cambio, venga de donde venga la
orden, hasta que se vuelva a poner en preparación (RF-40).

#### Scenario: Cambio en un encargo con PDF generado
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se intenta cambiar su cliente
- **THEN** se rechaza con un error y el cliente no cambia

#### Scenario: Volver a poner en preparación
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se vuelve a poner en preparación y se cambia su cliente
- **THEN** el cambio se acepta
