# estimates Specification

## Purpose

Estimar cada entregable de un encargo por órdenes de trabajo: qué órdenes trae, las horas
de cada una y los importes que salen de ellas, tal como el diseñador los ve y los escribe
en la página del encargo (RF-14, RF-15, RF-17, RF-21, RF-35, RF-39, RF-41).

## Requirements

### Requirement: Órdenes habituales al añadir un entregable
Al añadir un entregable, SHALL traer sin horas las órdenes habituales de su tipo, tal como
están en el fichero del catálogo en ese momento, en el orden en que aparecen en él. El entregable y
cada una de sus órdenes MUST importar 0,00 € mientras no tengan horas. Un tipo sin órdenes
habituales da un entregable sin órdenes (RF-41).

#### Scenario: Un entregable nuevo trae las órdenes habituales de su tipo, sin horas
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador le añade un entregable de tipo «Perspectiva peatonal interior»
- **THEN** el entregable muestra las órdenes de la 140-100 «Render - Dirección creativa» a la 140-111 «Render – Postproducción y generación de entregables», en ese orden y sin horas
- **AND** cada orden y el entregable tienen un importe de 0,00 €

#### Scenario: Las órdenes habituales son las que dice el fichero del catálogo
- **GIVEN** que en el fichero del catálogo la «Perspectiva de planta con corte superior» tiene como órdenes habituales solo la 140-100 y la 140-110, y se ha reiniciado la herramienta
- **WHEN** el diseñador añade ese tipo de entregable al encargo 20260031
- **THEN** el entregable trae solo la 140-100 y la 140-110, sin horas

#### Scenario: Las órdenes siguen el orden del catálogo, no el de la lista del tipo
- **GIVEN** que en el fichero del catálogo la «Perspectiva de planta con corte superior» tiene como órdenes habituales la 140-110 y la 140-100, en ese orden, y se ha reiniciado la herramienta
- **WHEN** el diseñador añade ese tipo de entregable al encargo 20260031
- **THEN** el entregable muestra primero la 140-100 y después la 140-110, que es el orden en que están en el catálogo

#### Scenario: Las órdenes siguen el orden del catálogo, aunque no sea el de los códigos
- **GIVEN** que en el fichero del catálogo la 140-102 está antes que la 140-101, y se ha reiniciado la herramienta
- **WHEN** el diseñador añade una «Perspectiva peatonal interior» al encargo 20260031
- **THEN** el entregable muestra la 140-100, la 140-102, la 140-101 y, después, las órdenes de la 140-103 a la 140-111

#### Scenario: Un tipo sin órdenes habituales da un entregable sin órdenes
- **GIVEN** que en el fichero del catálogo la «Perspectiva de planta con corte superior» no tiene órdenes habituales, y se ha reiniciado la herramienta
- **WHEN** el diseñador añade ese tipo de entregable al encargo 20260031
- **THEN** el entregable dice «Este entregable no tiene órdenes de trabajo.» y su importe es 0,00 €

### Requirement: Cada orden conserva en el encargo su descripción y su tarifa
Cuando una orden entra por primera vez en un encargo, al añadir un entregable o al
añadírsela a uno, SHALL tomar la descripción y la tarifa del catálogo en ese momento, y el
encargo MUST conservarlas para todos sus entregables mientras alguno tenga esa orden,
aunque el catálogo cambie. Si el diseñador cambia la tarifa en el encargo, SHALL conservarse la
pactada. Si ningún entregable del encargo la tiene ya, al volver a entrar
SHALL tomar las del catálogo (RF-16, RF-39, RF-42).

#### Scenario: Un cambio en el catálogo no cambia una orden ya añadida
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h
- **WHEN** la tarifa de la 140-100 se cambia a 25,00 €/h en el fichero del catálogo y se reinicia la herramienta
- **THEN** la 140-100 de ese entregable sigue a 22,00 €/h, con la descripción que tenía

#### Scenario: Otro entregable del mismo encargo toma la tarifa ya fijada
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade al encargo otra «Perspectiva peatonal interior»
- **THEN** la 140-100 del entregable nuevo está a 22,00 €/h

#### Scenario: Otro encargo toma la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade una «Perspectiva peatonal interior» al encargo 20260032
- **THEN** la 140-100 de ese entregable está a 25,00 €/h

#### Scenario: Lo fijado se olvida cuando ningún entregable tiene ya la orden
- **GIVEN** que el encargo 20260031 tiene una sola «Perspectiva peatonal interior», con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador quita ese entregable y añade otra «Perspectiva peatonal interior»
- **THEN** la 140-100 del entregable nuevo está a 25,00 €/h

#### Scenario: Una orden vuelta a añadir toma la tarifa que otro entregable conserva
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», las dos con la 140-109 a 22,00 €/h; que se ha quitado la 140-109 de la primera, y que después su tarifa se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador vuelve a añadir la 140-109 a la primera
- **THEN** la 140-109 de la primera está a 22,00 €/h, porque la segunda la conserva

#### Scenario: Una orden que ya no está en ningún entregable vuelve a entrar con la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior» con la 140-109 a 22,00 €/h, y que después su tarifa se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador quita la 140-109 de las dos y la vuelve a añadir a una
- **THEN** la 140-109 de ese entregable está a 25,00 €/h

