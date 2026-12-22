# E5-H1 - Corregir una oferta ya generada

**Épica**: E5 - Corregir una oferta ya generada \
**Job**: JTBD-4, JTBD-2 \
**RF**: RF-7, RF-23, RF-31, RF-39, RF-40

## Historia

**Como** diseñador que ha encontrado un error en una oferta ya generada, o a quien el cliente le pide cambios, \
**quiero** corregir ese encargo y obtener de nuevo su contrato, \
**para** reenviar enseguida una versión correcta sin rehacer la oferta.

## Criterios de aceptación

**El encargo de referencia** es el de E3-H1: el 20260031 de «Interiorismos García», con comienzo el 05/02/2027 y un total de 448,18 €. Su contrato se generó el 01/02/2027 y está en el directorio de salida como «20260031 - Interiorismos García.pdf».

### Volver a prepararlo

**CA-1 — Un encargo con «PDF generado» vuelve a «en preparación» con una sola acción** \
**DADO** el encargo de referencia, con «PDF generado» \
**CUANDO** el diseñador lo abre desde la lista y lo pone en preparación \
**ENTONCES** el encargo pasa a «en preparación» sin pedir confirmación \
**Y** la lista lo muestra «en preparación», con 01/02/2027 como fecha del último PDF

**CA-2 — De vuelta en preparación, se puede cambiar todo lo que estaba bloqueado** \
**DADO** que el diseñador ha puesto en preparación el encargo de referencia \
**CUANDO** cambia el cliente, el proyecto, la fecha de comienzo, una nota y unas horas, y añade y quita un entregable, una orden y un tipo de documentación \
**ENTONCES** al volver a abrir el encargo están todos los cambios \
**Y** la lista muestra el cliente, el proyecto y el total nuevos

**CA-3 — El PDF anterior sigue ahí mientras se corrige** \
**DADO** el encargo de referencia, con «PDF generado» \
**CUANDO** el diseñador lo pone en preparación y cambia el cliente y unas horas, sin generar el contrato \
**ENTONCES** «20260031 - Interiorismos García.pdf» sigue en el directorio de salida, sin cambios

**CA-4 — La vuelta a preparación se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de poner en preparación el encargo de referencia \
**CUANDO** la herramienta se cierra de golpe y la vuelve a abrir \
**ENTONCES** el encargo sigue «en preparación» y se puede editar

**CA-5 — Si no se puede guardar la vuelta a preparación, se avisa** \
**DADO** el encargo de referencia, con «PDF generado», y que no se puede escribir en el directorio de datos \
**CUANDO** el diseñador lo pone en preparación \
**ENTONCES** ve un aviso de que no se ha podido guardar \
**Y** el encargo sigue con «PDF generado» y no se puede editar

### Generar de nuevo

**CA-6 — El contrato nuevo lleva lo corregido y la fecha del día** \
**DADO** que el diseñador ha puesto en preparación el encargo de referencia y ha cambiado de 8 a 10 las horas de la 140-110 del segundo entregable \
**CUANDO** genera el contrato el 04/02/2027 \
**ENTONCES** el PDF muestra un total de 465,12 €, un anticipo y un último pago de 232,56 €, la fecha 04/02/2027 y la validez hasta el 06/03/2027 \
**Y** la lista muestra el encargo con «PDF generado» y la fecha del último PDF 04/02/2027, y el encargo no se puede editar

**CA-7 — Se puede generar de nuevo sin haber cambiado nada** \
**DADO** que el diseñador ha puesto en preparación el encargo de referencia y no ha cambiado nada \
**CUANDO** genera el contrato el 04/02/2027 \
**ENTONCES** el PDF muestra el mismo total de 448,18 €, con la fecha 04/02/2027 y la validez hasta el 06/03/2027

**CA-8 — En el directorio de salida queda solo el último PDF del encargo** \
**DADO** que el encargo 20260031 tiene el PDF generado con el cliente anterior de cada fila, y que el diseñador lo ha puesto en preparación y ha dejado el cliente nuevo \
**CUANDO** genera el contrato \
**ENTONCES** el único PDF del encargo en el directorio de salida es el de la fila, y es el nuevo

| Cliente anterior | Cliente nuevo | Queda solo |
|---|---|---|
| Interiorismos García | Interiorismos García | 20260031 - Interiorismos García.pdf |
| Interiorismos García | García Interiorismo | 20260031 - García Interiorismo.pdf |
| Pérez/Hijos | Pérez-Hijos | 20260031 - Pérez-Hijos.pdf |

