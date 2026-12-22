# calculations Specification

## Purpose

Calcular al céntimo y al día exactamente como dice el PRD, en un único sitio del dominio
y sin aritmética de coma flotante (ADR-0012, RNF-3).

## Requirements

### Requirement: Redondeo al céntimo
El redondeo de importes SHALL hacerse al céntimo con redondeo «mitad hacia arriba»
(`ROUND_HALF_UP`), y MUST hacerse en un único sitio del dominio.

#### Scenario: Importe de una orden
- **WHEN** se calcula el importe de 0,03 h a 22,50 €/h
- **THEN** el resultado es 0,68 € (0,675 redondeado hacia arriba)

#### Scenario: Redondeo hacia arriba en el medio céntimo
- **WHEN** se calcula el importe de 0,02 h a 33,25 €/h
- **THEN** el resultado es 0,67 € (0,665 redondeado hacia arriba; con redondeo al par saldría 0,66)

#### Scenario: Importe sin necesidad de redondeo
- **WHEN** se calcula el importe de 8 h a 7 €/h
- **THEN** el resultado es 56,00 €

### Requirement: Sin coma flotante
El dominio MUST rechazar con un error construir una cantidad a partir de un número de
coma flotante o compararla en orden (`<`, `<=`, `>`, `>=`) con uno. La igualdad (`==`,
`!=`) queda fuera: Python la permite aunque la trampa `FloatOperation` esté activa.

#### Scenario: Cantidad desde un float
- **WHEN** el dominio intenta construir una cantidad a partir del float `0.1`
- **THEN** se produce un error en lugar de una cantidad inexacta

### Requirement: Validación de horas y tarifas
Las horas y las tarifas MUST ser no negativas y tener como mucho 2 decimales; una
cantidad que no lo cumpla SHALL rechazarse con un mensaje que diga por qué. La misma
validación MUST valer para lo que llega de la interfaz y de los ficheros de
configuración.

#### Scenario: Cantidad válida
- **WHEN** se valida 0,25
- **THEN** se acepta

#### Scenario: Demasiados decimales
- **WHEN** se valida 0,125
- **THEN** se rechaza indicando que admite como mucho 2 decimales

#### Scenario: Cantidad negativa
- **WHEN** se valida -1
- **THEN** se rechaza indicando que no puede ser negativa

### Requirement: Número de contrato
El número de un encargo nuevo SHALL formarse con el año de creación (4 cifras) y un
correlativo de 4 cifras que continúa el del último encargo, sin reiniciarse al cambiar de
año. Sin encargos previos, el correlativo MUST empezar en 25. El año MUST ser el de la
hora de España en el momento de crearlo (RF-2).

#### Scenario: Primer encargo
- **GIVEN** que no hay encargos
- **WHEN** se crea un encargo en 2026
- **THEN** su número es 20260025

#### Scenario: Siguiente encargo
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador crea otro encargo en 2026
- **THEN** le corresponde el 20260032

#### Scenario: Cambio de año
- **GIVEN** que existen los encargos 20260031 y 20260032
- **WHEN** el diseñador crea un encargo en 2027
- **THEN** le corresponde el 20270033

#### Scenario: El año es el de España
- **GIVEN** que existe el encargo 20260032
- **WHEN** el diseñador crea un encargo el 01/01/2027 a las 00:30, hora de España (31/12/2026 a las 23:30 UTC)
- **THEN** le corresponde el 20270033

### Requirement: Fecha con la hora de España
La fecha del contrato SHALL ser el día de la generación según la hora de
`Europe/Madrid`, sea cual sea la zona horaria en la que se expresa el instante (RF-29,
ADR-0015).

#### Scenario: Madrugada en España
- **GIVEN** el instante 08/12/2026 23:30 UTC, que en Madrid es el 09/12/2026 a las 00:30
- **WHEN** se calcula la fecha del contrato
- **THEN** la fecha es el 09/12/2026