#### Scenario: Un cambio en el catálogo no pisa la tarifa pactada
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** su tarifa se cambia a 25 €/h en el fichero del catálogo y se reinicia la herramienta
- **THEN** el encargo sigue con la 140-100 a 30,00 €/h y un total de 464,64 €

#### Scenario: Lo que se añade después entra con la tarifa pactada
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** el diseñador quita la 140-100 de un entregable y la vuelve a añadir, o añade un entregable que la trae entre sus órdenes habituales
- **THEN** la orden entra a 30,00 €/h

#### Scenario: La tarifa pactada se olvida si la orden sale de todo el encargo
- **GIVEN** el encargo de referencia, con la 150-102, que solo está en el primer entregable, cambiada a 30 €/h
- **WHEN** el diseñador quita ese entregable y después añade la 150-102 a otro
- **THEN** entra a 22,00 €/h, sin ningún aviso sobre la tarifa

#### Scenario: Quitar la orden de todos los entregables olvida la tarifa pactada
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** el diseñador la quita de los tres entregables y la vuelve a añadir a uno
- **THEN** entra a 22,00 €/h

### Requirement: El lugar de una orden se pone al día con el catálogo
Al contrario que la descripción y la tarifa, el lugar de una orden en el catálogo no queda
fijado: al entrar un entregable con una orden que el encargo ya tiene, o al añadir a un
entregable una orden que el encargo ya tiene, SHALL ponerse al día su lugar en todos los
entregables del encargo que la tienen, sin tocar sus horas. Las órdenes que no entran
conservan el lugar que tenían, así que, después de reordenar el catálogo, un entregable
MAY no seguir el orden actual (RF-39, RF-41).

#### Scenario: Un cambio de lugar en el catálogo se aplica al añadir otro entregable
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con 8 horas en la 140-110, y que después la 140-102 se ha puesto antes de la 140-101 en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade al encargo otra «Perspectiva peatonal interior»
- **THEN** el entregable nuevo muestra la 140-100, la 140-102, la 140-101 y después las órdenes de la 140-103 a la 140-111
- **AND** el primero se muestra igual, con sus 8 horas en la 140-110

#### Scenario: Un cambio de lugar en el catálogo se aplica al añadir esa orden a otro entregable
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 150-102 con 0,7 horas, y que después la categoría 150 se ha puesto antes de la 140 en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade la 150-102 a la segunda
- **THEN** los dos entregables muestran la 150-102 en el mismo sitio, entre la 140-102 y la 140-103, porque toma el lugar que ahora le da el catálogo y las órdenes de la 140 conservan el suyo
- **AND** la 150-102 del primero conserva sus 0,7 horas

### Requirement: Escribir las horas de una orden
Las horas de cada orden SHALL escribirse en su campo de la página del encargo, y se
guardan al salir del campo, solo si han cambiado. Cada entregable MUST tener sus propias
horas, aunque sea del mismo tipo que otro. Al cambiar las horas, el importe de la orden y
el del entregable SHALL verse recalculados sin más acciones (RF-14, RF-17, RNF-7).

#### Scenario: Con las horas sale el importe de cada orden y del entregable
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida
- **WHEN** el diseñador escribe 0,7 horas en la 140-108 y 8 horas en la 140-110
- **THEN** la 140-108 muestra 15,40 €, la 140-110 muestra 56,00 € y el entregable, 71,40 €

#### Scenario: Las horas se pueden cambiar
- **GIVEN** que la 140-110 de la «Perspectiva peatonal interior» del encargo 20260031 tiene 8 horas y el entregable importa 71,40 €
- **WHEN** el diseñador cambia sus horas a 7
- **THEN** la 140-110 muestra 49,00 € y el entregable, 64,40 €

#### Scenario: El importe de una orden se redondea al céntimo, y el medio céntimo hacia arriba
- **GIVEN** que en el fichero del catálogo la 140-100 tiene una tarifa de 22,50 €/h, y se ha reiniciado la herramienta
- **WHEN** el diseñador escribe 0,33 horas en la 140-100 de un entregable nuevo
- **THEN** la orden muestra 7,43 €

#### Scenario: El importe del entregable suma los importes ya redondeados
- **GIVEN** que en el fichero del catálogo la 140-100 y la 140-102 tienen una tarifa de 22,50 €/h, y se ha reiniciado la herramienta
- **WHEN** el diseñador escribe 0,33 horas en cada una, en un entregable nuevo
- **THEN** el entregable muestra 14,86 €, y no 14,85 €

#### Scenario: Cada entregable tiene su propia estimación
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», sin horas
- **WHEN** el diseñador escribe 8 horas en la 140-110 del primero
- **THEN** el segundo sigue sin horas y con 0,00 €

#### Scenario: Las horas se conservan al volver a abrir el encargo
- **GIVEN** que el diseñador ha escrito 8 horas en la 140-110 de un entregable del encargo 20260031 y ha salido del campo
- **WHEN** vuelve a abrir el encargo
- **THEN** la 140-110 de ese entregable tiene 8 horas y 56,00 €

#### Scenario: Salir del campo sin cambiar las horas no guarda nada
- **GIVEN** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas
- **WHEN** el diseñador entra en su campo y sale sin cambiarlo
- **THEN** el encargo no se guarda

