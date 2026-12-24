# Spec Delta

## ADDED Requirements

### Requirement: Solo el módulo del contrato usa las librerías que componen el PDF
Solo el módulo que convierte los datos del contrato en PDF MUST importar Jinja2 y WeasyPrint
(ADR-0023). Un test SHALL comprobarlo.

#### Scenario: Import prohibido fuera del módulo del contrato
- **GIVEN** un módulo de la aplicación, fuera del que compone el PDF, que importa Jinja2 o WeasyPrint
- **WHEN** se ejecutan los tests
- **THEN** el test de capas falla y nombra el módulo y el import
