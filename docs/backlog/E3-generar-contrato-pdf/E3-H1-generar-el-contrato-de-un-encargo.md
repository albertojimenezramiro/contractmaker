# E3-H1 - Generar el contrato de un encargo

**Épica**: E3 - Generar el contrato en PDF firmado \
**Job**: JTBD-1, JTBD-2 \
**RF**: RF-22, RF-23, RF-24, RF-25, RF-26, RF-29, RF-33, RF-34, RF-36, RF-40

## Historia

**Como** diseñador que ha terminado de preparar un encargo, \
**quiero** obtener su contrato en PDF con los datos, los entregables y la documentación de ese encargo, \
**para** responder al cliente cuanto antes sin montar el documento a mano ni comprometerme a algo que no es lo pactado.

## Criterios de aceptación

**El encargo de referencia** es el 20260031 de «Interiorismos García», proyecto «Reforma para baño estrecho», con comienzo el 05/02/2027, las horas del contrato 20240024 en tres entregables y dos tipos de documentación.

### El contrato

**CA-1 — El contrato lleva los datos del encargo** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato el 01/02/2027 \
**ENTONCES** el PDF muestra el número 20260031, el cliente, el proyecto, la fecha 01/02/2027, un importe total de 448,18 €, un anticipo de 224,09 €, un último pago de 224,09 €, el comienzo el 05/02/2027, un plazo de realización de 5 días laborables y uno de cambios de 10 días laborables \
**Y** no queda ningún dato de la plantilla sin sustituir

**CA-2 — Los datos del diseñador salen de su fichero** \
**DADO** que el diseñador ha cambiado el nombre, el email y el IBAN en su fichero y ha reiniciado la herramienta \
**CUANDO** genera el contrato de un encargo completo \
**ENTONCES** el PDF muestra los tres datos nuevos en todos los sitios donde aparecen, y ninguno de los anteriores

**CA-3 — Los entregables salen con su descripción completa y su nota, en el orden en que se añadieron** \
**DADO** que el encargo tiene tres entregables «Perspectiva peatonal interior con iluminación diurna y artificial»: el primero sin nota, el segundo con «Vista de zona de baño» y el tercero con «Vista de zona privada» \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** la cláusula de entregables tiene tres elementos en ese orden, cada uno con la descripción completa de su tipo, y el segundo y el tercero terminan con su nota

**CA-4 — Sale solo la documentación elegida, en el orden del catálogo** \
**DADO** que el encargo pide dos tipos de documentación, añadidos en orden inverso al del catálogo \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** la cláusula de documentación requerida contiene exactamente esos dos, con su descripción completa y en el orden del catálogo

**CA-5 — La validez es de 30 días desde la fecha del contrato** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato el 01/02/2027 \
**ENTONCES** el PDF dice que el presupuesto es válido hasta el 03/03/2027 \
**Y** la herramienta no ofrece ninguna forma de escribir la fecha del contrato ni la validez

**CA-6 — La fecha del contrato es la de España** \
**DADO** que en España son las 00:30 del 02/02/2027 \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el PDF muestra la fecha 02/02/2027 y la validez hasta el 04/03/2027

**CA-7 — El texto fijo es el de la plantilla y no se puede cambiar** \
**DADO** el encargo de referencia, que no es urgente \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el PDF contiene las condiciones particulares y generales con el texto de la plantilla actual, sin la cláusula «Urgencias» en las particulares \
**Y** la herramienta no ofrece ninguna forma de cambiar ese texto

**CA-8 — Un plazo de un solo día se escribe en singular** \
**DADO** que el encargo tiene 8 horas en total \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el PDF dice que el tiempo de realización es de «1 día laborable, que empezará a contar», y el de cambios, de «2 días laborables, que empezarán a contar»

**CA-9 — El contrato no tiene defectos de maquetación** \
**DADO** un encargo con 1 entregable y otro con 10, todos con notas de 140 caracteres, los 6 tipos de documentación y un cliente y un proyecto de 100 caracteres \
**CUANDO** el diseñador genera los dos contratos \
**ENTONCES** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página

