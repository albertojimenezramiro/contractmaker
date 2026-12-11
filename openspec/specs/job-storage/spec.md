# job-storage Specification

## Purpose

Conservar los encargos sin que el diseñador tenga que guardar nada y sin perder ningún
cambio confirmado, ni al forzar el cierre ni al actualizar la herramienta (ADR-0016,
RF-4, RNF-7).

## Requirements

### Requirement: Guardado automático y duradero
Cada cambio confirmado en un encargo SHALL guardarse en el directorio de datos en una
sola transacción, sin ninguna acción de guardado del diseñador. Un cambio confirmado MUST
conservarse aunque el proceso se mate a la fuerza justo después o el equipo se apague
de golpe.

#### Scenario: Cierre forzado
- **GIVEN** un proceso que crea un encargo y confirma que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo está con todos sus datos

#### Scenario: Apagado del equipo
- **WHEN** se abre la base de datos
- **THEN** usa el diario clásico con `synchronous=EXTRA`, que confirma cada cambio en disco antes de volver

#### Scenario: Reinicio
- **GIVEN** un encargo creado con la herramienta
- **WHEN** se para la herramienta y se vuelve a arrancar con el mismo directorio de datos
- **THEN** el encargo aparece en la lista con los mismos datos

### Requirement: Esquema versionado con migraciones
La base de datos MUST guardar la versión de su esquema. Al arrancar, SHALL aplicarse en
orden cada migración pendiente, cada una en su transacción, después de hacer una copia de
la base de datos junto a ella. Si la base de datos tiene una versión mayor que la que
conoce la herramienta, MUST NOT arrancar.

#### Scenario: Directorio de datos nuevo
- **GIVEN** un directorio de datos vacío
- **WHEN** arranca la herramienta
- **THEN** crea la base de datos con el esquema de la versión 1

#### Scenario: Migración pendiente
- **GIVEN** una base de datos en la versión 1 con encargos y una migración a la versión 2
- **WHEN** arranca la herramienta
- **THEN** queda una copia de la base de datos en la versión 1 junto a ella, la base de datos pasa a la versión 2 y conserva los encargos

#### Scenario: Base de datos de una versión posterior
- **GIVEN** una base de datos en una versión mayor que la última que conoce la herramienta
- **WHEN** arranca la herramienta
- **THEN** no arranca y explica que la base de datos es de una versión posterior

### Requirement: Una sola instancia de cada encargo
Todas las pestañas abiertas SHALL trabajar sobre la misma instancia de cada encargo, de
modo que un cambio en una pestaña MUST NOT deshacer al guardar el cambio hecho en otra.

#### Scenario: Cambios en dos pestañas
- **GIVEN** el mismo encargo abierto en dos pestañas
- **WHEN** en una se cambia el cliente y en la otra el proyecto
- **THEN** al leer el encargo del directorio de datos, conserva los dos cambios

#### Scenario: Dos pestañas crean encargos
- **GIVEN** dos pestañas abiertas en la lista de encargos
- **WHEN** cada una crea un encargo
- **THEN** los dos encargos tienen números distintos y consecutivos, y los dos están en la lista

### Requirement: Modo de demostración
Si la aplicación arranca sin directorio de datos, SHALL usar una base de datos dentro del
contenedor y MUST avisar en la pantalla de que los datos no se conservan al parar la
herramienta (RNF-7).

#### Scenario: Arranque sin directorio de datos
- **GIVEN** la imagen de producción arrancada sin directorio de datos
- **WHEN** se abre la página de inicio
- **THEN** la herramienta funciona y muestra el aviso de que los datos no se conservan

### Requirement: Base de datos que no se puede usar
Si la base de datos no se puede abrir ni crear, o está dañada, la herramienta MUST NOT
arrancar y MUST decir en castellano qué fichero falla y qué hacer, sin mostrar un error
de Python.

#### Scenario: Base de datos dañada
- **GIVEN** un `contractmaker.sqlite3` que no es una base de datos
- **WHEN** arranca la herramienta
- **THEN** termina con código 1 y dice que la base de datos está dañada y que se recupere una copia, sin traza de Python

#### Scenario: Directorio de datos que no se puede usar
- **GIVEN** un directorio de datos en el que no se puede crear la base de datos
- **WHEN** arranca la herramienta
- **THEN** termina con código 1 y dice que compruebe el directorio de datos y sus permisos, sin traza de Python
