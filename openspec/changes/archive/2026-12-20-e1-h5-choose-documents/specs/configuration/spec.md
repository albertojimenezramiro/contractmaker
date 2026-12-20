# Spec Delta

## ADDED Requirements

### Requirement: Tipos de documentación sin repetir
Dos tipos de documentación del catálogo MUST NOT tener la misma descripción, porque es lo
único que los distingue. Si se repite, la herramienta MUST NOT arrancar y SHALL indicar en
castellano el fichero y qué tipos la repiten (RF-12, RF-33).

#### Scenario: Descripción de documentación repetida
- **GIVEN** un `catalogos.toml` cuyo tercer tipo de documentación tiene la misma descripción que el primero
- **WHEN** arranca la herramienta
- **THEN** no arranca e indica el fichero y que el tipo de documentación n.º 3 repite la descripción del n.º 1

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
- **THEN** contiene la categoría 140 «Imagen estática, render» con sus órdenes de la 140-100 a la 140-111 y sus tarifas, los 8 tipos de entregable con esas órdenes como órdenes habituales, y los 6 tipos de documentación

#### Scenario: Los 8 tipos de entregable de la plantilla
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** sus tipos de entregable son, en este orden, «Perspectiva peatonal exterior», «Perspectiva peatonal interior», «Perspectiva peatonal interior con iluminación diurna», «Perspectiva peatonal interior con iluminación artificial nocturna», «Perspectiva peatonal interior con iluminación diurna y artificial», «Perspectiva peatonal exterior con iluminación diurna», «Perspectiva peatonal exterior con iluminación nocturna» y «Perspectiva de planta con corte superior»
- **AND** la descripción de cada uno es la de la plantilla de tipos de entregables, salvo que la de la «Perspectiva peatonal interior con iluminación artificial nocturna» dice «*.JPG», como las demás

#### Scenario: Los 6 tipos de documentación de la plantilla
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** sus tipos de documentación son, en este orden, «Plano arquitectónico ortogonal de planta…», «Plano arquitectónico ortogonal de alzado…», «Detalle de los materiales utilizados para el suelo, paredes y techo…», «Detalle de forma, medidas, materiales y colores de elementos de fontanería…», «Esquemas acotados con las medidas, forma, materiales y colores de todo el mobiliario específico…» y «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas»
- **AND** la descripción de cada uno es, entera, la de la plantilla de tipos de documentación
