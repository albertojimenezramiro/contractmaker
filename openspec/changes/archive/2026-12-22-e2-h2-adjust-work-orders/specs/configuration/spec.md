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
- **THEN** contiene las 29 órdenes de la plantilla de presupuesto, en sus 7 categorías y en este orden: la 100 «Misc», con la 100-100; la 110 «Presupuestos y contratos», con la 110-100 y la 110-101; la 120 «Reuniones, citas, llamadas con clientes», de la 120-100 a la 120-102; la 130 «Modelado arquitectónico e interiorismo», de la 130-100 a la 130-103; la 140 «Imagen estática, render», de la 140-100 a la 140-111; la 150 «Modelado de mobiliario», de la 150-100 a la 150-104, y la 160 «Documentación técnica», con la 160-100 y la 160-101
- **AND** cada orden tiene el código, la descripción y la tarifa de la plantilla
- **AND** contiene los 8 tipos de entregable, con las órdenes de la 140-100 a la 140-111 como órdenes habituales, y los 6 tipos de documentación

#### Scenario: Los 8 tipos de entregable de la plantilla
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** sus tipos de entregable son, en este orden, «Perspectiva peatonal exterior», «Perspectiva peatonal interior», «Perspectiva peatonal interior con iluminación diurna», «Perspectiva peatonal interior con iluminación artificial nocturna», «Perspectiva peatonal interior con iluminación diurna y artificial», «Perspectiva peatonal exterior con iluminación diurna», «Perspectiva peatonal exterior con iluminación nocturna» y «Perspectiva de planta con corte superior»
- **AND** la descripción de cada uno es la de la plantilla de tipos de entregables, salvo que la de la «Perspectiva peatonal interior con iluminación artificial nocturna» dice «*.JPG», como las demás

#### Scenario: Los 6 tipos de documentación de la plantilla
- **WHEN** se carga el `catalogos.toml` de ejemplo
- **THEN** sus tipos de documentación son, en este orden, «Plano arquitectónico ortogonal de planta…», «Plano arquitectónico ortogonal de alzado…», «Detalle de los materiales utilizados para el suelo, paredes y techo…», «Detalle de forma, medidas, materiales y colores de elementos de fontanería…», «Esquemas acotados con las medidas, forma, materiales y colores de todo el mobiliario específico…» y «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas»
- **AND** la descripción de cada uno es, entera, la de la plantilla de tipos de documentación
