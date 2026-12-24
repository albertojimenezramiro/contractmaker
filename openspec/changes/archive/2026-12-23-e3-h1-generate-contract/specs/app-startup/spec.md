# Spec Delta

## ADDED Requirements

### Requirement: El script pasa el directorio de salida a la aplicación
El script de arranque SHALL indicar a la aplicación el directorio de salida que monta, para
que deje en él los contratos. Lo que escriba MUST ser del usuario que ejecutó el script, y la
fecha del contrato MUST ser la de España a cualquier hora (RF-23, RF-29, ADR-0015). Si la
aplicación arranca sin directorio de salida, SHALL usar uno temporal y MUST avisar en el
registro de que los PDF no se conservan.

#### Scenario: El contrato queda en el directorio de salida del equipo
- **GIVEN** la herramienta arrancada con el script de arranque
- **WHEN** el diseñador genera un contrato
- **THEN** el PDF está en el directorio de salida del equipo y es del usuario y del grupo que ejecutaron el script

#### Scenario: Un contrato generado de madrugada
- **GIVEN** un equipo en otra zona horaria, y que en España son las 00:30 del 02/02/2027 y en UTC todavía es el 01/02/2027
- **WHEN** el diseñador genera un contrato
- **THEN** el PDF lleva la fecha 02/02/2027

#### Scenario: Arranque sin directorio de salida
- **GIVEN** la imagen de producción arrancada sin directorio de salida
- **WHEN** el diseñador genera un contrato
- **THEN** se genera, y el registro del arranque avisa de que los PDF no se conservan