### Requirement: Solo horas válidas
Las horas SHALL escribirse con coma decimal, sin signo y con como mucho 2 decimales. Si lo
escrito no lo cumple, el campo MUST mostrar debajo un error en castellano que diga cómo se
escriben, conservar lo escrito para corregirlo, y la orden MUST conservar sus horas y su
importe anteriores (RF-14, RNF-10).

#### Scenario: Unas horas no válidas no cambian la orden
- **GIVEN** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas y 56,00 €
- **WHEN** el diseñador escribe en ella `0,333`, `-1`, `abc` o `0.5` y sale del campo
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €
- **AND** al volver a abrir el encargo, la orden tiene 8 horas

#### Scenario: Unas horas válidas quitan el error
- **GIVEN** que el campo de la 140-110 de un entregable del encargo 20260031 muestra un error por `0.5`
- **WHEN** el diseñador escribe `0,5` y sale del campo
- **THEN** el error desaparece y la orden muestra 3,50 €

### Requirement: Horas cuyo importe no se puede calcular
Unas horas con formato válido SHALL rechazarse como las no válidas si su importe, el del
entregable o los del encargo, sea o no urgente en ese momento, no se pueden calcular al
céntimo con la urgencia marcada y sin marcar. El campo MUST mostrar debajo un error en
castellano y la orden MUST conservar sus horas y su importe. No hay un máximo de horas: lo
pone el importe y depende de la tarifa de la orden (RF-14, RF-17, RF-37, RNF-3, RNF-10).

#### Scenario: Unas horas cuyo importe no se puede calcular no cambian la orden
- **GIVEN** que la 140-100 de un entregable del encargo 20260031 tiene 8 horas y 176,00 €, a 22,00 €/h
- **WHEN** el diseñador escribe en ella un 1 seguido de 25 ceros, sin separadores, y sale del campo
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 176,00 €
- **AND** al volver a abrir el encargo, la orden tiene 8 horas

#### Scenario: Unas horas cuyo total del encargo no se puede calcular no cambian la orden
- **GIVEN** que la 140-100 de un entregable del encargo 20260031, el único con horas, tiene 8 horas y 176,00 €, a 22,00 €/h
- **WHEN** el diseñador escribe en ella un 4 seguido de 24 ceros, sin separadores, y sale del campo (su importe, 88.000.000.000.000.000.000.000.000,00 €, cabe, pero el total con el IVA no)
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 176,00 €
- **AND** la lista de encargos se abre y muestra para el encargo un total de 212,96 €

#### Scenario: Unas horas con las que dos entregables no caben juntos no cambian la orden
- **GIVEN** que un entregable del encargo 20260031 tiene la 140-110, a 7,00 €/h, con un 78 seguido de 23 ceros de horas (54.600.000.000.000.000.000.000.000,00 €), y otro entregable tiene la 140-110 sin horas
- **WHEN** el diseñador escribe en la del otro entregable un 78 seguido de 23 ceros, sin separadores, y sale del campo (cada entregable cabe por separado, pero el subtotal de los dos no)
- **THEN** ve un error en el campo, en castellano, y la orden sigue sin horas

#### Scenario: Unas horas que solo caben si el encargo no es urgente no cambian la orden
- **GIVEN** que la 140-110 de un entregable del encargo 20260031, que no es urgente, tiene 8 horas y 56,00 €, a 7,00 €/h, y es la única orden con horas
- **WHEN** el diseñador escribe en ella un 1 seguido de 25 ceros, sin separadores, y sale del campo (el total sin recargo cabe, pero con él no)
- **THEN** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €

### Requirement: Una orden sin horas
Una orden con el campo de horas vacío o con 0 horas SHALL quedar sin horas: cuenta como 0
horas, importa 0,00 € y su campo se ve vacío (RF-41).

#### Scenario: Borrar las horas deja la orden sin horas
- **GIVEN** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas
- **WHEN** el diseñador borra sus horas o escribe 0, y sale del campo
- **THEN** la orden muestra 0,00 € y el entregable baja 56,00 €

### Requirement: Desglose del entregable en el encargo
La página del encargo SHALL mostrar, por cada entregable, sus órdenes con el código, la
descripción, las horas, la tarifa en €/h y el importe, y el importe del entregable, sin
generar el PDF (RF-21).

#### Scenario: El desglose del entregable se ve dentro del encargo
- **GIVEN** que la «Perspectiva peatonal interior» del encargo 20260031 tiene 0,5 h en la 140-100, 0,3 en la 140-102, 0,2 en la 140-103, 0,5 en la 140-104, 0,4 en la 140-105, 0,2 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111
- **WHEN** el diseñador abre el encargo
- **THEN** cada orden muestra su código, descripción, horas, tarifa e importe; por ejemplo, 140-110 «Render – Renderizado», 8 h, 7,00 €/h, 56,00 €
- **AND** el entregable muestra 117,60 €

#### Scenario: Un entregable añadido antes de las órdenes no tiene ninguna
- **GIVEN** que el encargo 20260025 tiene una «Perspectiva peatonal interior» guardada con una versión de la herramienta anterior a las órdenes de trabajo
- **WHEN** el diseñador abre el encargo
- **THEN** el entregable dice «Este entregable no tiene órdenes de trabajo.» y su importe es 0,00 €

### Requirement: Los importes no se escriben a mano
El importe de cada orden, el del entregable y los del encargo (el subtotal, el recargo por
urgencia, el IVA, el total, el anticipo y el último pago) MUST NOT poder escribirse ni
cambiarse directamente: solo cambian al cambiar las horas, las tarifas, las órdenes, los
entregables o la marca de urgente (RF-35).

