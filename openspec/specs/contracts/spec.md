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
comienzo, el plazo de realización, el plazo de cambios si el encargo no es urgente y la validez del
presupuesto. Los importes MUST ir como «1.234,56 €» y las fechas como «dd/mm/aaaa». MUST NOT quedar
ningún dato de la plantilla sin sustituir: si falta uno, el contrato no se genera (RF-24, RNF-10).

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
El texto que acompaña a cada plazo MUST concordar con su número de días. Es, con las condiciones de
urgencia, la única variación del texto de la plantilla (RF-24, RF-27).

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
de una página, sea o no urgente el encargo, con 1 a 10 entregables y notas de hasta 140 caracteres,
aunque el cliente, el proyecto o una nota sean una sola palabra larga (RNF-4).

#### Scenario: El contrato no tiene defectos de maquetación
- **GIVEN** un encargo con 1 entregable y otro con 10, todos con notas de 140 caracteres, los 6 tipos de documentación y un cliente y un proyecto de 100 caracteres
- **WHEN** el diseñador genera los dos contratos
- **THEN** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página

#### Scenario: El contrato urgente no tiene defectos de maquetación
- **GIVEN** diez encargos completos, marcados como urgentes, de 1 a 10 entregables, todos con notas de 140 caracteres
- **WHEN** el diseñador genera sus contratos
- **THEN** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página
- **AND** en cada contrato, el presupuesto está entero en una sola página, y el apartado «Conformidad», también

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

### Requirement: Presupuesto con una línea por entregable
El presupuesto del contrato SHALL tener, bajo las cabeceras «Concepto» e «Importe», una línea por
entregable del encargo, en el orden en que se añadieron y ninguna más. Cada línea MUST mostrar el
nombre corto del tipo, seguido de un punto y la nota si la tiene, y el importe sin IVA del
entregable, también si es de 0,00 € (RF-28).

#### Scenario: El presupuesto tiene una línea por entregable
- **GIVEN** el encargo de referencia, con tres entregables «Perspectiva peatonal interior con iluminación diurna y artificial»: el primero sin nota, el segundo con «Vista de zona de baño» y el tercero con «Vista de zona privada»
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto tiene, bajo las cabeceras «Concepto» e «Importe», exactamente estas líneas y en este orden

| Concepto | Importe |
|---|---|
| Perspectiva peatonal interior con iluminación diurna y artificial | 159,40 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona de baño | 117,60 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona privada | 93,40 € |

#### Scenario: Un entregable de 0 € también tiene su línea
- **GIVEN** un encargo completo con dos entregables con horas, y que las del segundo son solo de la orden 140-107, a 0 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto tiene dos líneas, y la segunda muestra 0,00 €

### Requirement: El nombre corto del presupuesto es el que tenía al añadir el entregable
Cada línea del presupuesto SHALL mostrar el nombre corto que tenía el tipo en el catálogo cuando se
añadió ese entregable. Un cambio posterior en el fichero del catálogo MUST afectar solo a los
entregables que se añadan después (RF-33, RF-39).

#### Scenario: Un nombre corto cambiado en el catálogo solo afecta a los entregables nuevos
- **GIVEN** un encargo con un entregable «Perspectiva peatonal interior», y que después el diseñador ha cambiado ese nombre corto a «Vista interior» en el fichero del catálogo y ha reiniciado la herramienta
- **WHEN** añade otro entregable de ese tipo, le pone horas y genera el contrato
- **THEN** el presupuesto muestra la primera línea como «Perspectiva peatonal interior» y la segunda como «Vista interior»

### Requirement: Del importe de las líneas se llega al total
Debajo de las líneas, el presupuesto SHALL mostrar «Subtotal», que es la suma de sus importes; si el
encargo es urgente, «Recargo por urgencia (50 %)»; «IVA (21 %)» y «Total», en ese orden. La línea del
recargo MUST salir en todo encargo urgente, también si es de 0,00 €. Un encargo que no es urgente MUST NOT
llevar ninguna línea de recargo por urgencia (RF-28, RF-17, RF-37).

