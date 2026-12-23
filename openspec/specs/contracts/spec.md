# contracts Specification

## Purpose

Obtener de un encargo su contrato en PDF, con el texto de la plantilla y los datos de ese
encargo, en el directorio de salida del diseñador, y no generarlo si saldría incompleto o
distinto de lo que se ve en pantalla (RF-22 a RF-26, RF-29, RF-33, RF-34, RF-36).

En estos scenarios, **el encargo de referencia** es el 20260031 de «Interiorismos García»,
proyecto «Reforma para baño estrecho», con comienzo el 05/02/2027, las horas del contrato
20240024 en tres entregables y dos tipos de documentación.

## Requirements

### Requirement: Datos del encargo en el contrato
El contrato SHALL mostrar, en los mismos sitios que la plantilla, el número, el cliente, el
proyecto, la fecha del contrato, el importe total, el anticipo, el último pago, la fecha de
comienzo, el plazo de realización, el plazo de cambios y la validez del presupuesto. Los
importes MUST ir como «1.234,56 €» y las fechas como «dd/mm/aaaa». MUST NOT quedar ningún
dato de la plantilla sin sustituir: si falta uno, el contrato no se genera (RF-24, RNF-10).

#### Scenario: El contrato lleva los datos del encargo
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato el 01/02/2027
- **THEN** el PDF muestra el número 20260031, el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho», la fecha 01/02/2027, un importe total de 448,18 €, un anticipo de 224,09 €, un último pago de 224,09 €, el comienzo el 05/02/2027, un plazo de realización de 5 días laborables y uno de cambios de 10 días laborables
- **AND** no queda ningún dato de la plantilla sin sustituir

#### Scenario: Un nombre con caracteres especiales sale tal como se escribió
- **GIVEN** el encargo de referencia, con el cliente «García & <Hijos>»
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF muestra «García & <Hijos>» en todos los sitios donde aparece el cliente, y el resto del texto no cambia

### Requirement: Datos del diseñador en el contrato
El contrato SHALL mostrar el nombre, el email y el IBAN del diseñador en todos los sitios
donde los lleva la plantilla. MUST tomarlos del fichero de datos del diseñador con el que
arrancó la herramienta, y MUST NOT tener ninguno escrito en el texto fijo (RF-24, RF-33).

#### Scenario: Los datos del diseñador salen de su fichero
- **GIVEN** que el diseñador ha cambiado el nombre, el email y el IBAN en su fichero y ha reiniciado la herramienta
- **WHEN** genera el contrato de un encargo completo
- **THEN** el PDF muestra los tres datos nuevos en todos los sitios donde aparecen, y ninguno de los anteriores

### Requirement: Entregables en el contrato
La cláusula de entregables SHALL tener un elemento por entregable del encargo, en el orden
en que se añadieron, con la descripción completa de su tipo seguida de su nota si la tiene
(RF-25, RF-9).

#### Scenario: Los entregables salen con su descripción completa y su nota, en su orden
- **GIVEN** que el encargo tiene tres entregables «Perspectiva peatonal interior con iluminación diurna y artificial»: el primero sin nota, el segundo con «Vista de zona de baño» y el tercero con «Vista de zona privada»
- **WHEN** el diseñador genera el contrato
- **THEN** la cláusula de entregables tiene tres elementos en ese orden, cada uno con la descripción completa de su tipo, y el segundo y el tercero terminan con su nota

### Requirement: Documentación en el contrato
La cláusula de documentación requerida SHALL tener un elemento por cada documento que pide el
encargo, con su descripción completa y en el orden del catálogo, y ninguno más (RF-26,
RF-12).

#### Scenario: Sale solo la documentación elegida, en el orden del catálogo
- **GIVEN** que el encargo pide dos tipos de documentación, añadidos en orden inverso al del catálogo
- **WHEN** el diseñador genera el contrato
- **THEN** la cláusula de documentación requerida contiene exactamente esos dos, con su descripción completa y en el orden del catálogo

