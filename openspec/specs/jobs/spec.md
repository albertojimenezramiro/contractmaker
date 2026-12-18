# jobs Specification

## Purpose

Crear encargos, conocer su estado y verlos en una lista. En I0 es una porción mínima;
E1 completa la creación y la lista (RF-1, RF-5, RF-6).

## Requirements

### Requirement: Crear un encargo con cliente, proyecto y fecha de comienzo
La página de inicio SHALL permitir crear un encargo con el cliente, el proyecto y la
fecha de comienzo, y cualquiera de los tres puede quedar vacío. Los espacios del
principio y del final de cada dato MUST quitarse, así que un dato formado solo por
espacios cuenta como vacío. El encargo nuevo MUST recibir su número de contrato y
quedar «en preparación», y el diseñador SHALL ver ese número al crearlo, sin buscarlo
(RF-1, RF-2).

#### Scenario: Crear un encargo
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027
- **THEN** existe el encargo con el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho» y la fecha de comienzo 5 de febrero de 2027, en preparación

#### Scenario: El diseñador ve el número que le corresponde al crearlo
- **GIVEN** que no hay ningún encargo y es 2026
- **WHEN** el diseñador crea un encargo
- **THEN** ve en pantalla «Encargo 20260025 creado»

#### Scenario: Se puede crear solo con el cliente
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo solo con el cliente «Interiorismos García»
- **THEN** existe el encargo 20260025 de «Interiorismos García», sin proyecto ni fecha de comienzo
- **AND** aparece en la lista de encargos

#### Scenario: Cliente vacío
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo sin cliente, sin proyecto y sin fecha de comienzo
- **THEN** existe el encargo 20260025 con el cliente, el proyecto y la fecha de comienzo vacíos

#### Scenario: Un dato de solo espacios cuenta como vacío
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con un cliente, un proyecto y una fecha de comienzo formados solo por espacios
- **THEN** existe el encargo 20260025 con el cliente, el proyecto y la fecha de comienzo vacíos

#### Scenario: Se quitan los espacios de los extremos
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con el cliente «  Interiorismos García » y el proyecto «Reforma  para baño estrecho »
- **THEN** existe el encargo con el cliente «Interiorismos García» y el proyecto «Reforma  para baño estrecho», con los espacios de dentro tal como se escribieron

#### Scenario: El formulario queda listo para el siguiente encargo
- **GIVEN** que el diseñador acaba de crear un encargo con los tres datos
- **WHEN** termina la creación
- **THEN** los tres campos del formulario quedan vacíos

### Requirement: Lista de encargos
La página de inicio SHALL mostrar todos los encargos con su número de contrato, cliente,
proyecto, importe total («1.234,56 €»), la fecha del último PDF («dd/mm/aaaa», o «sin
generar» si no hay) y su estado, del número más alto al más bajo, sin paginar. Un dato
vacío MUST verse en blanco y un texto largo MUST verse entero (RF-5, RNF-6, RNF-10).

#### Scenario: Cada encargo muestra sus seis datos sin abrirlo
- **GIVEN** que existe el encargo 20260031 de «Interiorismos García», con el proyecto «Reforma para baño estrecho», sin entregables y sin PDF generado
- **WHEN** el diseñador abre la lista de encargos
- **THEN** la fila del encargo muestra: 20260031, «Interiorismos García», «Reforma para baño estrecho», «0,00 €», «sin generar» y «en preparación»

#### Scenario: Tres encargos
- **GIVEN** que existen los encargos 20260031, 20260032 y 20270033
- **WHEN** el diseñador abre la lista de encargos
- **THEN** aparecen en el orden 20270033, 20260032 y 20260031

#### Scenario: El estado se ve en castellano
- **GIVEN** que existen el encargo 20260031, en preparación, y el 20260032, con «PDF generado»
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el estado del 20260031 es «en preparación» y el del 20260032, «PDF generado»

#### Scenario: Encargo recién creado
- **WHEN** se crea un encargo desde la página de inicio
- **THEN** aparece en la lista sin recargar la página

#### Scenario: La lista tiene los 500 encargos en 2 segundos o menos
- **GIVEN** que existen 500 encargos
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en 2 segundos o menos están en la lista los 500 encargos, cada uno con sus seis datos, aunque haya que desplazarse para verlos todos

#### Scenario: Un dato vacío se ve en blanco
- **GIVEN** que existe el encargo 20260031, sin cliente y sin proyecto
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en ese encargo, las casillas del cliente y del proyecto aparecen en blanco, sin ningún texto
- **AND** se ven igualmente su número, «0,00 €», «sin generar» y «en preparación»

#### Scenario: Un encargo creado en otra pestaña aparece al volver a cargar la lista
- **GIVEN** que la herramienta está abierta en dos pestañas y la lista solo tiene el encargo 20260031
- **WHEN** el diseñador crea en una pestaña el encargo 20260032 y, después, vuelve a cargar la lista en la otra pestaña
- **THEN** la lista de la segunda pestaña muestra el 20260032 y el 20260031