#### Scenario: Los importes solo se leen
- **GIVEN** que el encargo 20260031 tiene un entregable con horas
- **WHEN** el diseñador intenta cambiar directamente el importe de una orden o el del entregable
- **THEN** no puede: no hay ningún campo en el que escribirlos

#### Scenario: Los importes del encargo solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador intenta cambiar directamente el subtotal, el IVA, el total, el anticipo o el último pago
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las tarifas, las órdenes, los entregables y la marca de urgente

#### Scenario: El recargo solo se lee
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador intenta cambiar directamente el recargo por urgencia
- **THEN** no puede: no hay ningún campo en el que escribirlo, y solo cambia a través de las horas, las tarifas, las órdenes, los entregables y la marca de urgente

### Requirement: Añadir una orden a un entregable
A un entregable SHALL poder añadírsele cualquier orden del catálogo, sea de la categoría
que sea. Entra sin horas, con un importe de 0,00 €, y se muestra en su sitio según el orden
del catálogo. Para elegirla, las órdenes del catálogo SHALL verse agrupadas en sus
categorías, cada una con su código, su descripción y su tarifa. Una categoría MUST NOT
poder añadirse, y una orden que el entregable ya tiene MUST NOT poder añadirse otra vez;
otro entregable del mismo encargo sí puede tenerla (RF-14).

#### Scenario: A un entregable se le cargan órdenes de otras categorías
- **GIVEN** que una «Perspectiva peatonal interior» del encargo 20260031 tiene 1 h en la 140-100, 0,3 en la 140-102, 0,3 en la 140-103, 0,2 en la 140-104, 0,5 en la 140-105, 0,7 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111, e importa 137,40 €
- **WHEN** el diseñador le añade la 130-100 con 0,1 horas, la 130-102 con 0,2 y la 150-102 con 0,7
- **THEN** esas órdenes muestran 2,20 €, 4,40 € y 15,40 €, y el entregable pasa a 159,40 €

#### Scenario: Una orden añadida entra sin horas, con la descripción y la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida
- **WHEN** el diseñador le añade la 150-102
- **THEN** el entregable muestra la 150-102 «Modelado mobiliario – Modelado ortogonal», sin horas, a 22,00 €/h y con 0,00 €

#### Scenario: Las órdenes de un entregable van en el orden del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con sus órdenes habituales
- **WHEN** el diseñador le añade la 150-102 y, después, la 130-102
- **THEN** el entregable muestra primero la 130-102, después de la 140-100 a la 140-111 y, al final, la 150-102

#### Scenario: Se puede elegir cualquiera de las 29 órdenes del catálogo, agrupadas en sus 7 categorías
- **GIVEN** que la herramienta se ha arrancado sin configuración propia y el encargo 20260031 tiene un entregable
- **WHEN** el diseñador va a añadirle una orden
- **THEN** puede elegir entre las 29 órdenes de la plantilla de presupuesto, agrupadas bajo las categorías 100, 110, 120, 130, 140, 150 y 160, en ese orden, cada una con el código, la descripción y la tarifa de la plantilla

#### Scenario: Una categoría no se puede estimar
- **GIVEN** que el encargo 20260031 tiene un entregable
- **WHEN** el diseñador intenta añadirle la 140 «Imagen estática, render»
- **THEN** no puede elegirla: solo se añaden órdenes

#### Scenario: Una orden no puede estar dos veces en el mismo entregable
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 140-110 y a la segunda se le ha quitado
- **WHEN** el diseñador intenta añadir la 140-110 a cada una
- **THEN** a la primera no puede añadírsela otra vez, y a la segunda sí

### Requirement: Quitar una orden de un entregable
Cualquier orden de un entregable SHALL poder quitarse con una sola acción, sin pedir
confirmación, y se guarda al momento. Con ella desaparecen sus horas y su importe, y el
importe del entregable baja en lo que importaba. Una orden quitada SHALL poder volver a
añadirse, y vuelve sin horas y en su sitio. Un entregable MAY quedarse sin órdenes: sigue
en el encargo, importa 0,00 € y admite órdenes nuevas (RF-42).

#### Scenario: Al quitar una orden desaparecen sus horas y su importe, sin pedir confirmación
- **GIVEN** que un entregable del encargo 20260031 tiene la 140-109 con 0,2 horas a 22,00 €/h
- **WHEN** el diseñador quita la 140-109
- **THEN** la orden desaparece del entregable sin que se pida confirmación, y el importe del entregable baja 4,40 €

#### Scenario: Una orden quitada se puede volver a añadir, sin horas y en su sitio
- **GIVEN** que al entregable del encargo 20260031 se le ha quitado la 140-109, que tenía 0,2 horas
- **WHEN** el diseñador la vuelve a añadir
- **THEN** aparece entre la 140-108 y la 140-110, sin horas y con 0,00 €

#### Scenario: Un entregable puede quedarse sin órdenes
- **GIVEN** que un entregable del encargo 20260031 tiene órdenes con horas
- **WHEN** el diseñador quita todas sus órdenes
- **THEN** el entregable sigue en el encargo, dice «Este entregable no tiene órdenes de trabajo.» y su importe es 0,00 €
- **AND** se le pueden volver a añadir órdenes

