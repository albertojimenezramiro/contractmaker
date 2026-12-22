## ADDED Requirements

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

## MODIFIED Requirements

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
