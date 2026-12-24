# Spec Delta

## ADDED Requirements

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