#### Scenario: Los nombres largos se ven enteros
- **GIVEN** que existe un encargo cuyo proyecto tiene 150 caracteres
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el proyecto se ve entero, en varias líneas si hace falta, sin recortar

### Requirement: Bloqueo con «PDF generado»
Un encargo con «PDF generado» MUST rechazar cualquier cambio, venga de donde venga la
orden, hasta que se vuelva a poner en preparación (RF-40).

#### Scenario: Cambio en un encargo con PDF generado
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se intenta cambiar su cliente
- **THEN** se rechaza con un error y el cliente no cambia

#### Scenario: Volver a poner en preparación
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se vuelve a poner en preparación y se cambia su cliente
- **THEN** el cambio se acepta

### Requirement: Solo fechas de comienzo válidas
La fecha de comienzo MUST escribirse como «dd/mm/aaaa», con el día antes que el mes, y
SHALL aceptarse solo si existe en el calendario; una fecha anterior a hoy es válida. Si
no es válida, el diseñador MUST ver debajo del campo, en castellano, que la fecha no
existe y cómo se escribe, al salir del campo y al intentar crear el encargo, y el encargo MUST NOT crearse hasta que la corrija o la deje
vacía (RF-43).

#### Scenario: Una fecha que no existe no se acepta
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador intenta crear un encargo con la fecha de comienzo «31/02/2027»
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa»
- **AND** no se crea ningún encargo

#### Scenario: Un texto que no es una fecha no se acepta
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador intenta crear un encargo con la fecha de comienzo «mañana»
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa»
- **AND** no se crea ningún encargo

#### Scenario: El aviso sale al salir del campo
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador escribe «31/02/2027» en la fecha de comienzo y sale del campo
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa» debajo del campo, sin haber pulsado «Crear encargo»
- **AND** el campo conserva «31/02/2027»

#### Scenario: Corregida la fecha, el encargo se crea
- **GIVEN** que el diseñador ha intentado crear un encargo con la fecha «31/02/2027» y ha visto el aviso
- **WHEN** cambia la fecha a «28/02/2027» y crea el encargo
- **THEN** existe el encargo con la fecha de comienzo 28 de febrero de 2027 y el aviso desaparece

#### Scenario: Se acepta una fecha anterior a hoy
- **GIVEN** que hoy es 12/12/2026
- **WHEN** el diseñador crea un encargo con la fecha de comienzo 01/12/2026
- **THEN** existe el encargo con la fecha de comienzo 1 de diciembre de 2026, sin ningún aviso

#### Scenario: El día va antes que el mes
- **WHEN** se interpretan las fechas «05/02/2027» y «13/02/2027»
- **THEN** son el 5 y el 13 de febrero de 2027

#### Scenario: 29 de febrero de un año no bisiesto
- **WHEN** se interpreta la fecha «29/02/2027»
- **THEN** se rechaza porque no existe, y «29/02/2028» se acepta

### Requirement: Aviso si el encargo no se ha guardado
Si el encargo no se puede guardar, el diseñador MUST ver en pantalla, en castellano, un
aviso de que el encargo no se ha guardado y qué puede hacer, que se queda hasta el
siguiente intento. El formulario MUST conservar lo escrito, el encargo MUST NOT aparecer
en la lista y el detalle técnico SHALL ir solo al registro (RNF-7, RNF-10).

#### Scenario: Si no se puede guardar, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador crea un encargo de «Interiorismos García»
- **THEN** ve «No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el encargo no aparece en la lista de encargos
- **AND** el campo del cliente sigue teniendo «Interiorismos García»

### Requirement: Lista vacía
Sin encargos, en el sitio de la lista el diseñador SHALL ver «Todavía no hay encargos.
Crea el primero con el formulario de arriba.», que remite al formulario de crear un
encargo de la misma página. Al crear el primer encargo, el aviso MUST desaparecer y la
lista mostrarlo, sin recargar la página (RF-6).

#### Scenario: Sin encargos, la lista lo indica y ofrece crear uno
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador abre la lista de encargos
- **THEN** ve «Todavía no hay encargos. Crea el primero con el formulario de arriba.»
- **AND** el formulario para crear un encargo está en la misma página, encima del aviso

#### Scenario: Al crear el primer encargo, la lista deja de estar vacía
- **GIVEN** que no hay ningún encargo y es 2026
- **WHEN** el diseñador crea desde la lista vacía un encargo de «Interiorismos García»
- **THEN** el aviso de que no hay encargos desaparece
- **AND** la lista muestra el encargo 20260025 de «Interiorismos García»

### Requirement: Fecha del último PDF
Cada encargo SHALL tener la fecha de su último PDF generado, vacía mientras no se haya
generado ninguno (RF-5). Hasta que se generen PDF (E3), la fecha MUST NOT guardarse: un
encargo leído de los datos guardados la tiene siempre vacía.

#### Scenario: Un encargo nuevo no tiene PDF
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo
- **THEN** el encargo no tiene fecha del último PDF