### Requirement: Precio del encargo en su página
La página del encargo SHALL mostrar el subtotal, el IVA, el importe total, el anticipo y el
último pago del encargo, sin generar el PDF y con el importe total en negrita. Si el encargo
es urgente, SHALL mostrar además «Recargo por urgencia (50 %)» entre el subtotal y el IVA,
también cuando es de 0,00 €; si no lo es, MUST NOT aparecer esa línea (RF-17, RF-21, RF-37,
RNF-3).

#### Scenario: El precio del encargo cuadra con el contrato 20240024
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador abre el encargo, sin generar el PDF
- **THEN** ve un subtotal de 370,40 €, IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

#### Scenario: El precio del encargo cuadra con el contrato 20230023
- **GIVEN** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV (373,50 €), y la «Perspectiva 1080 – detalle mueble de tv», con el aparador (82,20 €)
- **WHEN** el diseñador abre el encargo
- **THEN** ve un subtotal de 455,70 €, IVA 95,70 €, total 551,40 €, anticipo 275,70 € y último pago 275,70 €

#### Scenario: El IVA y el anticipo se redondean con el medio céntimo hacia arriba
- **GIVEN** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,5 en la 140-110 (subtotal 102,50 €)
- **WHEN** el diseñador abre el encargo
- **THEN** ve IVA 21,53 €, total 124,03 €, anticipo 62,02 € y último pago 62,01 €

#### Scenario: Un encargo sin horas tiene todos los importes a cero
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas
- **WHEN** el diseñador abre el encargo
- **THEN** ve un subtotal, IVA, total, anticipo y último pago de 0,00 €

#### Scenario: El precio de un encargo urgente lleva la línea del recargo
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador lo abre
- **THEN** ve, en este orden, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

### Requirement: El precio del encargo se pone al día solo
Cada cambio confirmado en la página del encargo que mueve un importe (unas horas, una tarifa,
quitar un entregable, quitar una orden, o marcar o desmarcar la urgencia) SHALL poner al día el
subtotal, el recargo por urgencia si lo hay, el IVA, el total, el anticipo y el último pago,
sin ningún paso más del diseñador, sin volver a cargar la página y en 1 segundo o menos con 10
entregables de 12 órdenes (RF-16, RF-17, RF-37, RNF-5, RNF-7).

#### Scenario: Al quitar un entregable, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador quita la «Perspectiva inodoro 4K» y lo confirma
- **THEN** ve, sin hacer nada más, un subtotal de 277,00 €, IVA 58,17 €, total 335,17 €, anticipo 167,59 € y último pago 167,58 €

#### Scenario: Al cambiar unas horas, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas
- **THEN** ve, sin hacer nada más, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

#### Scenario: Al quitar una orden con horas, el precio se recalcula solo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €)
- **WHEN** el diseñador quita la 140-109, con 0,2 horas a 22,00 €/h, de la «Perspectiva baño 4K»
- **THEN** ve, sin hacer nada más, un subtotal de 366,00 €, IVA 76,86 €, total 442,86 €, anticipo 221,43 € y último pago 221,43 €

#### Scenario: El precio se actualiza en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador cambia las horas de una orden
- **THEN** ve los importes del encargo actualizados en 1 segundo o menos

#### Scenario: El precio recalculado incluye lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas y, después, quita en la segunda la 140-109 de la «Perspectiva baño 4K»
- **THEN** la segunda pestaña muestra un subtotal de 359,00 €, IVA 75,39 €, total 434,39 €, anticipo 217,20 € y último pago 217,19 €

#### Scenario: Al marcar la urgencia, el precio lleva el recargo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y no es urgente
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve, sin hacer nada más, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

#### Scenario: Al desmarcar la urgencia, vuelve el precio de antes
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y está marcado como urgente
- **WHEN** el diseñador lo desmarca
- **THEN** no aparece ningún recargo, y ve IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

#### Scenario: El recargo se redondea con el medio céntimo hacia arriba
- **GIVEN** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,11 en la 140-110 (subtotal 99,77 €)
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve un recargo de 49,89 €, IVA 31,43 €, total 181,09 €, anticipo 90,55 € y último pago 90,54 €

#### Scenario: En un encargo urgente, cambiar unas horas recalcula también el recargo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K» (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €), y está marcado como urgente
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas
- **THEN** ve, sin hacer nada más, un subtotal de 363,40 €, un recargo de 181,70 €, IVA 114,47 €, total 659,57 €, anticipo 329,79 € y último pago 329,78 €

#### Scenario: Un encargo urgente sin horas muestra el recargo a cero
- **GIVEN** un encargo con una «Perspectiva peatonal interior» sin horas
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve un recargo por urgencia de 0,00 € y un total de 0,00 €

#### Scenario: La urgencia se aplica en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador lo marca como urgente y después lo desmarca
- **THEN** las dos veces ve los importes y los plazos actualizados en 1 segundo o menos

### Requirement: El precio al salir de un campo sin cambiarlo
Al salir de un campo sin haberlo cambiado, los importes SHALL mostrar lo que el encargo tiene
en ese momento, incluido lo confirmado en otra pestaña, también si en ella se ha marcado o
desmarcado la urgencia (RNF-7).

#### Scenario: Al salir de un campo sin tocarlo, el precio incluye lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas y, después, en la segunda sale del campo de la 140-100 de ese entregable sin tocarlo
- **THEN** la segunda pestaña muestra 110,60 € en el entregable, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