**CA-19 — El contrato lleva el logotipo** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** la cabecera de la primera página muestra el logotipo de 3DMagister de la plantilla, entero y sin deformar

### El fichero

**CA-10 — El PDF queda en el directorio de salida, con el número y el cliente** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** en el directorio de salida está «20260031 - Interiorismos García.pdf», que se puede abrir, copiar y borrar desde su usuario del equipo \
**Y** la herramienta no ofrece ninguna forma de enviarlo ni de compartirlo

**CA-11 — El nombre del fichero vale en cualquier equipo** \
**DADO** que el cliente del encargo 20260031 es «Pérez/Hijos», «Estudio: Norte?» o un nombre de 300 letras \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el fichero se llama, respectivamente, «20260031 - Pérez-Hijos.pdf», «20260031 - Estudio- Norte-.pdf» o «20260031 - », el principio del nombre y «.pdf» \
**Y** el contrato muestra el nombre del cliente entero, tal como se escribió

**CA-12 — Si no se puede guardar el PDF, se avisa** \
**DADO** que no se puede escribir en el directorio de salida \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** ve un aviso de que el contrato no se ha generado y de que compruebe ese directorio \
**Y** el encargo sigue «en preparación» y «sin generar», y se puede editar

### Cuándo se genera

**CA-13 — A un encargo incompleto no se le genera el contrato, y se dice todo lo que falta** \
**DADO** que al encargo de referencia le falta lo que dice cada fila \
**CUANDO** el diseñador intenta generar el contrato \
**ENTONCES** no aparece ningún PDF, el encargo sigue «en preparación» y el aviso dice exactamente lo que falta

| Le falta | El aviso nombra |
|---|---|
| El cliente | el cliente |
| El proyecto | el proyecto |
| La fecha de comienzo | la fecha de comienzo |
| Los entregables | los entregables |
| La documentación | la documentación requerida |
| Las horas del segundo de sus tres entregables | ese entregable, con su nota |
| El proyecto y la documentación | los dos, en el mismo aviso |

**CA-14 — El comienzo no puede ser anterior a la fecha del contrato** \
**DADO** que hoy es 01/02/2027 \
**CUANDO** el diseñador intenta generar el contrato con comienzo el 31/01/2027, y después con comienzo el 01/02/2027 \
**ENTONCES** la primera vez no se genera y el aviso dice que la fecha de comienzo es anterior a la fecha del contrato; la segunda, se genera

**CA-15 — Con un dato no válido en pantalla no se genera** \
**DADO** que el encargo de referencia está completo y el diseñador escribe «31/02/2027» en la fecha de comienzo, o «1,234» en las horas de una orden \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice qué dato hay que corregir

### Después de generar

**CA-16 — El encargo queda con «PDF generado» y la fecha del PDF** \
**DADO** que el diseñador ha generado el contrato del encargo 20260031 el 01/02/2027 \
**CUANDO** la herramienta se cierra de golpe y la vuelve a abrir \
**ENTONCES** la lista muestra el encargo con el estado «PDF generado» y la fecha del último PDF 01/02/2027

**CA-17 — Un encargo con «PDF generado» se puede leer, pero no cambiar** \
**DADO** que el encargo 20260031 tiene el PDF generado \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve todos sus datos y la fecha en que se generó el PDF \
**Y** no puede cambiar el cliente, el proyecto, la fecha de comienzo, los entregables, sus notas, la documentación, las órdenes ni las horas, ni volver a generar el contrato

**CA-18 — Otra ventana abierta tampoco puede cambiarlo** \
**DADO** que el encargo 20260031 está abierto en dos ventanas y en la primera se genera el contrato \
**CUANDO** en la segunda el diseñador cambia unas horas, o intenta generar el contrato \
**ENTONCES** el encargo y su PDF no cambian, y la segunda ventana avisa de que el encargo tiene el PDF generado
