## ADDED Requirements

### Requirement: El plazo de cambios acordado se conserva
El plazo de cambios acordado de un encargo, y que no lo tenga, SHALL guardarse con él, sea o no urgente,
y recuperarse igual al abrirlo (RF-20, RF-4, RNF-7).

#### Scenario: Poner y quitar el plazo de cambios acordado se conserva
- **GIVEN** un encargo no urgente ya guardado sin plazo de cambios acordado
- **WHEN** se le pone un plazo de 7 días y se guarda, y después se quita y se vuelve a guardar
- **THEN** al leerlo del directorio de datos después de cada guardado, primero tiene 7 días y después ninguno

#### Scenario: El plazo de cambios acordado se guarda aunque el encargo pase a urgente
- **GIVEN** un encargo no urgente guardado con un plazo de cambios acordado de 7 días
- **WHEN** se marca como urgente y se guarda
- **THEN** al leerlo del directorio de datos, es urgente y conserva los 7 días

#### Scenario: Cierre forzado después de acordar el plazo de cambios
- **GIVEN** un proceso que acaba de poner un plazo de cambios de 7 días en un encargo no urgente ya guardado y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo tiene 7 días acordados

## MODIFIED Requirements

### Requirement: Esquema versionado con migraciones
La base de datos MUST guardar la versión de su esquema. Al arrancar, SHALL aplicarse en
orden cada migración pendiente, cada una en su transacción, después de hacer una copia de
la base de datos junto a ella. Si la base de datos tiene una versión mayor que la que
conoce la herramienta, MUST NOT arrancar.

#### Scenario: Directorio de datos nuevo
- **GIVEN** un directorio de datos vacío
- **WHEN** arranca la herramienta
- **THEN** crea la base de datos con el esquema de la última versión, la 9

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

#### Scenario: Base de datos anterior al plazo acordado
- **GIVEN** una base de datos en la versión 7 con el encargo 20260025 de «Interiorismos García», urgente, con un entregable con 8 horas en la 140-110
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 7 junto a ella, y el encargo conserva sus datos y sigue urgente, sin plazo acordado

#### Scenario: Base de datos anterior al plazo de cambios acordado
- **GIVEN** una base de datos en la versión 8 con el encargo 20260025 de «Interiorismos García», con un entregable con 8 horas en la 140-110 y un plazo de realización acordado de 3 días
- **WHEN** arranca la herramienta
- **THEN** queda una copia en la versión 8 junto a ella, y el encargo conserva sus datos y su plazo de realización acordado, sin plazo de cambios acordado
