# Spec Delta

## ADDED Requirements

### Requirement: Directorio de configuración propia
Si se indica `CONTRACTMAKER_CONFIG_DIR`, el script de arranque SHALL montar ese
directorio en el contenedor en solo lectura y la aplicación MUST usarlo como directorio
de configuración propia (ADR-0009). Si no se indica, no se monta nada y se usa la
configuración de ejemplo.

#### Scenario: Configuración propia
- **GIVEN** `CONTRACTMAKER_CONFIG_DIR` apunta a un directorio con un `disenador.toml` y una `firma.png` propios
- **WHEN** se ejecuta el script de arranque
- **THEN** la aplicación usa esos datos, y el directorio está montado en solo lectura

#### Scenario: Sin configuración propia
- **WHEN** se ejecuta el script de arranque sin `CONTRACTMAKER_CONFIG_DIR`
- **THEN** la aplicación usa la configuración de ejemplo

### Requirement: El script pasa el directorio de datos a la aplicación
El script de arranque SHALL indicar a la aplicación que tiene un directorio de datos
montado, para que guarde la base de datos en él y no arranque en modo de demostración.

#### Scenario: Base de datos en el directorio de datos
- **GIVEN** la herramienta arrancada con el script de arranque
- **WHEN** se crea un encargo
- **THEN** la base de datos está en el directorio de datos del equipo y es del usuario que ejecutó el script
