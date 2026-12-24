# Spec Delta

## MODIFIED Requirements

### Requirement: Esquema versionado con migraciones
La base de datos MUST guardar la versión de su esquema. Al arrancar, SHALL aplicarse en
orden cada migración pendiente, cada una en su transacción, después de hacer una copia de
la base de datos junto a ella. Si la base de datos tiene una versión mayor que la que
conoce la herramienta, MUST NOT arrancar.

#### Scenario: Directorio de datos nuevo
- **GIVEN** un directorio de datos vacío
- **WHEN** arranca la herramienta
- **THEN** crea la base de datos con el esquema de la última versión, la 6

#### Scenario: Migración pendiente
- **GIVEN** una base de datos en la versión 1 con encargos y una migración a la versión 2
- **WHEN** arranca la herramienta
- **THEN** queda una copia de la base de datos en la versión 1 junto a ella, la base de datos pasa a la versión 2 y conserva los encargos

#### Scenario: Base de datos anterior a la fecha de comienzo
- **GIVEN** una base de datos en la versión 1 con el encargo 20260025 de «Interiorismos García» y el proyecto «Reforma para baño estrecho»
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 1 junto a ella, y el encargo 20260025 conserva su cliente y su proyecto, con la fecha de comienzo vacía

#### Scenario: Base de datos de una versión posterior
- **GIVEN** una base de datos en una versión mayor que la última que conoce la herramienta
- **WHEN** arranca la herramienta
- **THEN** no arranca y explica que la base de datos es de una versión posterior

#### Scenario: Base de datos anterior a los entregables
- **GIVEN** una base de datos en la versión 2 con el encargo 20260025 de «Interiorismos García» y la fecha de comienzo 05/02/2027
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 2 junto a ella, y el encargo 20260025 conserva sus datos, sin entregables

#### Scenario: Base de datos anterior a la documentación
- **GIVEN** una base de datos en la versión 3 con el encargo 20260025 de «Interiorismos García» y un entregable con la nota «Vista de zona de baño»
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 3 junto a ella, y el encargo 20260025 conserva sus datos y su entregable con la nota, sin documentación

#### Scenario: Base de datos anterior a las órdenes de trabajo
- **GIVEN** una base de datos en la versión 4 con el encargo 20260025 de «Interiorismos García», un entregable con la nota «Vista de zona de baño» y un documento
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 4 junto a ella, y el encargo 20260025 conserva sus datos, su documento y su entregable con la nota, sin órdenes de trabajo

#### Scenario: Base de datos anterior a la fecha del último PDF
- **GIVEN** una base de datos en la versión 5 con el encargo 20260025 de «Interiorismos García», un entregable con 8 horas en la 140-110 y un documento
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 5 junto a ella, y el encargo 20260025 conserva sus datos, su entregable con sus horas y su documento, «en preparación» y sin fecha del último PDF

## ADDED Requirements

### Requirement: El último PDF de un encargo se conserva
La fecha y el nombre del fichero del último PDF de un encargo SHALL guardarse con él, en la
misma transacción que su estado, y recuperarse iguales al abrirlo y al listar los encargos.
Un encargo sin PDF MUST leerse sin ninguno de los dos (RF-4, RF-5, RNF-7).

#### Scenario: La fecha y el nombre del último PDF se conservan
- **GIVEN** un encargo guardado con «PDF generado», del 01/02/2027 y con el fichero «20260031 - Interiorismos García.pdf»
- **WHEN** se lee del directorio de datos, al abrirlo o al listar los encargos
- **THEN** tiene «PDF generado», esa fecha y ese nombre de fichero

#### Scenario: Cierre forzado después de generar el PDF
- **GIVEN** un proceso que acaba de generar el contrato del encargo 20260031 el 01/02/2027, y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260031 tiene «PDF generado» y la fecha 01/02/2027
- **AND** el PDF está entero en el directorio de salida