#### Scenario: De las líneas se llega al total
- **GIVEN** el encargo de referencia, que no es urgente
- **WHEN** el diseñador genera el contrato
- **THEN** debajo de las líneas aparecen «Subtotal» con 370,40 €, que es su suma, «IVA (21 %)» con 77,78 € y «Total» con 448,18 €
- **AND** no aparece ninguna línea de recargo por urgencia

#### Scenario: El recargo por urgencia va entre el subtotal y el IVA
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** debajo de las líneas aparecen, en este orden, «Subtotal» con 370,40 €, «Recargo por urgencia (50 %)» con 185,20 €, «IVA (21 %)» con 116,68 € y «Total» con 672,28 €

#### Scenario: Un recargo de 0 € también tiene su línea
- **GIVEN** un encargo completo, marcado como urgente, con todas sus horas en órdenes de 0 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra «Recargo por urgencia (50 %)» con 0,00 €
- **AND** las condiciones particulares tienen la cláusula «Urgencias» y no dan ningún plazo de cambios

### Requirement: Pagos y plazos en el presupuesto
Debajo del total, el presupuesto SHALL mostrar «Anticipo», «Último pago», «Plazo de realización» y, si el
encargo no es urgente, «Plazo de cambios», en ese orden. Sus valores MUST ser los mismos que en las
condiciones particulares (RF-28).

#### Scenario: El presupuesto muestra los pagos y los plazos
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra «Anticipo» con 224,09 €, «Último pago» con 224,09 €, «Plazo de realización» con 5 días laborables y «Plazo de cambios» con 10 días laborables
- **AND** son los mismos valores que en las condiciones particulares

#### Scenario: El anticipo y el último pago no se intercambian
- **GIVEN** un encargo completo con un total de 448,45 €
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto y las condiciones particulares muestran un anticipo de 224,23 € y un último pago de 224,22 €

#### Scenario: En un encargo urgente, las dos partes dan los mismos importes
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares y el presupuesto muestran un total de 672,28 €, un anticipo de 336,14 € y un último pago de 336,14 €

### Requirement: El contrato no revela la estimación
El contrato MUST NOT contener ningún código ni descripción de las órdenes de trabajo del encargo, ni
sus horas, ni sus tarifas (RF-28).

#### Scenario: El cliente no ve cómo se ha estimado el precio
- **GIVEN** un encargo completo, con unas horas y unas tarifas que no coinciden con ningún otro dato de su contrato
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF no contiene ningún código ni descripción de las órdenes de trabajo del encargo, ni sus horas, ni sus tarifas por hora

### Requirement: El presupuesto está en una sola página
El título «Presupuesto», la frase de su validez y la tabla entera, hasta los plazos, MUST estar en la
misma página y dentro de los márgenes, con 1 a 10 entregables de nombres cortos del catálogo de
ejemplo, plazos de hasta dos cifras y notas de hasta 140 caracteres de texto corriente, en minúsculas
o mayúsculas, o de una sola palabra de «W». Con otras notas, la tabla MAY pasar entera a la página
siguiente. Un importe MUST NOT partirse en dos líneas (RNF-4).

#### Scenario: El presupuesto nunca se parte entre dos páginas
- **GIVEN** diez encargos completos, de 1 a 10 entregables, todos con notas de 140 caracteres de texto corriente, en minúsculas o en mayúsculas
- **WHEN** el diseñador genera sus contratos
- **THEN** en cada uno, el título «Presupuesto», la frase de su validez y la tabla entera, hasta los plazos, están en la misma página y dentro de los márgenes

#### Scenario: Las notas más anchas tampoco parten el presupuesto
- **GIVEN** un encargo completo con 10 entregables del tipo con el nombre corto más largo del catálogo de ejemplo, y en cada uno una nota que es una sola palabra de 140 letras «W»
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto entero está en una sola página y dentro de los márgenes, y cada importe, en una sola línea