#### Scenario: Al salir de un campo sin tocarlo, se ve la urgencia marcada en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda sale de un campo sin tocarlo
- **THEN** la segunda pestaña muestra la casilla «Urgente» marcada, un recargo de 185,20 €, un total de 672,28 € y un plazo de cambios de 0 días laborables

### Requirement: Plazos del encargo en su página
La página del encargo SHALL mostrar el total de horas, el plazo de realización y el plazo
de cambios del encargo, sin generar el PDF. Las horas MUST escribirse con la coma decimal
y sin ceros de más, y las horas y los días, con su singular y su plural: «1 hora», «33,2
horas», «0 horas», «1 día laborable», «5 días laborables», «0 días laborables» (RF-18,
RF-19, RF-21, RNF-10). Las horas se escriben sin separador de miles.

#### Scenario: Los plazos cuadran con el contrato 20240024
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario, la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador abre el encargo, sin generar el PDF
- **THEN** ve un total de 33,2 horas, un plazo de realización de 5 días laborables y un plazo de cambios de 10 días laborables

#### Scenario: Los plazos cuadran con el contrato 20230023
- **GIVEN** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV, y la «Perspectiva 1080 – detalle mueble de tv», con el aparador
- **WHEN** el diseñador abre el encargo
- **THEN** ve un total de 26,85 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

#### Scenario: Un encargo sin horas tiene los plazos a cero
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas
- **WHEN** el diseñador abre el encargo
- **THEN** ve un total de 0 horas, un plazo de realización de 0 días laborables y un plazo de cambios de 0 días laborables

### Requirement: Los plazos del encargo se ponen al día solos
Cada cambio confirmado en la página del encargo que mueve un plazo (cambiar unas horas, quitar
un entregable, quitar una orden, o marcar o desmarcar la urgencia) SHALL poner al día el total
de horas, el plazo de realización y el plazo de cambios, sin ningún paso más del diseñador, sin
volver a cargar la página y en 1 segundo o menos con 10 entregables de 12 órdenes (RF-18,
RF-19, RNF-5, RNF-7).

#### Scenario: El plazo de realización redondea hacia arriba, y el de cambios es el doble
- **GIVEN** que el único entregable de un encargo no tiene horas
- **WHEN** el diseñador escribe en la 140-110 8 horas, después 8,01 y después 32, confirmando cada una
- **THEN** ve, sin hacer nada más, un plazo de realización de 1 día laborable y de cambios de 2 días laborables; después, de 2 y 4 días laborables; y, por último, de 4 y 8 días laborables

#### Scenario: Las horas de una orden a 0 €/h cuentan para el plazo
- **GIVEN** que el único entregable de un encargo, una «Perspectiva peatonal interior», no tiene horas
- **WHEN** el diseñador escribe 1 hora en la 140-107 «Render – Adquisición de mapas o texturas», a 0,00 €/h, y lo confirma
- **THEN** ve, sin hacer nada más, el importe total del encargo en 0,00 €, un total de 1 hora y un plazo de realización de 1 día laborable

#### Scenario: Al quitar una orden, el total de horas baja
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador quita la 140-109, con 0,2 horas, de la «Perspectiva baño 4K»
- **THEN** ve, sin hacer nada más, un total de 33 horas, un plazo de realización de 5 días laborables y un plazo de cambios de 10 días laborables

#### Scenario: Al cambiar unas horas, los plazos se recalculan solos
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas
- **THEN** ve, sin hacer nada más, un total de 32 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

#### Scenario: Al quitar un entregable, los plazos se recalculan solos
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** el diseñador quita la «Perspectiva inodoro 4K», con 9,7 horas, y lo confirma
- **THEN** ve, sin hacer nada más, un total de 23,5 horas, un plazo de realización de 3 días laborables y un plazo de cambios de 6 días laborables

#### Scenario: Los plazos se actualizan en 1 segundo o menos en un encargo grande
- **GIVEN** un encargo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador cambia las horas de una orden
- **THEN** ve el total de horas y los plazos actualizados en 1 segundo o menos

#### Scenario: Los plazos recalculados incluyen lo confirmado en otra pestaña
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos pestañas
- **WHEN** el diseñador cambia en la primera la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas y, después, quita en la segunda la 140-109 de la «Perspectiva baño 4K»
- **THEN** la segunda pestaña muestra un total de 31,8 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

#### Scenario: Al marcar la urgencia, el plazo de cambios pasa a cero
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, tiene 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve, sin hacer nada más, un plazo de cambios de 0 días laborables, y el de realización sigue en 5

#### Scenario: Al desmarcar la urgencia, vuelve el plazo de cambios
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está marcado como urgente
- **WHEN** el diseñador lo desmarca
- **THEN** ve, sin hacer nada más, un plazo de cambios de 10 días laborables

### Requirement: El total de horas y los plazos no se escriben a mano
El total de horas, el plazo de realización y el plazo de cambios del encargo MUST NOT poder
escribirse ni cambiarse directamente en la página, salvo con un plazo acordado: el de realización en
un encargo urgente (RF-38) y el de cambios en uno no urgente (RF-20). Sin él, solo cambian al cambiar
las horas, las órdenes o los entregables y, el plazo de cambios, también la marca de urgente (RF-35).

