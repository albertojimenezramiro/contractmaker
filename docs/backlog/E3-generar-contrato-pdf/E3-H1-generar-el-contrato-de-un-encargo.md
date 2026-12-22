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

## Tickets

### E3-H1.T1 - Lo que el encargo aporta a su contrato

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** el encargo dice todo lo que le falta para generar el contrato, da los datos del contrato (con su fecha, su validez y el nombre del fichero) y, al generarse, queda bloqueado con la fecha y el nombre de su PDF; el mensaje de `JobLockedError` deja de pedir que se vuelva a poner en preparación, que no se puede hacer hasta E5. No cierra ningún criterio, porque todos se comprueban desde la pantalla: contribuye a CA-1, CA-5, CA-6, CA-8, CA-10, CA-11, CA-13, CA-14 y CA-16. \
**Depende de:** E2-H4 (entregada) \
**Talla:** M. Una capa y reglas cortas, pero de cuatro tipos: lo que falta, los datos del contrato, el nombre del fichero y el bloqueo. Como E2-H1.T1 (M). \
**Riesgo:** medio \
**Nota de riesgo:** una validez mal contada o un entregable sin horas que no se detecta llegan al cliente sin ningún error: los casos de CA-5, CA-6, CA-13 y CA-14 van también en los tests del dominio. El límite del nombre del fichero es de bytes, no de letras: probarlo con 300 letras con tilde. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E3-H1.T2 - El contrato en PDF con el texto de la plantilla

**Naturaleza:** Funcionalidad · **Capas:** Contrato, Entorno \
**Entrega:** con los datos del contrato y los del diseñador se compone el PDF, con el logotipo y el texto fijo de la plantilla, los entregables, la documentación y los plazos en singular o plural, sin defectos de maquetación. No cierra ningún criterio, porque aún no se genera desde la pantalla: contribuye a CA-1 a CA-9, CA-11 y CA-19. \
**Depende de:** E3-H1.T1 \
**Talla:** L. Primera vez con WeasyPrint, unas 8 páginas de texto real, la imagen Docker con sus librerías y fuentes, y las pruebas de maquetación. Si el texto real no se maqueta bien a la primera, pasa a XL y habría que separar la maquetación. \
**Riesgo:** alto \
**Nota de riesgo:** una errata al copiar el texto no hace fallar nada: un test lo compara con el de la plantilla. El nombre del diseñador aparece varias veces en el texto fijo; si una se queda escrita, solo se nota con otros datos (CA-2). Si queda un defecto de maquetación que el CSS no evita, hay que revisar ADR-0023. La prueba con el contrato completo que pide ese ADR no se puede hacer aquí, porque faltan la tabla del presupuesto (E3-H2) y la firma (E3-H3): le toca a la última de esas dos historias, y este ticket prueba lo que cubre CA-9. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CON-1, C-CON-2, C-CON-3 + C-ENT-1, C-ENT-2, C-ENT-3

### E3-H1.T3 - Guardar la fecha y el nombre del último PDF

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** la fecha y el nombre del fichero del último PDF se guardan y se recuperan, también tras un cierre forzado y en una base de datos anterior. No cierra ningún criterio: contribuye a CA-16. \
**Depende de:** E3-H1.T1 \
**Talla:** S. La migración y los dos repositorios ya tienen patrón. Como E1-H5.T2 (S). \
**Riesgo:** bajo \
**Nota de riesgo:** si la fecha no se guarda, la lista la muestra igual hasta que se reinicia la herramienta: comprobarla con un repositorio nuevo sobre la misma base de datos. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E3-H1.T4 - Generar el contrato y dejarlo en el directorio de salida

**Naturaleza:** Funcionalidad · **Capas:** Aplicación, Entorno \
**Entrega:** generar comprueba el encargo, deja el PDF en el directorio de salida y bloquea el encargo, en el orden de ADR-0023; si falla cualquier paso, el encargo no se bloquea. No cierra ningún criterio, porque aún no se genera desde la pantalla: contribuye a CA-1 a CA-14, CA-16, CA-18 y CA-19. \
**Depende de:** E3-H1.T1; E3-H1.T2 y E3-H1.T3 (solo impiden cerrar) \
**Talla:** L. Primera escritura de ficheros fuera de la base de datos, con un fallo posible en cada paso y dos pestañas. \
**Riesgo:** alto \
**Nota de riesgo:** las pestañas comparten el mismo encargo en memoria: si se bloquea y después falla el guardado, quedaría bloqueado en pantalla y sin bloquear en disco; probar un fallo en cada paso. `start.sh` monta `/output`, pero la herramienta no recibe esa ruta. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1, C-APP-2 + C-ENT-1, C-ENT-2, C-ENT-3

### E3-H1.T5 - Generar el contrato desde la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la página del encargo tiene el botón «Generar contrato», confirma el PDF generado y avisa si no se ha podido guardar. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-9, CA-10, CA-11, CA-12, CA-19. \
**Depende de:** E3-H1.T4; E3-H1.T2 (solo impide cerrar) \
**Talla:** L. Cierra trece criterios con poca interfaz nueva: el coste está en los tests y en el recorrido. Como E2-H1.T4 (L). \
**Riesgo:** alto \
**Nota de riesgo:** el clic en el botón puede llegar antes que la salida del campo que se estaba escribiendo, como ya pasa con «Quitar»: el contrato saldría con las horas anteriores, sin ningún aviso. Probarlo en `tests/browser`: escribir horas y pulsar «Generar contrato» sin salir antes del campo. Si se comprueba que siempre llegan en orden, el riesgo baja a medio. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Un PDF generado de madrugada lleva la fecha de España y es del usuario del equipo, y la nota «Comprobación técnica que viene de I0» se quita del README de E3. *(propia)*

