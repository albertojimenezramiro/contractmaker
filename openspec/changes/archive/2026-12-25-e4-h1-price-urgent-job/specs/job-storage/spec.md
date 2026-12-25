# Spec Delta

## ADDED Requirements

### Requirement: La urgencia de un encargo se conserva
La marca de urgente de un encargo SHALL guardarse con él, al crearlo y al cambiarlo, y
recuperarse igual al abrirlo y al listar los encargos (RF-13, RF-4, RNF-7).

#### Scenario: Marcar y desmarcar un encargo ya guardado se conserva
- **GIVEN** un encargo guardado que no es urgente
- **WHEN** se marca como urgente y se guarda, y después se desmarca y se vuelve a guardar
- **THEN** al leerlo del directorio de datos después de cada guardado, al abrirlo y al listar los encargos, primero es urgente y después no

#### Scenario: Cierre forzado después de marcar la urgencia
- **GIVEN** un proceso que acaba de marcar como urgente el encargo 20260031, que ya estaba guardado, y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260031 es urgente

## MODIFIED Requirements

### Requirement: Esquema versionado con migraciones
La base de datos MUST guardar la versión de su esquema. Al arrancar, SHALL aplicarse en
orden cada migración pendiente, cada una en su transacción, después de hacer una copia de
la base de datos junto a ella. Si la base de datos tiene una versión mayor que la que
conoce la herramienta, MUST NOT arrancar.

#### Scenario: Directorio de datos nuevo
- **GIVEN** un directorio de datos vacío
- **WHEN** arranca la herramienta
- **THEN** crea la base de datos con el esquema de la última versión, la 7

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

#### Scenario: Base de datos anterior a la urgencia
- **GIVEN** una base de datos en la versión 6 con el encargo 20260025 de «Interiorismos García», con un entregable con 8 horas en la 140-110, y otro con «PDF generado»
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 6 junto a ella, y los dos encargos conservan sus datos, su estado y su último PDF, sin ser urgentes