### Requirement: Fecha y validez del contrato
La fecha del contrato SHALL ser el día en que se genera, en hora de España, y la validez del
presupuesto, esa fecha más 30 días naturales. La herramienta MUST NOT ofrecer ninguna forma
de escribir ninguna de las dos (RF-29, RF-35).

#### Scenario: La validez es de 30 días desde la fecha del contrato
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato el 01/02/2027
- **THEN** el PDF dice que el presupuesto es válido hasta el 03/03/2027
- **AND** la página del encargo no tiene ningún campo para la fecha del contrato ni para la validez

#### Scenario: La fecha del contrato es la de España
- **GIVEN** el encargo de referencia, con comienzo el 05/02/2027, y que en España son las 00:30 del 02/02/2027
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF muestra la fecha 02/02/2027 y la validez hasta el 04/03/2027

### Requirement: Texto fijo del contrato
El contrato SHALL llevar el texto de las condiciones particulares y generales de la plantilla
actual, palabra por palabra. Un encargo que no es urgente MUST NOT llevar la cláusula
«Urgencias» de las condiciones particulares; la de las generales sí va. La herramienta MUST
NOT ofrecer ninguna forma de cambiar ese texto (RF-24, RF-34).

#### Scenario: El texto fijo es el de la plantilla y no se puede cambiar
- **GIVEN** el encargo de referencia, que no es urgente
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF contiene las condiciones particulares y generales con el texto de la plantilla actual, sin la cláusula «Urgencias» en las particulares
- **AND** la página del encargo no tiene ningún campo con texto del contrato

### Requirement: Los plazos concuerdan con su número de días
El texto que acompaña a cada plazo MUST concordar con su número de días. Es la única
variación del texto de la plantilla (RF-24).

#### Scenario: Un plazo de un solo día se escribe en singular
- **GIVEN** que el encargo tiene 8 horas en total
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF dice que el tiempo de realización es de «1 día laborable, que empezará a contar», y el de cambios, de «2 días laborables, que empezarán a contar»

### Requirement: Logotipo en el contrato
La primera página SHALL llevar en la cabecera el logotipo de 3DMagister de la plantilla, que
es fijo, entero y con sus proporciones (RF-24).

#### Scenario: El contrato lleva el logotipo
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** la cabecera de la primera página muestra el logotipo de 3DMagister de la plantilla, entero y sin deformar

### Requirement: Contrato sin defectos de maquetación
El contrato MUST NOT tener texto fuera de los márgenes ni un título de cláusula solo al final
de una página, con encargos de 1 a 10 entregables y notas de hasta 140 caracteres, aunque el
cliente, el proyecto o una nota sean una sola palabra larga (RNF-4).

#### Scenario: El contrato no tiene defectos de maquetación
- **GIVEN** un encargo con 1 entregable y otro con 10, todos con notas de 140 caracteres, los 6 tipos de documentación y un cliente y un proyecto de 100 caracteres
- **WHEN** el diseñador genera los dos contratos
- **THEN** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página

### Requirement: El PDF queda en el directorio de salida
El contrato SHALL quedar en el directorio de salida como «<número> - <cliente>.pdf», completo
y del usuario del equipo. Un PDF a medio escribir MUST NOT quedar nunca con ese nombre. La
herramienta MUST NOT enviarlo ni ofrecer un enlace para compartirlo (RF-23, RF-36).

#### Scenario: El PDF queda en el directorio de salida, con el número y el cliente
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** en el directorio de salida está «20260031 - Interiorismos García.pdf», que se puede abrir, copiar y borrar desde su usuario del equipo
- **AND** ve «PDF generado: 20260031 - Interiorismos García.pdf»
- **AND** la página no tiene ninguna forma de enviarlo ni de compartirlo

