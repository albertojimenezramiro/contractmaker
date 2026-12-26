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

### Requirement: Fallo al guardar un encargo
Si la base de datos no admite la escritura al crear o al guardar un encargo, la
operación MUST fallar con un error de encargo no guardado, sin el detalle técnico de la
base de datos, y MUST NOT dejar nada a medias: el encargo nuevo no existe y el que ya
existía conserva lo último que se guardó. Un encargo que no se ha podido crear MUST NOT
consumir su número de contrato.

#### Scenario: No se puede crear el encargo
- **GIVEN** que existe el encargo 20260025 y la base de datos no admite escrituras
- **WHEN** se crea un encargo
- **THEN** falla con el error de encargo no guardado y en la base de datos solo está el 20260025

#### Scenario: El número no se pierde
- **GIVEN** que crear un encargo acaba de fallar porque la base de datos no admitía escrituras
- **WHEN** la base de datos vuelve a admitirlas y se crea un encargo en 2026
- **THEN** recibe el 20260026

#### Scenario: No se puede guardar un cambio
- **GIVEN** el encargo 20260025 de «Interiorismos García» y una base de datos que no admite escrituras
- **WHEN** se cambia su cliente a «Estudio Pérez» y se guarda
- **THEN** falla con el error de encargo no guardado y en la base de datos sigue el cliente «Interiorismos García»

#### Scenario: Un fallo a mitad del guardado no deja nada a medias
- **GIVEN** el encargo 20260031 guardado con dos entregables con horas y dos documentos, y que se le han cambiado el cliente, los entregables, sus horas y la documentación
- **WHEN** se guarda y la base de datos falla después de haber escrito una parte
- **THEN** falla con el error de encargo no guardado
- **AND** en la base de datos siguen el cliente, los dos entregables con sus horas y los dos documentos anteriores

#### Scenario: Después de un fallo se puede volver a guardar
- **GIVEN** que guardar un encargo acaba de fallar, en cualquier punto, incluida la confirmación de la transacción
- **WHEN** la base de datos vuelve a admitir escrituras y se guarda el encargo
- **THEN** se guarda entero, con sus entregables, sus horas y su documentación

### Requirement: Las horas no pasan de un entregable a otro
Las horas guardadas de un entregable MUST quedarse en ese entregable al guardar el encargo,
también después de quitar otro, y la base de datos MUST rechazar unas horas cuyo
entregable, o cuya orden fijada en el encargo, no exista (RF-14, RNF-7).

#### Scenario: Quitar un entregable no mueve las horas de otro
- **GIVEN** un encargo guardado con tres «Perspectiva peatonal interior», con 1, 2 y 3 horas en la 140-110
- **WHEN** se quita el primero, se guarda, se añade otra sin horas y se vuelve a guardar
- **THEN** al leerlo del directorio de datos, los entregables tienen, en orden, 2 horas, 3 horas y ninguna

#### Scenario: Unas horas sin su entregable se rechazan
- **GIVEN** la base de datos de la herramienta
- **WHEN** se intenta guardar en ella, por fuera del repositorio, unas horas de un entregable que no existe, o de una orden que no está fijada en el encargo
- **THEN** la base de datos lo rechaza con un error de clave foránea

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

### Requirement: El plazo de realización acordado se conserva
El plazo acordado de un encargo, y que no lo tenga, SHALL guardarse con él, sea o no urgente, y
recuperarse igual al abrirlo (RF-38, RF-4, RNF-7).

#### Scenario: Poner y quitar el plazo acordado se conserva
- **GIVEN** un encargo urgente ya guardado sin plazo acordado
- **WHEN** se le pone un plazo de 3 días y se guarda, y después se quita y se vuelve a guardar
- **THEN** al leerlo del directorio de datos después de cada guardado, primero tiene 3 días y después ninguno

#### Scenario: El plazo acordado se guarda aunque el encargo deje de ser urgente
- **GIVEN** un encargo urgente guardado con un plazo acordado de 3 días
- **WHEN** se desmarca como urgente y se guarda
- **THEN** al leerlo del directorio de datos, no es urgente y conserva los 3 días

#### Scenario: Cierre forzado después de acordar el plazo
- **GIVEN** un proceso que acaba de poner un plazo de 3 días en un encargo urgente ya guardado y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL`
- **THEN** al abrir de nuevo el directorio de datos, el encargo tiene 3 días acordados

### Requirement: La tarifa pactada se conserva
La tarifa pactada de una orden SHALL guardarse con el encargo y recuperarse igual al abrirlo y al listar
los encargos (RF-16, RF-4, RNF-7).

#### Scenario: Cierre forzado después de cambiar una tarifa
- **GIVEN** un proceso que ha cambiado a 30 la tarifa de la 140-100 del encargo de referencia y ha confirmado que se ha guardado
- **WHEN** el proceso se mata con `SIGKILL` y se abre de nuevo el directorio de datos
- **THEN** el encargo tiene la 140-100 a 30,00 €/h y un total de 464,64 €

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