### Requirement: Firma del diseñador en el contrato
El apartado «Conformidad» SHALL mostrar la imagen de la firma del diseñador junto a su nombre, y
MUST NOT mostrarla junto al del cliente. La firma MUST ser la de los datos del diseñador con los que
arrancó la herramienta: la de ejemplo solo sale con los datos de ejemplo (RF-30, RF-33).

#### Scenario: El contrato sale firmado sin configurar nada
- **GIVEN** la herramienta arrancada de la forma documentada, sin configurar nada, y el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF muestra la firma de ejemplo en el apartado «Conformidad», junto al nombre del diseñador y no junto al del cliente

#### Scenario: Con datos propios, sale la firma propia
- **GIVEN** que el diseñador ha puesto sus datos y su `firma.png` en su directorio de configuración y ha reiniciado la herramienta
- **WHEN** genera el contrato del encargo de referencia
- **THEN** el PDF muestra su firma, y no la de ejemplo

### Requirement: La firma cabe sin deformarse
La firma SHALL verse entera y con sus proporciones, sea cual sea su tamaño en píxeles hasta el máximo
admitido, 178.956.970. MUST quedar
dentro de los márgenes y MUST NOT tapar ningún texto (RF-30, RNF-4).

#### Scenario: Una firma de cualquier tamaño cabe sin deformarse
- **GIVEN** que la firma del diseñador mide 360 × 120, 4000 × 1000 o 600 × 1200 píxeles
- **WHEN** genera el contrato del encargo de referencia
- **THEN** la firma se ve entera y con sus proporciones, dentro de los márgenes y sin tapar ningún texto

### Requirement: No se genera el contrato sin una firma válida
El contrato MUST NOT generarse si los datos del diseñador no tienen `firma.png`, si no es una imagen PNG
válida y completa, si tiene más de 178.956.970 píxeles, que el PDF no puede incluir, o si está en grises de
16 bits, que no saldría bien en él. El aviso SHALL decir
cuál de las cuatro cosas pasa y que, después de arreglarlo, hay que reiniciar la herramienta. MUST ser el mismo aviso que dice lo que falta en el encargo, con
todo a la vez (RF-30, RF-22).

#### Scenario: Con datos propios sin firma no se genera el contrato
- **GIVEN** el encargo de referencia y un directorio de configuración del diseñador con sus datos y sin `firma.png`
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que falta `firma.png` y que, después de ponerla, hay que reiniciar la herramienta

#### Scenario: Con una firma que no es un PNG válido no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador que está vacía, es un JPG con el nombre cambiado o es un PNG cortado a la mitad
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` no es una imagen PNG válida y que, después de cambiarla, hay que reiniciar la herramienta

#### Scenario: Con una firma demasiado grande no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador válida de 20000 × 10000 píxeles
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` es demasiado grande y que hay que reducirla y reiniciar la herramienta