#### Scenario: Horario de verano
- **GIVEN** el instante 30/06/2026 22:30 UTC, que en Madrid es el 01/07/2026 a las 00:30
- **WHEN** se calcula la fecha del contrato
- **THEN** la fecha es el 01/07/2026

### Requirement: Importe total del encargo
El importe total de un encargo SHALL calcularlo el dominio cada vez que se pide, con el
redondeo en el mismo sitio que los demás cálculos, y MUST NOT guardarse ya calculado
(ADR-0014). Es su subtotal más su IVA, al céntimo, sin volver a redondear la suma.
Mientras un encargo no tenga entregables, o sus entregables no tengan horas, su importe
total MUST ser 0,00 € (RF-17, RNF-3).

#### Scenario: Encargo sin entregables
- **GIVEN** que existe el encargo 20260031, sin entregables
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Entregables sin órdenes de trabajo
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior», sin órdenes de trabajo
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Importe total del contrato 20240024
- **GIVEN** que el encargo 20260031 tiene tres entregables que importan 159,40 €, 117,60 € y 93,40 €
- **WHEN** se calcula su importe total
- **THEN** el resultado es 448,18 €: 370,40 € de subtotal más 77,78 € de IVA

#### Scenario: Importe total con el IVA redondeado hacia arriba
- **GIVEN** un encargo cuyo único entregable tiene 4,5 horas en la 140-100 y 0,5 en la 140-110, que importan 102,50 €
- **WHEN** se calcula su importe total
- **THEN** el resultado es 124,03 €: 102,50 € de subtotal más 21,53 € de IVA

### Requirement: Importes con formato español
Un importe MUST escribirse para el diseñador con el punto de los miles, la coma decimal,
dos decimales y el símbolo del euro detrás, separado por un espacio (RNF-10). El cero
negativo MUST escribirse como el cero, y un importe que no es un número finito al céntimo
MUST rechazarse con un error de valor.

#### Scenario: Importe cero
- **WHEN** se escribe el importe 0
- **THEN** el resultado es «0,00 €»

#### Scenario: Importe con miles
- **WHEN** se escribe el importe 1234,56
- **THEN** el resultado es «1.234,56 €»

#### Scenario: Importe con millones
- **WHEN** se escribe el importe 1234567,8
- **THEN** el resultado es «1.234.567,80 €»

#### Scenario: Cero negativo
- **WHEN** se escribe el importe -0,00
- **THEN** el resultado es «0,00 €»

#### Scenario: Importe que no es un número
- **WHEN** se escribe un importe infinito o que no es un número
- **THEN** se rechaza con un error de valor, el mismo que con un importe que no está redondeado al céntimo

### Requirement: Importe de un entregable
El importe de un entregable SHALL ser la suma de los importes de sus órdenes, cada uno ya
redondeado al céntimo; la suma MUST NOT volver a redondearse. Un entregable sin órdenes, o
con órdenes sin horas, MUST importar 0,00 €. Un importe, de una orden o de un entregable,
que no se puede calcular exactamente al céntimo MUST rechazarse con un error de cantidad, y
nunca redondearse en silencio (RF-15, RF-17, RF-41, RNF-3).

#### Scenario: Se suman los importes ya redondeados
- **GIVEN** un entregable con 0,33 h en dos órdenes a 22,50 €/h
- **WHEN** se calcula su importe
- **THEN** cada orden importa 7,43 € (7,425 redondeado hacia arriba) y el entregable, 14,86 €, y no 14,85 €

#### Scenario: Entregable con las horas de la «Perspectiva baño 4K»
- **GIVEN** un entregable con 0,5 h en la 140-100, 0,3 en la 140-102, 0,2 en la 140-103, 0,5 en la 140-104, 0,4 en la 140-105, 0,2 en la 140-108, 0,2 en la 140-109 y 0,5 en la 140-111, todas a 22 €/h, y 8 h en la 140-110 a 7 €/h
- **WHEN** se calcula su importe
- **THEN** el resultado es 117,60 €