### Requirement: Nombre del fichero válido en cualquier equipo
En el nombre del fichero, cada uno de los caracteres `/ \ : * ? " < > |` del cliente MUST
sustituirse por «-». Si el nombre no cabe en 255 bytes, SHALL recortarse el final del
cliente, sin partir ningún carácter. En el contrato, el cliente MUST salir entero y tal como
se escribió (RF-23). Límite: un carácter que sus fuentes no tienen (chino, emoji) sale en
blanco, sin aviso.

#### Scenario: Caracteres que no valen en un nombre de fichero
- **GIVEN** que el cliente del encargo 20260031 es «Pérez/Hijos» o «Estudio: Norte?»
- **WHEN** el diseñador genera el contrato
- **THEN** el fichero se llama, respectivamente, «20260031 - Pérez-Hijos.pdf» o «20260031 - Estudio- Norte-.pdf»
- **AND** el contrato muestra el nombre del cliente tal como se escribió

#### Scenario: Un cliente demasiado largo se recorta en el nombre del fichero
- **GIVEN** que el cliente del encargo 20260031 es un nombre de 300 letras, algunas con tilde
- **WHEN** el diseñador genera el contrato
- **THEN** el fichero se llama «20260031 - », seguido del principio del nombre y de «.pdf», y ocupa 255 bytes como mucho
- **AND** el contrato muestra las 300 letras

### Requirement: Aviso si el contrato no se ha podido guardar
Si el PDF no se puede escribir, o el encargo no se puede guardar después, el diseñador MUST
ver un aviso de que el contrato no se ha generado y de qué directorio debe comprobar. El
encargo MUST seguir «en preparación», con la fecha del último PDF que tenía, en todas las
ventanas y en lo guardado, y SHALL poder editarse y volver a intentarse (RF-23, RF-40,
RNF-10).

#### Scenario: Si no se puede guardar el PDF, se avisa
- **GIVEN** el encargo de referencia y que no se puede escribir en el directorio de salida
- **WHEN** el diseñador genera el contrato
- **THEN** ve «El contrato no se ha generado, porque no se ha podido guardar el PDF. Comprueba que se puede escribir en el directorio de salida.»
- **AND** el encargo sigue «en preparación» y «sin generar», y se puede editar

#### Scenario: Si no se puede guardar el encargo, tampoco queda bloqueado
- **GIVEN** el encargo de referencia y que el directorio de datos no admite escritura
- **WHEN** el diseñador genera el contrato
- **THEN** ve «El contrato no se ha generado, porque no se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el encargo sigue «en preparación» y «sin generar», y se puede editar

#### Scenario: Se puede volver a intentar
- **GIVEN** que generar el contrato acaba de fallar porque no se podía escribir en el directorio de salida, y que ya se puede
- **WHEN** el diseñador vuelve a generar el contrato
- **THEN** el PDF queda en el directorio de salida, el aviso desaparece y el encargo pasa a «PDF generado»

### Requirement: Solo se genera el contrato de un encargo completo
El contrato MUST NOT generarse si al encargo le falta el cliente, el proyecto, la fecha de
comienzo, algún entregable, algún documento o las horas de alguno de sus entregables. Un
aviso SHALL decir a la vez todo lo que falta y nada más. Cada entregable sin horas MUST
nombrarse con su lugar en la lista, su nombre corto y su nota (RF-22).

#### Scenario: A un encargo incompleto no se le genera el contrato, y se dice todo lo que falta
- **GIVEN** que al encargo de referencia le falta lo que dice cada fila de la tabla
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF, el encargo sigue «en preparación» y el aviso nombra exactamente lo de su fila

| Le falta | El aviso nombra |
|---|---|
| el cliente | el cliente |
| el proyecto | el proyecto |
| la fecha de comienzo | la fecha de comienzo |
| los entregables | los entregables |
| la documentación | la documentación requerida |
| las horas del segundo de sus tres entregables | el entregable 2, con su nombre corto y su nota |
| el proyecto y la documentación | el proyecto y la documentación requerida |

