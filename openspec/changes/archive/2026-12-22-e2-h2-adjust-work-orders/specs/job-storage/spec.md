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

#### Scenario: Los entregables se conservan con su orden y su nota
- **GIVEN** un encargo guardado con tres entregables, dos del mismo tipo con notas distintas y uno sin nota
- **WHEN** se lee del directorio de datos
- **THEN** tiene los tres entregables en el mismo orden, cada uno con su nombre corto, su descripción y su nota

#### Scenario: Cierre forzado después de anotar un entregable
- **GIVEN** un proceso que acaba de añadir al encargo 20260031 un entregable «Perspectiva peatonal interior» con la nota «Vista de zona de baño», y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260031 tiene ese entregable con esa nota

#### Scenario: Los entregables no dependen del catálogo
- **GIVEN** un encargo guardado con un entregable «Perspectiva peatonal interior»
- **WHEN** ese tipo se cambia o se borra del catálogo y la herramienta se reinicia
- **THEN** el entregable conserva el nombre corto y la descripción que tenía al añadirse

#### Scenario: La documentación se conserva con su orden
- **GIVEN** un encargo guardado con tres documentos, añadidos en un orden distinto al del catálogo
- **WHEN** se lee del directorio de datos, al abrirlo o al listar los encargos
- **THEN** tiene los tres documentos en el orden del catálogo, cada uno con su descripción

#### Scenario: Un documento añadido después de leer el encargo queda en su sitio
- **GIVEN** un encargo leído del directorio de datos que pide el primer y el tercer tipo del catálogo
- **WHEN** se le añade el segundo y se guarda
- **THEN** al volver a leerlo, los pide en el orden primero, segundo y tercero

#### Scenario: Cierre forzado después de añadir un documento
- **GIVEN** un proceso que acaba de añadir al encargo 20260031 el documento «Plano arquitectónico ortogonal de planta…», y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo 20260031 pide ese documento

#### Scenario: Las órdenes de cada entregable se conservan con sus horas
- **GIVEN** un encargo guardado con dos «Perspectiva peatonal interior», la primera con 0,7 horas en la 140-108 y 8 en la 140-110 y la segunda sin horas
- **WHEN** se lee del directorio de datos, al abrirlo o al listar los encargos
- **THEN** cada entregable tiene sus órdenes de la 140-100 a la 140-111, con la descripción y la tarifa con las que entraron en el encargo
- **AND** la primera tiene 0,7 horas en la 140-108 y 8 en la 140-110, exactas, y la segunda no tiene horas

#### Scenario: Las órdenes no dependen del catálogo
- **GIVEN** un encargo guardado con una «Perspectiva peatonal interior» cuya 140-100 entró a 22,00 €/h
- **WHEN** la 140-100 se cambia, se borra o se pone en otro lugar del catálogo y la herramienta se reinicia
- **THEN** la 140-100 de ese entregable conserva la descripción y la tarifa de 22,00 €/h con las que entró, y su lugar hasta que se añade otro entregable con esa orden

#### Scenario: Cierre forzado después de escribir unas horas
- **GIVEN** un proceso que acaba de poner 8 horas en la 140-110 de un entregable del encargo 20260031, y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, la 140-110 de ese entregable tiene 8 horas

#### Scenario: La documentación no depende del catálogo
- **GIVEN** un encargo guardado que pide «Plano arquitectónico ortogonal de planta…»
- **WHEN** ese tipo se cambia o se borra del catálogo y la herramienta se reinicia
- **THEN** el encargo pide ese documento con la descripción que tenía al añadirse

#### Scenario: Cierre forzado después de añadir y quitar órdenes
- **GIVEN** un proceso que acaba de añadir la 130-102 con 0,2 horas a un entregable del encargo 20260031 y de quitarle la 140-109, y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el entregable tiene la 130-102 con 0,2 horas y no tiene la 140-109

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

#### Scenario: Dos pestañas añaden entregables
- **GIVEN** el encargo 20260031, sin entregables, abierto en dos pestañas
- **WHEN** el diseñador añade un entregable en cada pestaña
- **THEN** al leer el encargo del directorio de datos, tiene los dos entregables

#### Scenario: Una pestaña anota un entregable que se ha quitado en otra
- **GIVEN** el encargo 20260031, con dos entregables «Perspectiva peatonal interior», abierto en dos pestañas, y que en la primera se ha quitado el primer entregable
- **WHEN** en la segunda, que todavía muestra los dos, el diseñador escribe una nota en el que ya no está y sale del campo
- **THEN** ese entregable desaparece también de la segunda pestaña
- **AND** al leer el encargo del directorio de datos, solo tiene el otro entregable, con la nota que tenía