### E3-H1.T6 - Decir por qué no se puede generar

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** si al encargo le falta algo, su comienzo es anterior a la fecha del contrato o hay un dato no válido en pantalla, un aviso lo dice todo a la vez y no se genera. Cierra CA-13, CA-14, CA-15. \
**Depende de:** E3-H1.T1, E3-H1.T5 \
**Talla:** M. Tres criterios, pero no hay patrón para saber qué campos de la página no son válidos. \
**Riesgo:** medio \
**Nota de riesgo:** si un campo no informa de que su dato no es válido, se genera con el valor anterior: probar la fecha y las horas, y que el aviso desaparece al corregirlas o al quitar esa orden. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E3-H1.T7 - El encargo con «PDF generado», en solo lectura

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la página de un encargo con PDF generado muestra todos sus datos y el aviso «PDF generado el dd/mm/aaaa.», sin dejar cambiar nada; otra ventana que siga abierta avisa y no cambia nada; y la lista muestra su estado y su fecha. Cierra CA-16, CA-17, CA-18. \
**Depende de:** E2-H4 (entregada); E3-H1.T3, E3-H1.T4 y E3-H1.T5 (solo impiden cerrar) \
**Talla:** L. Tres criterios que tocan casi todos los componentes de la página, más la segunda ventana. \
**Riesgo:** medio \
**Nota de riesgo:** un campo olvidado parece editable y su cambio se pierde: recorrer todos los campos y botones. La segunda ventana se pintó antes del bloqueo: probar cada tipo de cambio desde ella. El resto del aviso y el botón «Poner en preparación» de la guía de interfaz son de E5. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Las notas «Pendiente de» E1-H2, E1-H3, E1-H4, E1-H5 y E2-H1 se quitan del README de E3. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E3-H1.T5 | E3-H1.T1, E3-H1.T2, E3-H1.T4 |
| CA-2 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |
| CA-3 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |
| CA-4 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |
| CA-5 | E3-H1.T5 | E3-H1.T1, E3-H1.T2, E3-H1.T4 |
| CA-6 | E3-H1.T5 | E3-H1.T1, E3-H1.T2, E3-H1.T4 |
| CA-7 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |
| CA-8 | E3-H1.T5 | E3-H1.T1, E3-H1.T2, E3-H1.T4 |
| CA-9 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |
| CA-10 | E3-H1.T5 | E3-H1.T1, E3-H1.T4 |
| CA-11 | E3-H1.T5 | E3-H1.T1, E3-H1.T2, E3-H1.T4 |
| CA-12 | E3-H1.T5 | E3-H1.T4 |
| CA-13 | E3-H1.T6 | E3-H1.T1, E3-H1.T4, E3-H1.T5 |
| CA-14 | E3-H1.T6 | E3-H1.T1, E3-H1.T4, E3-H1.T5 |
| CA-15 | E3-H1.T6 | E3-H1.T5 |
| CA-16 | E3-H1.T7 | E3-H1.T1, E3-H1.T3, E3-H1.T4, E3-H1.T5 |
| CA-17 | E3-H1.T7 | — |
| CA-18 | E3-H1.T7 | E3-H1.T4, E3-H1.T5 |
| CA-19 | E3-H1.T5 | E3-H1.T2, E3-H1.T4 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E2-H4 - Conocer los plazos del encargo (entregada)"]) --> T1
  EXT1 --> T7
  T1["E3-H1.T1 - Lo que el encargo aporta a su contrato"]
  T2["E3-H1.T2 - El contrato en PDF con el texto de la plantilla"]
  T3["E3-H1.T3 - Guardar la fecha y el nombre del último PDF"]
  T4["E3-H1.T4 - Generar el contrato y dejarlo en el directorio de salida"]
  T5["E3-H1.T5 - Generar el contrato desde la página"]
  T6["E3-H1.T6 - Decir por qué no se puede generar"]
  T7["E3-H1.T7 - El encargo con «PDF generado», en solo lectura"]
  T1 --> T2
  T1 --> T3
  T1 --> T4
  T1 --> T6
  T4 --> T5
  T5 --> T6
  T2 -.-> T4
  T3 -.-> T4
  T2 -.-> T5
  T3 -.-> T7
  T4 -.-> T7
  T5 -.-> T7
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E3-H1.T1 | E3-H1.T2, E3-H1.T3, E3-H1.T4 y E3-H1.T6 no pueden empezar sin él | E3-H1.T7 (hasta cerrar) |
| 2 | E3-H1.T2 | Riesgo alto: si WeasyPrint no sirve, conviene saberlo pronto | E3-H1.T3, E3-H1.T4 (hasta cerrar) |
| 3 | E3-H1.T3 | Pequeño; E3-H1.T4 no se puede cerrar sin él | E3-H1.T2, E3-H1.T4 (hasta cerrar) |
| 4 | E3-H1.T4 | Riesgo alto; E3-H1.T5 no puede empezar sin él | E3-H1.T2, E3-H1.T3 |
| 5 | E3-H1.T5 | Cierra más criterios que ninguno, y E3-H1.T6 lo necesita | E3-H1.T7 (hasta cerrar) |
| 6 | E3-H1.T6 | Evita que salga un contrato incompleto | E3-H1.T7 |
| 7 | E3-H1.T7 | Para cerrarlo hay que poder generar el contrato (E3-H1.T5) | E3-H1.T6 |