#### Scenario: El total de horas y los plazos solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador, sin que el encargo sea urgente, intenta cambiar directamente el total de horas o el plazo de realización
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes y los entregables
- **AND** el único campo de los plazos es el del plazo de cambios acordado, vacío

### Requirement: Plazo de realización acordado en la página
En un encargo urgente, y solo en él, la página SHALL tener un campo «Plazo acordado (días
laborables)», aparte de la fila «Plazo de realización», que muestra siempre el plazo que cuenta.
El campo vacío significa el calculado: MUST NOT rellenarse con él. Al salir del campo, un entero
entre 1 y 9999 queda como plazo acordado, y el campo vacío lo quita. Otro valor MUST dejar un
error en castellano debajo del campo, sin cambiar el plazo (RF-38, RF-35, RNF-10).

#### Scenario: Poner un plazo acordado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y muestra 5 días laborables de realización
- **WHEN** el diseñador escribe 3 en el plazo acordado y sale del campo
- **THEN** ve un plazo de realización de 3 días laborables
- **AND** el plazo de cambios sigue en 0 días y el total en 672,28 €

#### Scenario: Un plazo menor o mayor que el calculado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador pone 1, y después 12
- **THEN** ve 1 día laborable y después 12 días laborables

#### Scenario: Un plazo no válido no se acepta
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador escribe `0`, `-1`, `2,5` o `tres` en el plazo acordado y sale del campo
- **THEN** ve «Escribe un número entero de días, 1 o más» debajo del campo, que conserva lo escrito
- **AND** al volver a abrir el encargo, el plazo sigue siendo de 3 días laborables

#### Scenario: Un plazo demasiado grande no se acepta
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador escribe 10000 y sale del campo
- **THEN** ve «Escribe como mucho 9999 días» y el plazo sigue siendo de 3 días laborables

#### Scenario: El plazo acordado no cambia al cambiar las horas
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas
- **THEN** ve un total de 32 horas y un plazo de realización de 3 días laborables

#### Scenario: Al borrar el plazo acordado vuelve el calculado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días, tras bajar a 32 horas
- **WHEN** el diseñador borra el plazo acordado y sale del campo
- **THEN** ve, sin ningún error, un plazo de realización de 4 días laborables
- **AND** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 5

#### Scenario: Entrar y salir del campo vacío no acuerda nada
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €
- **WHEN** el diseñador entra en el plazo acordado, sale sin escribir y cambia después las horas
- **THEN** el plazo de realización sigue saliendo de las horas y el campo sigue vacío

#### Scenario: En un encargo no urgente no hay campo
- **GIVEN** que el encargo 20260031 no es urgente
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún campo en el que escribir el plazo de realización

#### Scenario: Desmarcar la urgencia no borra el plazo acordado
- **GIVEN** que el encargo 20260031, completo y urgente, tiene 33,2 horas, con un total de 672,28 €, y un plazo de realización acordado de 3 días
- **WHEN** el diseñador lo desmarca como urgente
- **THEN** ve 5 días laborables de realización y 10 de cambios, sin el campo
- **AND** al volver a marcarlo, ve 3 y 0, con el 3 en el campo

### Requirement: Cambiar la tarifa de una orden en un encargo
La tarifa de cada orden SHALL poder cambiarse en su campo de la página del encargo, y se guarda al salir
de él, solo si ha cambiado. El cambio MUST aplicarse a todos los entregables del encargo que tienen la
orden, sin tocar sus horas, los demás encargos ni el catálogo, y sin más acciones SHALL verse
recalculado todo lo que sale de ella (RF-16, RF-35, RNF-7).

#### Scenario: La tarifa cambia en todos los entregables del encargo
- **GIVEN** el encargo de referencia, el 20260031, completo y en preparación, con un total de 448,18 € y la 140-100 a 22,00 €/h en sus tres entregables, con 1, 0,5 y 0,2 horas
- **WHEN** el diseñador cambia a 30 la tarifa de la 140-100 en uno de sus entregables
- **THEN** la 140-100 está a 30,00 €/h en los tres, que importan 167,40 €, 121,60 € y 95,00 €
- **AND** ve un subtotal de 384,00 €, un total de 464,64 € y un anticipo y un último pago de 232,32 €, también el total en la lista, con las mismas horas y los mismos plazos

#### Scenario: No cambian los demás encargos ni el catálogo
- **GIVEN** el encargo de referencia y otro, el 20260032, con la 140-100 a 22,00 €/h
- **WHEN** el diseñador cambia a 30 la tarifa de la 140-100 en el encargo de referencia
- **THEN** el 20260032 sigue a 22,00 €/h y con el mismo total
- **AND** un encargo nuevo toma la 140-100 a 22,00 €/h

#### Scenario: La tarifa admite hasta 2 decimales
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador cambia la tarifa de la 140-100 a `22,50`
- **THEN** ve un subtotal de 371,25 € y un total de 449,21 €

#### Scenario: Una orden puede quedar a 0 €/h
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador cambia la tarifa de la 140-100 a `0`
- **THEN** sus importes son 0,00 € y el total, 402,93 €
- **AND** siguen igual el total de 33,2 horas y los plazos

#### Scenario: En un encargo urgente, el recargo sale de los importes nuevos
- **GIVEN** el encargo de referencia, marcado como urgente
- **WHEN** el diseñador cambia la tarifa de la 140-100 a 30
- **THEN** ve un recargo de 192,00 € y un total de 696,96 €