**CA-9 — Que falte el PDF anterior no impide generar** \
**DADO** que el encargo de referencia está en preparación y que alguien ha borrado su PDF, lo ha movido a otra carpeta o lo ha renombrado como «Enviado.pdf» \
**CUANDO** el diseñador genera el contrato, con el mismo cliente o después de cambiarlo a «García Interiorismo» \
**ENTONCES** el PDF nuevo queda en el directorio de salida con el nombre que le corresponde, el encargo pasa a «PDF generado» y no aparece ningún aviso sobre el PDF anterior \
**Y** el fichero movido o renombrado sigue donde estaba, sin cambios

**CA-10 — Si no se puede generar, se conservan el PDF anterior y las correcciones** \
**DADO** que el diseñador ha puesto en preparación el encargo de referencia y ha cambiado el cliente a «García Interiorismo» \
**CUANDO** intenta generar el contrato el 10/02/2027, con el comienzo del 05/02/2027 ya pasado, o el 04/02/2027 sin que se pueda escribir en el directorio de salida \
**ENTONCES** ve el aviso de lo que lo impide, y en el directorio de salida sigue solo «20260031 - Interiorismos García.pdf», sin cambios \
**Y** el encargo sigue «en preparación», con el cliente «García Interiorismo» y 01/02/2027 como fecha del último PDF

### Cambios en los ficheros del diseñador

**CA-11 — Cambiar una tarifa en el catálogo no cambia el encargo** \
**DADO** el encargo de referencia, con «PDF generado», y que después el diseñador cambia la tarifa de la 140-100 de 22 a 25 €/h en el fichero del catálogo y reinicia la herramienta \
**CUANDO** abre el encargo, lo pone en preparación y genera el contrato \
**ENTONCES** la 140-100 está a 22,00 €/h y el total es de 448,18 €, tanto antes como después de ponerlo en preparación, y también en el PDF nuevo

**CA-12 — Lo borrado del catálogo sigue en el encargo y en su contrato** \
**DADO** el encargo de referencia, con «PDF generado», y que después el diseñador borra del fichero del catálogo el tipo de sus entregables, la orden 140-110 y uno de sus dos tipos de documentación, y reinicia la herramienta \
**CUANDO** lo pone en preparación, cambia de 8 a 10 las horas de la 140-110 del segundo entregable y genera el contrato \
**ENTONCES** el PDF muestra los tres entregables y los dos tipos de documentación con sus descripciones, y un total de 465,12 €

**CA-13 — El contrato nuevo lleva los datos actuales del diseñador** \
**DADO** el encargo de referencia, con «PDF generado», y que después el diseñador cambia el IBAN en su fichero y reinicia la herramienta \
**CUANDO** pone el encargo en preparación y genera el contrato \
**ENTONCES** el PDF nuevo muestra el IBAN nuevo, y no el anterior \
**Y** hasta ese momento, el PDF anterior seguía sin cambios

### Dos ventanas

**CA-14 — Una ventana atrasada no deshace lo corregido en otra** \
**DADO** que el encargo de referencia está abierto en dos ventanas con «PDF generado», y que en la primera el diseñador lo pone en preparación y cambia el proyecto a «Reforma de baño y aseo» \
**CUANDO** en la segunda lo pone en preparación \
**ENTONCES** no aparece ningún error, y la segunda ventana muestra el encargo «en preparación», con el proyecto «Reforma de baño y aseo», y deja editarlo

## Tickets

### E5-H1.T1 - Poner en preparación un encargo con PDF generado

**Naturaleza:** Funcionalidad · **Capas:** Aplicación, Interfaz \
**Entrega:** desde la página de un encargo con «PDF generado», el diseñador lo devuelve a «en preparación» con una sola acción, que se guarda, y puede volver a editarlo todo; si no se puede guardar, se avisa y sigue bloqueado. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-14. \
**Depende de:** E3-H1.T7 \
**Talla:** M. Seis criterios y dos capas, pero con una sola operación, un botón y un texto; E3-H1.T7 deja hechos el aviso y volver a pintar la página. Menor que E3-H1.T7 (L), que toca casi todos los componentes. Si volver a pintar la página no sirve para pasar de solo lectura a edición, sube a L. \
**Riesgo:** medio \
**Nota de riesgo:** las ventanas comparten el mismo encargo en memoria: si falla el guardado, quedaría editable en pantalla y bloqueado en disco, y solo se notaría al reiniciar; probar el fallo mirando también desde otra ventana y con un repositorio nuevo. Un campo que siga en solo lectura no da ningún error: CA-2 tiene que recorrerlos todos. La segunda ventana se pintó antes del cambio: probar que muestra lo corregido en la primera. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1, C-APP-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Las notas del bloqueo y del aviso, en «Pendiente de las historias de E3», se quitan del README de E5. *(propia)*

