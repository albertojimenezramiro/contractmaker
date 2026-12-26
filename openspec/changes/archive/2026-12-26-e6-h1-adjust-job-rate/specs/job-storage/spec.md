# Spec Delta

## ADDED Requirements

### Requirement: La tarifa pactada se conserva
La tarifa pactada de una orden SHALL guardarse con el encargo y recuperarse igual al abrirlo y al listar
los encargos (RF-16, RF-4, RNF-7).

#### Scenario: Cierre forzado después de cambiar una tarifa
- **GIVEN** un proceso que ha cambiado a 30 la tarifa de la 140-100 del encargo de referencia y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL` y se abre de nuevo el directorio de datos
- **THEN** el encargo tiene la 140-100 a 30,00 €/h y un total de 464,64 €
