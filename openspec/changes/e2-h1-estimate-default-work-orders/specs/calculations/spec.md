# Spec Delta

## ADDED Requirements

### Requirement: Importe de un entregable
El importe de un entregable SHALL ser la suma de los importes de sus órdenes, cada uno ya
redondeado al céntimo; la suma MUST NOT volver a redondearse. Un entregable sin órdenes, o
con órdenes sin horas, MUST importar 0,00 € (RF-15, RF-17, RF-41).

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

## MODIFIED Requirements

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
