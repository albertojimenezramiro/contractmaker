# Spec Delta

## MODIFIED Requirements

### Requirement: Guardado automático y duradero
Cada cambio confirmado en un encargo SHALL guardarse en el directorio de datos en una
sola transacción, sin ninguna acción de guardado del diseñador. Un cambio confirmado MUST
conservarse aunque el proceso se mate a la fuerza justo después o el equipo se apague
de golpe.

#### Scenario: Cierre forzado
- **GIVEN** un proceso que acaba de crear el encargo 20260025 de «Interiorismos García», con el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027, y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260025 está en la lista de encargos con ese cliente y ese proyecto
- **AND** conserva la fecha de comienzo 05/02/2027

#### Scenario: Apagado del equipo
- **WHEN** se abre la base de datos
- **THEN** usa el diario clásico con `synchronous=EXTRA`, que confirma cada cambio en disco antes de volver

#### Scenario: Reinicio
- **GIVEN** un encargo creado con la herramienta
- **WHEN** se para la herramienta y se vuelve a arrancar con el mismo directorio de datos
- **THEN** el encargo aparece en la lista con los mismos datos

#### Scenario: Un cambio de la fecha de comienzo se conserva
- **GIVEN** un encargo guardado con la fecha de comienzo 05/02/2027
- **WHEN** se cambia la fecha a 13/02/2027 y se guarda el encargo, y después se vacía y se vuelve a guardar
- **THEN** al leerlo del directorio de datos tiene primero la fecha 13/02/2027 y después ninguna

#### Scenario: Cierre forzado después de un cambio
- **GIVEN** un proceso que acaba de cambiar a «Reforma para baño estrecho» el proyecto del encargo 20260031, que ya estaba guardado, y ha confirmado que el cambio se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260031 tiene el proyecto «Reforma para baño estrecho»

### Requirement: Una sola instancia de cada encargo
Todas las pestañas abiertas SHALL trabajar sobre la misma instancia de cada encargo, de
modo que un cambio en una pestaña MUST NOT deshacer al guardar el cambio hecho en otra.

#### Scenario: Cambios en dos pestañas
- **GIVEN** el mismo encargo abierto en dos pestañas
- **WHEN** en una se cambia el cliente y en la otra el proyecto
- **THEN** al leer el encargo del directorio de datos, conserva los dos cambios

#### Scenario: Dos pestañas crean encargos
- **GIVEN** que existe el encargo 20260040 y la herramienta está abierta en dos pestañas
- **WHEN** el diseñador crea un encargo en cada pestaña
- **THEN** uno recibe el 20260041 y el otro el 20260042, y los dos están en la lista

#### Scenario: Una pestaña con un dato antiguo no lo devuelve
- **GIVEN** el encargo 20260031 de «Interiorismos Garcia» abierto en dos pestañas, y que en la primera se ha corregido el cliente a «Interiorismos García»
- **WHEN** en la segunda, que sigue mostrando «Interiorismos Garcia», el diseñador sale del campo del cliente sin cambiarlo y después cambia el proyecto a «Reforma para baño estrecho»
- **THEN** al leer el encargo del directorio de datos, el cliente es «Interiorismos García» y el proyecto, «Reforma para baño estrecho»