#### Scenario: Salir del campo sin cambiar la tarifa no guarda nada
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador entra en el campo de una tarifa y sale sin cambiarlo
- **THEN** el encargo no se guarda

#### Scenario: Cambiar una tarifa no borra lo escrito sin guardar
- **GIVEN** el encargo de referencia, con `0,333` escrito en las horas de la 140-100 del primer entregable, que muestran un error
- **WHEN** el diseñador cambia la tarifa de la 140-100 a 30 en el segundo entregable
- **THEN** el campo de las horas del primero conserva `0,333` y su error, y su orden muestra el importe de la hora que el encargo tiene, 30,00 €

#### Scenario: Si no se puede guardar la tarifa, se avisa
- **GIVEN** el encargo de referencia y que el directorio de datos no admite escritura
- **WHEN** el diseñador cambia una tarifa y sale del campo
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo conserva la tarifa escrita

### Requirement: Solo tarifas válidas
Una tarifa SHALL escribirse con coma decimal, sin signo y con como mucho 2 decimales, y MUST NOT quedar
vacía. Si no lo cumple, o si con ella los importes del encargo no se pueden calcular al céntimo, con la
urgencia marcada y sin marcar, el campo MUST mostrar debajo un error en castellano y conservar lo
escrito, y el encargo MUST conservar la tarifa anterior (RF-16, RF-37, RNF-10).

#### Scenario: Una tarifa no válida no se acepta
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** el diseñador escribe en su tarifa `-1`, `22,505`, `abc` o `22.5`, o la deja vacía, y sale del campo
- **THEN** ve un error en el campo, en castellano
- **AND** al volver a abrir el encargo, la tarifa sigue en 30,00 €/h

#### Scenario: Una tarifa cuyos importes no se pueden calcular no se acepta
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador escribe en la tarifa de la 140-100 un 1 seguido de 27 ceros y sale del campo
- **THEN** ve un error en el campo, en castellano, y el encargo conserva la tarifa de 22,00 €/h y el total de 448,18 €

### Requirement: Plazo de cambios acordado en la página
En un encargo no urgente, y solo en él, la página SHALL tener un campo «Plazo de cambios acordado (días
laborables)», aparte de la fila «Plazo de cambios», que muestra siempre el plazo que cuenta. El campo
vacío significa el calculado: MUST NOT rellenarse con él. Al salir del campo, un entero entre 1 y 9999
queda como acordado, y vacío lo quita. Otro valor MUST dejar un error en castellano debajo del campo,
sin cambiar el plazo (RF-20, RNF-10).

#### Scenario: Poner un plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador escribe 7 en el plazo de cambios acordado y sale del campo
- **THEN** ve un plazo de cambios de 7 días laborables
- **AND** el de realización sigue en 5 días laborables y el total en 448,18 €

#### Scenario: Un plazo menor o mayor que el calculado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador pone 1, y después 30
- **THEN** ve 1 día laborable y después 30 días laborables

#### Scenario: Un plazo de cambios no válido no se acepta
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador escribe `0`, `-1`, `2,5` o `tres` en el plazo de cambios acordado y sale del campo
- **THEN** ve «Escribe un número entero de días, 1 o más» debajo del campo, que conserva lo escrito
- **AND** al volver a abrir el encargo, el plazo de cambios sigue siendo de 7 días laborables

#### Scenario: Un plazo de cambios demasiado grande no se acepta
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador escribe 10000 y sale del campo
- **THEN** ve «Escribe como mucho 9999 días» y el plazo de cambios sigue siendo de 7 días laborables

#### Scenario: El plazo de cambios acordado no cambia al cambiar las horas
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas
- **THEN** ve un total de 32 horas, 4 días laborables de realización y 7 de cambios

#### Scenario: Al borrar el plazo de cambios acordado vuelve el calculado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días, tras bajar a 32 horas
- **WHEN** el diseñador borra el plazo de cambios acordado y sale del campo
- **THEN** ve, sin ningún error, un plazo de cambios de 8 días laborables
- **AND** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 10

#### Scenario: Entrar y salir del campo vacío no acuerda ningún plazo de cambios
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **WHEN** el diseñador entra en el plazo de cambios acordado, sale sin escribir y cambia después las horas
- **THEN** el plazo de cambios sigue saliendo de las horas y el campo sigue vacío

#### Scenario: El plazo acordado es solo de su encargo
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios
- **AND** otro encargo, el 20260032, tiene 10 días laborables de cambios
- **WHEN** el diseñador pone 7 en el 20260031
- **THEN** el 20260032 sigue con 10 días laborables de cambios

#### Scenario: En un encargo urgente no hay campo del plazo de cambios
- **GIVEN** que el encargo 20260031 es urgente
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún campo en el que escribir el plazo de cambios, y ve 0 días laborables de cambios

#### Scenario: Marcar urgente no borra el plazo de cambios acordado
- **GIVEN** que el encargo 20260031, completo, no urgente y en preparación, tiene 33,2 horas, con 5 días laborables de realización y 10 de cambios, y un plazo de cambios acordado de 7 días
- **WHEN** el diseñador lo marca como urgente
- **THEN** ve 0 días laborables de cambios, sin el campo
- **AND** al desmarcarlo, ve 7, con el 7 en el campo