#### Scenario: Con una firma en grises de 16 bits no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador válida, pero en grises de 16 bits
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` está en grises de 16 bits y que hay que guardarla en 8 bits y reiniciar la herramienta

#### Scenario: Lo que falta en el encargo y lo que falla en la firma se dicen a la vez
- **GIVEN** que falta `firma.png` y que el encargo de referencia no tiene documentación requerida
- **WHEN** el diseñador intenta generar el contrato
- **THEN** el mismo aviso nombra la documentación requerida y `firma.png`

#### Scenario: Completar el encargo no quita el aviso de la firma
- **GIVEN** que el aviso dice que faltan la documentación requerida y `firma.png`
- **WHEN** el diseñador marca un documento
- **THEN** el aviso pasa a decir solo que falta `firma.png`

### Requirement: El apartado «Conformidad» está en una sola página
El título «Conformidad», su texto, la firma y los nombres del cliente y del diseñador MUST estar en la
misma página, con encargos de 1 a 10 entregables y notas de hasta 140 caracteres, caiga donde caiga
el apartado (RNF-4).

#### Scenario: El apartado «Conformidad» no se parte entre dos páginas
- **GIVEN** diez encargos completos, de 1 a 10 entregables, todos con notas de 140 caracteres
- **WHEN** el diseñador genera sus contratos
- **THEN** en cada uno, el título «Conformidad», su texto, la firma y los nombres del cliente y del diseñador están en la misma página

#### Scenario: Tampoco se parte si cae al final de una página
- **GIVEN** un contrato en el que el apartado «Conformidad» no cabe entero en lo que queda de página
- **WHEN** se compone el PDF
- **THEN** el apartado entero, con su título, pasa a la página siguiente

### Requirement: El contrato está listo en 10 segundos o menos
Desde que el diseñador pide generar el contrato hasta que el PDF está en el directorio de salida MUST
pasar 10 segundos o menos, con un encargo de 10 entregables y 12 órdenes en cada uno (RNF-5).

#### Scenario: El contrato de un encargo grande está listo a tiempo
- **GIVEN** un encargo completo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF está en el directorio de salida en 10 segundos o menos

### Requirement: Generar de nuevo el contrato de un encargo corregido
Un encargo que vuelve a «en preparación» SHALL poder generar su contrato otra vez, haya cambiado o no.
El contrato nuevo MUST llevar los datos del encargo en ese momento, con la fecha del día y su validez,
y el encargo MUST quedar otra vez con «PDF generado», con la fecha nueva (RF-31, RF-29, RF-40).

#### Scenario: El contrato nuevo lleva lo corregido y la fecha del día
- **GIVEN** que el diseñador ha puesto en preparación el encargo de referencia, con contrato del 01/02/2027, y ha cambiado de 8 a 10 las horas de la 140-110 del segundo entregable
- **WHEN** genera el contrato el 04/02/2027
- **THEN** el PDF muestra un total de 465,12 €, un anticipo y un último pago de 232,56 €, la fecha 04/02/2027 y la validez hasta el 06/03/2027
- **AND** la lista muestra el encargo con «PDF generado» y la fecha del último PDF 04/02/2027, y el encargo no se puede editar

#### Scenario: Se puede generar de nuevo sin haber cambiado nada
- **GIVEN** que el diseñador ha puesto en preparación el encargo de referencia y no ha cambiado nada
- **WHEN** genera el contrato el 04/02/2027
- **THEN** el PDF muestra el mismo total de 448,18 €, con la fecha 04/02/2027 y la validez hasta el 06/03/2027

### Requirement: En el directorio de salida queda solo el último PDF del encargo
Al generar de nuevo, el PDF anterior del encargo SHALL sustituirse por el nuevo, o borrarse si su
nombre es otro. Si ya no está con su nombre, el contrato MUST generarse igualmente, sin ningún aviso
sobre él, y la herramienta MUST NOT tocar el fichero que se haya movido o renombrado (RF-23).

#### Scenario: Queda solo el último PDF
- **GIVEN** que el encargo 20260031 tiene el PDF generado con el cliente anterior de cada fila, y que el diseñador lo ha puesto en preparación y ha dejado el cliente nuevo
- **WHEN** genera el contrato
- **THEN** el único PDF del encargo en el directorio de salida es el de la fila, y es el nuevo

| Cliente anterior | Cliente nuevo | Queda solo |
|---|---|---|
| Interiorismos García | Interiorismos García | 20260031 - Interiorismos García.pdf |
| Interiorismos García | García Interiorismo | 20260031 - García Interiorismo.pdf |
| Pérez/Hijos | Pérez-Hijos | 20260031 - Pérez-Hijos.pdf |

#### Scenario: Que falte el PDF anterior no impide generar
- **GIVEN** que el encargo de referencia está en preparación y que alguien ha borrado su PDF, lo ha movido a otra carpeta o lo ha renombrado como «Enviado.pdf»
- **WHEN** el diseñador genera el contrato, con el mismo cliente o después de cambiarlo a «García Interiorismo»
- **THEN** el PDF nuevo queda en el directorio de salida con el nombre que le corresponde, el encargo pasa a «PDF generado» y no aparece ningún aviso sobre el PDF anterior
- **AND** el fichero movido o renombrado sigue donde estaba, sin cambios

### Requirement: Un contrato corregido que no se puede generar no toca el anterior
Si algo del encargo impide generar el contrato, o no se puede escribir en el directorio de salida, el
PDF anterior MUST seguir en él sin cambios. El encargo MUST seguir «en preparación», con las
correcciones y la fecha del último PDF que tenía (RF-22, RF-23, RF-40).

#### Scenario: Si no se puede generar, se conservan el PDF anterior y las correcciones
- **GIVEN** que el diseñador ha puesto en preparación el encargo de referencia, con comienzo el 05/02/2027 y contrato del 01/02/2027, y ha cambiado el cliente a «García Interiorismo»
- **WHEN** intenta generar el contrato el 10/02/2027, o el 04/02/2027 sin que se pueda escribir en el directorio de salida
- **THEN** ve el aviso de lo que lo impide, y en el directorio de salida sigue solo «20260031 - Interiorismos García.pdf», sin cambios
- **AND** el encargo sigue «en preparación», con el cliente «García Interiorismo» y 01/02/2027 como fecha del último PDF

### Requirement: El contrato corregido conserva los valores del catálogo
Cambiar o borrar algo del catálogo MUST NOT cambiar un encargo que ya lo tenía: ni al abrirlo, ni al
ponerlo en preparación, ni en su contrato nuevo (RF-39).

#### Scenario: Cambiar una tarifa en el catálogo no cambia el encargo
- **GIVEN** el encargo de referencia, con «PDF generado», y que después el diseñador ha cambiado la tarifa de la 140-100 de 22 a 25 €/h en el fichero del catálogo y ha reiniciado la herramienta
- **WHEN** abre el encargo, lo pone en preparación y genera el contrato
- **THEN** la 140-100 está a 22,00 €/h y el total es de 448,18 €, tanto antes como después de ponerlo en preparación, y también en el PDF nuevo

#### Scenario: Lo borrado del catálogo sigue en el encargo y en su contrato
- **GIVEN** el encargo de referencia, con «PDF generado», y que después el diseñador ha borrado del fichero del catálogo el tipo de sus entregables, la orden 140-110 y uno de sus dos tipos de documentación, y ha reiniciado la herramienta
- **WHEN** lo pone en preparación, cambia de 8 a 10 las horas de la 140-110 del segundo entregable y genera el contrato
- **THEN** el PDF muestra los tres entregables y los dos tipos de documentación con sus descripciones, y un total de 465,12 €

### Requirement: El contrato corregido lleva los datos actuales del diseñador
El contrato nuevo SHALL llevar los datos del diseñador con los que arrancó la herramienta, y no los del
PDF anterior. El PDF anterior MUST NOT cambiar hasta que se genere de nuevo (RF-33, RF-39).

#### Scenario: El contrato nuevo lleva el IBAN nuevo
- **GIVEN** el encargo de referencia, con «PDF generado», y que después el diseñador ha cambiado el IBAN en su fichero y ha reiniciado la herramienta
- **WHEN** pone el encargo en preparación y genera el contrato
- **THEN** el PDF nuevo muestra el IBAN nuevo, y no el anterior
- **AND** hasta ese momento, el PDF anterior seguía sin cambios

### Requirement: Condiciones de urgencia en el contrato
Las condiciones particulares del contrato de un encargo urgente SHALL llevar la cláusula «Urgencias» de la
plantilla actual, entre «Documentación requerida» y «Tarifa y forma de pago», y MUST NOT llevar el párrafo
que empieza por «El tiempo para cambios es de». Las de un encargo que no es urgente MUST llevar ese párrafo y
no la cláusula. Lo que decide MUST ser la marca del encargo al generar, no sus importes (RF-27).

#### Scenario: Las condiciones particulares llevan la cláusula «Urgencias»
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares tienen, entre «Documentación requerida» y «Tarifa y forma de pago», la cláusula «Urgencias» con este texto: «Debido al carácter de urgencia del servicio, no se aceptarán cambios ni modificaciones de ningún tipo. El cliente no tendrá derecho a realizar ninguna reclamación por el resultado. Ver cláusula de “urgencias” de las condiciones del servicio para saber más sobre las particularidades de un trabajo calificado como urgente.»

#### Scenario: El contrato urgente no da ningún plazo de cambios
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares no tienen el párrafo que empieza por «El tiempo para cambios es de», y el presupuesto no tiene la fila «Plazo de cambios»
- **AND** las dos partes muestran un plazo de realización de 5 días laborables

#### Scenario: Al desmarcarlo y generar de nuevo, no queda nada de la urgencia
- **GIVEN** que el diseñador ha generado el contrato del encargo de referencia marcado como urgente, lo ha puesto en preparación y lo ha desmarcado
- **WHEN** genera el contrato de nuevo
- **THEN** las condiciones particulares no tienen la cláusula «Urgencias» y dan un plazo de cambios de 10 días laborables
- **AND** el presupuesto no tiene la línea del recargo, tiene la fila «Plazo de cambios» con 10 días laborables y muestra un total de 448,18 €

### Requirement: El resto del texto fijo no depende de la urgencia
Aparte de la cláusula «Urgencias» y del párrafo del plazo de cambios de las condiciones particulares, el
texto fijo del contrato MUST ser el mismo sea o no urgente el encargo. Las condiciones generales SHALL llevar
siempre su propia cláusula «Urgencias» (RF-27).

#### Scenario: El resto del texto fijo no cambia con la urgencia
- **GIVEN** el encargo de referencia, marcado como urgente, y otro igual, pero no urgente
- **WHEN** el diseñador genera los dos contratos el mismo día
- **THEN** sus condiciones particulares solo se diferencian en el número de contrato, los importes, la cláusula «Urgencias» y el párrafo del plazo de cambios
- **AND** sus condiciones generales son iguales, y las dos tienen su propia cláusula «Urgencias»

### Requirement: El contrato lleva el plazo acordado
El contrato de un encargo urgente con plazo acordado SHALL dar ese plazo en las condiciones
particulares y en el presupuesto (RF-38, RF-24, RF-28).

#### Scenario: Un plazo acordado de varios días
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares dicen «3 días laborables, que empezarán a contar»
- **AND** el presupuesto muestra el mismo plazo

#### Scenario: Un plazo acordado de un día
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo acordado de 1 día
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares dicen «1 día laborable, que empezará a contar»
- **AND** el presupuesto muestra el mismo plazo

#### Scenario: Lo escrito y sin salir del campo llega al contrato
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador escribe 3 en el plazo acordado y, sin salir del campo, pulsa «Generar contrato»
- **THEN** el contrato dice 3 días laborables

### Requirement: Un plazo acordado no válido impide generar mientras el encargo es urgente
Con un valor no válido sin corregir en el plazo acordado de un encargo urgente, el contrato MUST
NOT generarse, y el aviso SHALL pedir que se corrija. En un encargo no urgente, lo escrito
antes en ese campo MUST NOT contar (RF-22, RF-38).

#### Scenario: Con un plazo no válido en pantalla no se genera
- **GIVEN** que el diseñador ha escrito `0` en el plazo acordado del encargo 20260031, urgente y completo
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice «Corrige el plazo de realización.»

#### Scenario: Al desmarcar urgente, un plazo no válido deja de contar
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días, con un `0` escrito encima sin corregir
- **WHEN** el diseñador lo desmarca como urgente y genera el contrato
- **THEN** el contrato se genera, con 5 días laborables de realización
- **AND** si lo pone en preparación y lo vuelve a marcar como urgente, ve 3 días laborables

### Requirement: Una tarifa no válida en pantalla impide generar
Mientras en la página haya una tarifa no válida, también la escrita en un campo del que aún no se ha
salido, el contrato MUST NOT generarse, y el aviso SHALL decir qué tarifa hay que corregir y de qué
entregable es, junto a lo demás que falte (RF-16, RF-22).

#### Scenario: Con una tarifa no válida en pantalla no se genera
- **GIVEN** el encargo de referencia, con `-1` escrito en la tarifa de la 140-100 de un entregable
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no se genera, y el aviso dice que hay que corregir esa tarifa

#### Scenario: Generar sin salir antes del campo de la tarifa
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador escribe 30 en la tarifa de la 140-100 y, sin salir del campo, pulsa «Generar contrato»
- **THEN** el contrato sale con un total de 464,64 €, y el encargo guardado tiene la 140-100 a 30,00 €/h

#### Scenario: El aviso desaparece al corregir la tarifa
- **GIVEN** que el aviso dice que hay que corregir una tarifa
- **WHEN** el diseñador escribe una válida y sale del campo
- **THEN** el aviso desaparece, y el contrato se puede generar

### Requirement: El contrato sale con la tarifa pactada
El contrato de un encargo con tarifas pactadas SHALL llevar los importes que salen de ellas, y MUST NOT
mostrar ninguna tarifa por hora (RF-16, RF-28).

#### Scenario: El contrato lleva los importes nuevos y ninguna tarifa
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra 167,40 €, 121,60 € y 95,00 €, y un total de 464,64 €
- **AND** no muestra ninguna tarifa por hora

### Requirement: El contrato lleva el plazo de cambios acordado
El contrato de un encargo no urgente con plazo de cambios acordado SHALL dar ese plazo en las
condiciones particulares y en el presupuesto (RF-20, RF-24, RF-28).

#### Scenario: El contrato dice el plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador genera el contrato
- **THEN** las condiciones particulares y el presupuesto dan un plazo de cambios de 7 días laborables

### Requirement: Un plazo de cambios menor que el de realización impide generar
En un encargo no urgente, con un plazo de cambios menor que el de realización, el contrato MUST NOT
generarse, y el aviso SHALL decir los dos plazos, junto a lo demás que falte. En un encargo urgente
MUST NOT comprobarse (RF-22, RF-20).

#### Scenario: Un plazo de cambios menor que el de realización
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 4 días
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no se genera, y el aviso dice «El plazo de cambios, de 4 días, es menor que el de realización, de 5.»
- **AND** si pone 5 y genera, el contrato se genera

#### Scenario: Las horas crecen después de acordar el plazo
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 32 horas e intenta generar el contrato
- **THEN** ve 8 días laborables de realización y 7 de cambios, y el contrato no se genera
- **AND** el aviso dice «El plazo de cambios, de 7 días, es menor que el de realización, de 8.»

#### Scenario: En un encargo urgente no se comprueba
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 4 días
- **WHEN** el diseñador lo marca como urgente y genera el contrato
- **THEN** el contrato se genera, sin ningún plazo de cambios

### Requirement: Un plazo de cambios no válido impide generar mientras el encargo no es urgente
Con un valor no válido sin corregir en el plazo de cambios acordado de un encargo no urgente, el
contrato MUST NOT generarse, y el aviso SHALL pedir que se corrija. En un encargo urgente, lo escrito
antes en ese campo MUST NOT contar (RF-22, RF-20).

#### Scenario: Con un plazo de cambios no válido en pantalla no se genera
- **GIVEN** que el diseñador ha escrito `0` en el plazo de cambios acordado del encargo 20260031, completo y no urgente
- **WHEN** intenta generar el contrato
- **THEN** no se genera, y el aviso dice «Corrige el plazo de cambios.»

#### Scenario: Al marcar urgente, un plazo de cambios no válido deja de contar
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días, con un `0` escrito encima sin corregir
- **WHEN** el diseñador lo marca como urgente y genera el contrato
- **THEN** el contrato se genera
- **AND** si lo pone en preparación y lo desmarca, ve 7 días laborables de cambios