#### Scenario: Entregable sin horas
- **GIVEN** un entregable con sus órdenes habituales, sin horas
- **WHEN** se calcula su importe
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Entregable sin órdenes
- **GIVEN** un entregable sin órdenes de trabajo
- **WHEN** se calcula su importe
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Importe de una orden que no se puede calcular
- **GIVEN** una orden a 22,00 €/h con un 1 seguido de 25 ceros de horas
- **WHEN** se calcula su importe
- **THEN** se rechaza con un error de cantidad, el mismo que con unas horas demasiado grandes, y no con un error de la aritmética

#### Scenario: Importe de un entregable que no se puede calcular
- **GIVEN** un entregable con dos órdenes a 7,00 €/h, cada una con un 1 seguido de 25 ceros de horas, de modo que cada orden importa 70.000.000.000.000.000.000.000.000,00 € y las dos juntas no caben
- **WHEN** se calcula su importe
- **THEN** se rechaza con un error de cantidad

#### Scenario: Importe de una orden con un producto que se redondearía en silencio
- **GIVEN** una orden a 22,05 €/h con 1000000000000000000000000,05 horas, cuyo producto exacto tiene más cifras de las que caben
- **WHEN** se calcula su importe
- **THEN** se rechaza con un error de cantidad, y no devuelve un importe calculado con un producto redondeado

### Requirement: Subtotal del encargo
El subtotal de un encargo SHALL ser la suma de los importes de sus entregables, cada uno
ya calculado al céntimo; la suma MUST NOT volver a redondearse. Un encargo sin
entregables, o con entregables sin horas, MUST tener un subtotal de 0,00 € (RF-17,
RNF-3).

#### Scenario: Subtotal del contrato 20240024
- **GIVEN** un encargo con tres entregables que importan 159,40 €, 117,60 € y 93,40 €
- **WHEN** se calcula su subtotal
- **THEN** el resultado es 370,40 €

#### Scenario: Subtotal de un encargo sin horas
- **GIVEN** un encargo con una «Perspectiva peatonal interior» con sus órdenes habituales, sin horas
- **WHEN** se calcula su subtotal
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

### Requirement: IVA del encargo
El IVA de un encargo SHALL ser el 21 % de su subtotal, redondeado al céntimo con el medio
céntimo hacia arriba (RF-17, RNF-3).

#### Scenario: IVA del contrato 20240024
- **GIVEN** un encargo con un subtotal de 370,40 €
- **WHEN** se calcula su IVA
- **THEN** el resultado es 77,78 € (77,784 redondeado)

#### Scenario: IVA con el medio céntimo
- **GIVEN** un encargo con un subtotal de 102,50 €
- **WHEN** se calcula su IVA
- **THEN** el resultado es 21,53 € (21,525 redondeado hacia arriba; con redondeo al par saldría 21,52)

#### Scenario: IVA del contrato 20230023
- **GIVEN** un encargo con un subtotal de 455,70 €
- **WHEN** se calcula su IVA
- **THEN** el resultado es 95,70 € (95,697 redondeado)

### Requirement: Anticipo y último pago del encargo
El anticipo de un encargo SHALL ser el 50 % de su importe total, redondeado al céntimo
con el medio céntimo hacia arriba, y el último pago SHALL ser el importe total menos el
anticipo, sin redondear. El anticipo y el último pago MUST sumar siempre el importe total
exacto (RF-17, RNF-3).

#### Scenario: Pagos del contrato 20240024
- **GIVEN** un encargo con un importe total de 448,18 €
- **WHEN** se calculan sus pagos
- **THEN** el anticipo es 224,09 € y el último pago, 224,09 €

#### Scenario: Un total con céntimo impar
- **GIVEN** un encargo con un importe total de 124,03 €
- **WHEN** se calculan sus pagos
- **THEN** el anticipo es 62,02 € (62,015 redondeado hacia arriba) y el último pago, 62,01 €, que suman 124,03 €

#### Scenario: Pagos de un encargo sin horas
- **GIVEN** un encargo con un importe total de 0,00 €
- **WHEN** se calculan sus pagos
- **THEN** el anticipo y el último pago son 0,00 €, como cantidades exactas y no de coma flotante
