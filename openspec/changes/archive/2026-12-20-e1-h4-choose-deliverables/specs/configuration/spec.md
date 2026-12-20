# Spec Delta

## MODIFIED Requirements

### Requirement: Configuración de ejemplo
El repositorio y la imagen SHALL incluir un directorio de configuración de ejemplo con
`disenador.toml` (nombre, email e IBAN ficticios), `firma.png` (una firma ficticia) y
`catalogos.toml`. Sin configuración propia, la herramienta MUST arrancar con esos datos.

#### Scenario: Arranque sin configurar nada
- **GIVEN** que no se indica ningún directorio de configuración propia
- **WHEN** arranca la herramienta
- **THEN** usa los datos del diseñador, la firma y los catálogos de ejemplo

#### Scenario: Catálogo de ejemplo
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** contiene la categoría 140 «Imagen estática, render» con sus órdenes de la 140-100 a la 140-111 y sus tarifas, los 8 tipos de entregable con esas órdenes como órdenes habituales, y dos tipos de documentación

#### Scenario: Los 8 tipos de entregable de la plantilla
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** sus tipos de entregable son, en este orden, «Perspectiva peatonal exterior», «Perspectiva peatonal interior», «Perspectiva peatonal interior con iluminación diurna», «Perspectiva peatonal interior con iluminación artificial nocturna», «Perspectiva peatonal interior con iluminación diurna y artificial», «Perspectiva peatonal exterior con iluminación diurna», «Perspectiva peatonal exterior con iluminación nocturna» y «Perspectiva de planta con corte superior»
- **AND** la descripción de cada uno es la de la plantilla de tipos de entregables, salvo que la de la «Perspectiva peatonal interior con iluminación artificial nocturna» dice «*.JPG», como las demás