#### Scenario: El aviso se pone al día al completar el encargo
- **GIVEN** que el aviso dice que faltan el proyecto y la documentación
- **WHEN** el diseñador escribe el proyecto, y después marca un documento
- **THEN** el aviso pasa a decir solo que falta la documentación, y después desaparece

### Requirement: El comienzo no es anterior a la fecha del contrato
El contrato MUST NOT generarse si la fecha de comienzo es anterior a la fecha del contrato, y
el aviso SHALL decirlo. El mismo día vale (RF-22).

#### Scenario: El comienzo no puede ser anterior a la fecha del contrato
- **GIVEN** que hoy es 01/02/2027 y el encargo de referencia tiene el comienzo el 31/01/2027
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no se genera y el aviso dice que la fecha de comienzo es anterior a la fecha del contrato

#### Scenario: El comienzo puede ser el día del contrato
- **GIVEN** que hoy es 01/02/2027 y el encargo de referencia tiene el comienzo el 01/02/2027
- **WHEN** el diseñador genera el contrato
- **THEN** se genera

### Requirement: El contrato sale con lo que se ve en pantalla
Al generar, SHALL contar también lo escrito en un campo del que aún no se ha salido. Mientras
en la página haya un dato no válido, el contrato MUST NOT generarse y el aviso SHALL decir qué
dato hay que corregir, junto a lo demás que falte. Un dato no válido MUST NOT nombrarse además
como dato que falta (RF-22, RNF-7).

#### Scenario: Con una fecha no válida en pantalla no se genera
- **GIVEN** que el encargo de referencia está completo y el diseñador ha escrito «31/02/2027» en la fecha de comienzo
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice que hay que corregir la fecha de comienzo

#### Scenario: Con unas horas no válidas en pantalla no se genera
- **GIVEN** que el encargo de referencia está completo y el diseñador ha escrito «1,234» en las horas de una orden
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice que hay que corregir las horas de esa orden y de qué entregable son

#### Scenario: El aviso desaparece al corregir el dato o al quitar la orden
- **GIVEN** que el aviso dice que hay que corregir las horas de una orden
- **WHEN** el diseñador escribe unas horas válidas, o quita esa orden y el entregable conserva horas en otra
- **THEN** el aviso desaparece, y el contrato se puede generar

#### Scenario: Generar sin salir antes del campo
- **GIVEN** el encargo de referencia, con 8 horas en una orden de 7,00 €/h
- **WHEN** el diseñador escribe 9 en esas horas y, sin salir del campo, pulsa «Generar contrato»
- **THEN** el contrato sale con el importe de las 9 horas, y el encargo guardado tiene 9 horas

### Requirement: Una página atrasada no genera el contrato
Si otra ventana ha cambiado el encargo desde que se pintó la página, el contrato MUST NOT
generarse: la página SHALL volver a pintarse con los datos del encargo y un aviso SHALL
decirlo. Lo escrito en esta página y aún sin tomar SHALL tomarse antes (RF-22). Si algo de
lo escrito no vale, la página SHALL quedarse como está, para corregirlo, y avisar de que no
se puede generar.

#### Scenario: Con el encargo cambiado en otra ventana no se genera
- **GIVEN** el encargo de referencia abierto en dos ventanas, y que en la primera se ha cambiado el cliente a «Otro cliente»
- **WHEN** el diseñador pulsa «Generar contrato» en la segunda, que aún muestra «Interiorismos García»
- **THEN** no se genera, la página pasa a mostrar «Otro cliente» y ve «El encargo ha cambiado en otra ventana. Comprueba los datos y vuelve a generar el contrato.»
- **AND** al volver a pulsar, el contrato sale con «Otro cliente»

#### Scenario: Con un dato no válido, la página atrasada no se repinta
- **GIVEN** el encargo de referencia abierto en dos ventanas, y que en la primera se ha cambiado el cliente
- **WHEN** el diseñador escribe 31/02/2027 como fecha de comienzo en la segunda y pulsa «Generar contrato»
- **THEN** no se genera, ve «No se puede generar el contrato.» y el campo conserva lo escrito
