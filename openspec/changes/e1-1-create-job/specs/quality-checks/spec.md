# Spec Delta

## MODIFIED Requirements

### Requirement: La imagen de producción no lleva herramientas de desarrollo
La imagen de producción MUST NOT incluir pytest, pytest-asyncio, pytest-cov ni Ruff, ni
los tests, ni el catálogo de estados. `tests.sh` SHALL comprobar que el catálogo de
estados no está en la imagen de producción (ADR-0017).

#### Scenario: Imagen de producción
- **WHEN** se inspeccionan los paquetes instalados en la imagen de producción
- **THEN** no aparece ninguna herramienta de test ni de lint

#### Scenario: El catálogo de estados no está en la imagen de producción
- **GIVEN** la imagen de producción recién construida
- **WHEN** `tests.sh` busca en ella el directorio del catálogo de estados
- **THEN** no lo encuentra; si lo encontrara, `tests.sh` terminaría con un código distinto de 0 y lo diría