#### Scenario: Dos pestañas añaden documentos
- **GIVEN** el encargo 20260031, sin documentación, abierto en dos pestañas
- **WHEN** el diseñador marca el plano de planta en una y el de alzado en la otra
- **THEN** al leer el encargo del directorio de datos, pide los dos documentos

#### Scenario: Una pestaña añade un documento que ya se añadió en otra
- **GIVEN** el encargo 20260031, sin documentación, abierto en dos pestañas, y que en la primera se ha marcado el plano de planta
- **WHEN** en la segunda, que todavía lo muestra sin marcar, el diseñador lo marca
- **THEN** la casilla queda marcada
- **AND** al leer el encargo del directorio de datos, lo pide una sola vez

#### Scenario: Una pestaña quita un documento que ya se quitó en otra
- **GIVEN** el encargo 20260031, que pide los planos de planta y de alzado, abierto en dos pestañas, y que en la primera se ha desmarcado el de planta
- **WHEN** en la segunda, que todavía lo muestra marcado, el diseñador lo desmarca
- **THEN** la casilla queda sin marcar
- **AND** al leer el encargo del directorio de datos, solo pide el de alzado

#### Scenario: Dos pestañas escriben horas en órdenes distintas
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior» sin horas, abierto en dos pestañas
- **WHEN** el diseñador escribe 8 horas en la 140-110 en una pestaña y 0,5 en la 140-111 en la otra
- **THEN** al leer el encargo del directorio de datos, el entregable tiene las dos horas

#### Scenario: Dos pestañas escriben horas en la misma orden
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior» sin horas, abierto en dos pestañas
- **WHEN** el diseñador escribe 8 horas en la 140-110 en una pestaña y, después, 7 en la misma orden en la otra
- **THEN** al leer el encargo del directorio de datos, la 140-110 tiene 7 horas

#### Scenario: Una pestaña con unas horas antiguas no las devuelve
- **GIVEN** el encargo 20260031 abierto en dos pestañas, y que en la primera se han puesto 8 horas en la 140-110 de un entregable que la segunda todavía muestra sin horas
- **WHEN** en la segunda el diseñador entra en el campo de esa orden y sale sin cambiarlo
- **THEN** al leer el encargo del directorio de datos, la 140-110 tiene 8 horas

#### Scenario: Una pestaña escribe horas en un entregable que se ha quitado en otra
- **GIVEN** el encargo 20260031, con dos «Perspectiva peatonal interior», abierto en dos pestañas, y que en la primera se ha quitado el primer entregable
- **WHEN** en la segunda, que todavía muestra los dos, el diseñador escribe horas en una orden del que ya no está y sale del campo
- **THEN** ese entregable desaparece también de la segunda pestaña
- **AND** al leer el encargo del directorio de datos, solo tiene el otro entregable, con las horas que tenía

#### Scenario: Una pestaña se pone al día con las horas escritas en otra
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior» sin horas, abierto en dos pestañas, y que en la primera se han puesto 8 horas en la 140-110
- **WHEN** en la segunda, que todavía la muestra sin horas, el diseñador añade la 150-102 o escribe las horas de otra orden
- **THEN** la segunda muestra en la 140-110 8 horas y 56,00 €, y un importe del entregable que es la suma de sus filas
- **AND** lo que tiene escrito sin guardar en otra fila no cambia

#### Scenario: Dos pestañas añaden la misma orden
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior», abierto en dos pestañas, y que en la primera se le ha añadido la 150-102
- **WHEN** en la segunda, que todavía no la muestra, el diseñador le añade la 150-102
- **THEN** la segunda muestra la 150-102 una sola vez
- **AND** al leer el encargo del directorio de datos, el entregable tiene la 150-102 una sola vez

#### Scenario: Una pestaña quita una orden que ya se quitó en otra
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior», abierto en dos pestañas, y que en la primera se le ha quitado la 140-109
- **WHEN** en la segunda, que todavía la muestra, el diseñador quita la 140-109
- **THEN** la 140-109 desaparece también de la segunda pestaña, sin error
- **AND** al leer el encargo del directorio de datos, el entregable conserva sus demás órdenes, con sus horas

#### Scenario: Una pestaña escribe horas en una orden que se ha quitado en otra
- **GIVEN** el encargo 20260031, con una «Perspectiva peatonal interior» con 0,5 horas en la 140-111, abierto en dos pestañas, y que en la primera se le ha quitado la 140-109
- **WHEN** en la segunda, que todavía la muestra, el diseñador escribe 0,2 horas en la 140-109 y sale del campo
- **THEN** la 140-109 desaparece también de la segunda pestaña, sin error
- **AND** al leer el encargo del directorio de datos, el entregable no tiene la 140-109 y la 140-111 conserva sus 0,5 horas
