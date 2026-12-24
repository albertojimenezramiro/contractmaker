# configuration Specification

## Purpose

Obtener los datos del diseñador y los catálogos de ficheros que se editan fuera de la
herramienta, con unos de ejemplo para que funcione a la primera, y no arrancar con una
configuración incorrecta (ADR-0009, RF-33).

## Requirements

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

### Requirement: Respaldo por bloques
Los datos del diseñador y los catálogos SHALL tomarse cada uno entero del directorio
propio o del de ejemplo. Si el directorio propio tiene `disenador.toml`, MUST usarse ese
fichero con la `firma.png` del mismo directorio, nunca la de ejemplo. Si el directorio
propio tiene `catalogos.toml`, MUST usarse ese fichero. Cada bloque que se tome del
directorio de ejemplo cuando hay directorio propio MUST avisarse al arrancar.

#### Scenario: Solo datos del diseñador propios
- **GIVEN** un directorio propio con `disenador.toml` y `firma.png`, sin `catalogos.toml`
- **WHEN** arranca la herramienta
- **THEN** usa los datos y la firma propios y los catálogos de ejemplo

#### Scenario: Solo catálogos propios
- **GIVEN** un directorio propio con solo `catalogos.toml`
- **WHEN** arranca la herramienta
- **THEN** usa los catálogos propios y los datos y la firma de ejemplo

#### Scenario: Datos propios sin firma
- **GIVEN** un directorio propio con `disenador.toml` y sin `firma.png`
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, sin firma, y avisa de que no podrá generar el PDF hasta que haya una `firma.png` junto a `disenador.toml`

#### Scenario: Bloque tomado del ejemplo
- **GIVEN** un directorio propio sin `catalogos.toml`
- **WHEN** arranca la herramienta
- **THEN** usa los catálogos de ejemplo y avisa de que no hay `catalogos.toml` en el directorio propio

### Requirement: Directorio propio que no se puede usar
Si se indica un directorio propio que no existe, no es un directorio o no se puede leer,
la herramienta MUST NOT arrancar. Si un fichero del directorio propio no se puede
consultar, MUST tratarse como un error, nunca como ausente.

#### Scenario: Directorio propio que no existe
- **GIVEN** `CONTRACTMAKER_CONFIG_DIR` apunta a un directorio que no existe
- **WHEN** arranca la herramienta
- **THEN** no arranca y dice que el directorio de configuración propio no existe

#### Scenario: Fichero propio que no se puede consultar
- **GIVEN** un directorio propio con `disenador.toml` en el que no se puede consultar ese fichero
- **WHEN** arranca la herramienta
- **THEN** no arranca y dice que `disenador.toml` no se puede leer, en lugar de usar los datos de ejemplo

### Requirement: Cantidades exactas desde el fichero
Las tarifas del catálogo MUST leerse como cantidades decimales exactas, nunca como
números de coma flotante, tanto si se escriben con decimales como si se escriben como
enteros.

#### Scenario: Tarifa con decimales
- **GIVEN** una orden con `tarifa = 22.10`
- **WHEN** se carga el catálogo
- **THEN** su tarifa es exactamente 22,10 €

#### Scenario: Tarifa entera
- **GIVEN** una orden con `tarifa = 7`
- **WHEN** se carga el catálogo
- **THEN** su tarifa es exactamente 7,00 €

### Requirement: Validación al arrancar
Al arrancar, la configuración SHALL validarse antes de servir nada: sintaxis TOML, campos
obligatorios, códigos de categoría y de orden no repetidos, tipos de entregable con el
nombre corto no repetido, órdenes habituales no repetidas en un mismo tipo de entregable,
que cada orden empiece por el código de su categoría, que cada orden habitual exista,
tarifas no negativas con 2 decimales como mucho, y nombre, email e IBAN no vacíos. Si algo falla, la herramienta MUST NOT arrancar.

#### Scenario: Configuración válida
- **GIVEN** la configuración de ejemplo
- **WHEN** arranca la herramienta
- **THEN** arranca sin errores

#### Scenario: Orden habitual que no existe
- **GIVEN** un tipo de entregable cuyas órdenes habituales incluyen la `"140-199"`, que no está en ninguna categoría
- **WHEN** arranca la herramienta
- **THEN** no arranca e indica el fichero, el tipo de entregable y el código que no existe

#### Scenario: Tarifa con más de 2 decimales
- **GIVEN** una orden con `tarifa = 22.105`
- **WHEN** arranca la herramienta
- **THEN** no arranca e indica el fichero, la orden y que la tarifa admite como mucho 2 decimales

### Requirement: Mensajes de error comprensibles
Cada error de configuración MUST indicar en castellano el fichero, la línea si se conoce
y qué pasa. Un número escrito con coma decimal MUST dar un mensaje que explique que en
los ficheros se usa el punto.

#### Scenario: Error de sintaxis
- **GIVEN** un `catalogos.toml` con un error de sintaxis en la línea 12
- **WHEN** arranca la herramienta
- **THEN** no arranca y el mensaje nombra `catalogos.toml` y la línea 12

#### Scenario: Coma decimal
- **GIVEN** una orden con `tarifa = 22,10`
- **WHEN** arranca la herramienta
- **THEN** no arranca, el mensaje nombra el fichero y la línea, y explica que los decimales se escriben con punto (`22.10`)

### Requirement: Tipos de documentación sin repetir
Dos tipos de documentación del catálogo MUST NOT tener la misma descripción, porque es lo
único que los distingue. Si se repite, la herramienta MUST NOT arrancar y SHALL indicar en
castellano el fichero y qué tipos la repiten (RF-12, RF-33).

#### Scenario: Descripción de documentación repetida
- **GIVEN** un `catalogos.toml` cuyo tercer tipo de documentación tiene la misma descripción que el primero
- **WHEN** arranca la herramienta
- **THEN** no arranca e indica el fichero y que el tipo de documentación n.º 3 repite la descripción del n.º 1

### Requirement: Firma propia que no se puede usar
Al arrancar, la `firma.png` que acompaña a los datos del diseñador SHALL comprobarse entera, no solo
su principio. Si no es una imagen PNG válida y completa, si tiene más de 178.956.970 píxeles o si está en
grises de 16 bits, la herramienta
MUST arrancar igualmente, sin usar la firma de ejemplo, y MUST avisar en castellano de qué fichero es,
qué le pasa y que no se podrá generar el PDF hasta cambiarlo y reiniciar (RF-30, RF-33, RNF-10).

#### Scenario: Firma que no es un PNG válido
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` que está vacía, es un JPG con el nombre cambiado o es un PNG cortado a la mitad
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` no es una imagen PNG válida y de que no se podrá generar el PDF hasta cambiarla y reiniciar la herramienta

#### Scenario: Firma demasiado grande
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida de 20000 × 10000 píxeles
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` es demasiado grande y de que no se podrá generar el PDF hasta reducirla y reiniciar la herramienta

#### Scenario: Firma en grises de 16 bits
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida en grises de 16 bits
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` está en grises de 16 bits y de que no se podrá generar el PDF hasta guardarla en 8 bits y reiniciar la herramienta

#### Scenario: Firma válida de cualquier tamaño
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida de 360 × 120, 4000 × 1000 o 600 × 1200 píxeles
- **WHEN** arranca la herramienta
- **THEN** arranca con esa firma y sin ningún aviso sobre ella
