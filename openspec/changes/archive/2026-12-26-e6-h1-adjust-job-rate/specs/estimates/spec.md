# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