### E5-H1.T2 - Generar de nuevo el contrato corregido

**Naturaleza:** Funcionalidad · **Capas:** Aplicación \
**Entrega:** un encargo que ya tenía PDF se genera otra vez con sus datos y la fecha del momento; en el directorio de salida queda solo el PDF nuevo, aunque falte el anterior, y si no se puede generar, se conservan el anterior y las correcciones. Cierra CA-6, CA-7, CA-8, CA-9, CA-10. \
**Depende de:** E5-H1.T1 \
**Talla:** M. Cinco criterios con varios casos cada uno: tres nombres en CA-8, seis combinaciones en CA-9 y dos causas en CA-10. Apenas debería haber código nuevo, porque la escritura y el borrado llegan de E3-H1.T4. Entre S y M, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** borrar el PDF que no es no se puede deshacer ni avisa: de «Pérez/Hijos» a «Pérez-Hijos» el nombre del fichero no cambia, y comparar clientes en vez de ficheros borraría el PDF recién generado; los tests tienen que mirar todo el contenido del directorio, no solo si está el nuevo. Que el fichero exista no demuestra que se haya sustituido: comprobar su contenido. Si aparece un fallo en lo que entregó E3, se corrige aquí. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1, C-APP-2
- La nota sobre el nombre del fichero (RF-23), en «Pendiente de las historias de E3», se quita del README de E5. *(propia)*

### E5-H1.T3 - Corregir un encargo después de cambiar los ficheros del diseñador

**Naturaleza:** Funcionalidad · **Capas:** Aplicación \
**Entrega:** el encargo y su contrato nuevo conservan lo que tenían aunque cambie el catálogo, y llevan los datos actuales del diseñador; un test recorre la épica entera. Cierra CA-11, CA-12, CA-13. \
**Depende de:** E5-H1.T1; E5-H1.T2 (solo impide cerrar: el recorrido de la épica genera de nuevo); E3-H2 y E3-H3 (solo impiden cerrar: la épica se recorre con el contrato completo) \
**Talla:** M. Tres criterios y seguramente nada de código de producción, pero cada uno pide reiniciar la herramienta con otros ficheros, y se añade el recorrido de la épica. Como E3-H3.T3 (M), que también cierra su épica. \
**Riesgo:** bajo \
**Nota de riesgo:** si el catálogo cambiado no llega a cargarse, el test pasa sin probar nada: comprobar en el mismo test que un encargo nuevo sí toma la tarifa de 25 €/h. La orden borrada del catálogo es el caso menos probado hasta ahora: si la página buscara la orden en el catálogo, fallaría al abrir el encargo o al cambiar sus horas. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2, N-FUN-3 + C-APP-1, C-APP-2

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E5-H1.T1 | — |
| CA-2 | E5-H1.T1 | — |
| CA-3 | E5-H1.T1 | — |
| CA-4 | E5-H1.T1 | — |
| CA-5 | E5-H1.T1 | — |
| CA-6 | E5-H1.T2 | E5-H1.T1 |
| CA-7 | E5-H1.T2 | E5-H1.T1 |
| CA-8 | E5-H1.T2 | E5-H1.T1 |
| CA-9 | E5-H1.T2 | E5-H1.T1 |
| CA-10 | E5-H1.T2 | E5-H1.T1 |
| CA-11 | E5-H1.T3 | E5-H1.T1 |
| CA-12 | E5-H1.T3 | E5-H1.T1 |
| CA-13 | E5-H1.T3 | E5-H1.T1 |
| CA-14 | E5-H1.T1 | — |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E3-H1.T7 - El encargo con «PDF generado», en solo lectura"]) --> T1
  EXT2(["E3-H2 - Detallar el precio en el contrato"]) -.-> T3
  EXT3(["E3-H3 - Tener el contrato ya firmado"]) -.-> T3
  T1["E5-H1.T1 - Poner en preparación un encargo con PDF generado"]
  T2["E5-H1.T2 - Generar de nuevo el contrato corregido"]
  T3["E5-H1.T3 - Corregir un encargo después de cambiar los ficheros del diseñador"]
  T1 --> T2
  T1 --> T3
  T2 -.-> T3
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E5-H1.T1 | E5-H1.T2 y E5-H1.T3 no pueden empezar sin él | — |
| 2 | E5-H1.T2 | Más riesgo que E5-H1.T3, que no se puede cerrar sin él | E5-H1.T3 (hasta cerrar) |
| 3 | E5-H1.T3 | Recorre la épica entera, así que va el último | E5-H1.T2 (hasta cerrar) |
