# Spec Delta

## ADDED Requirements

### Requirement: Recargo por urgencia del encargo
El recargo por urgencia de un encargo urgente SHALL ser el 50 % de su subtotal, redondeado al
céntimo con el medio céntimo hacia arriba y calculado cada vez que se pide, sin guardarse. Un
encargo urgente sin horas MUST tener un recargo de 0,00 €, y uno que no es urgente MUST NOT
tener recargo, que no es lo mismo que tenerlo de 0,00 € (RF-37, RF-17, RNF-3, ADR-0014).

#### Scenario: Recargo del contrato 20240024
- **GIVEN** un encargo urgente con un subtotal de 370,40 €
- **WHEN** se calculan sus importes
- **THEN** el recargo es 185,20 €, el IVA 116,68 €, el importe total 672,28 €, el anticipo 336,14 € y el último pago 336,14 €

#### Scenario: Recargo con el medio céntimo
- **GIVEN** un encargo urgente cuyo único entregable tiene 4,5 horas en la 140-100 y 0,11 en la 140-110 (subtotal 99,77 €)
- **WHEN** se calculan sus importes
- **THEN** el recargo es 49,89 € (49,885 redondeado hacia arriba; con redondeo al par saldría 49,88), el IVA 31,43 €, el importe total 181,09 €, el anticipo 90,55 € y el último pago 90,54 €, que suman 181,09 €

#### Scenario: Recargo de un encargo urgente sin horas
- **GIVEN** un encargo urgente con una «Perspectiva peatonal interior» sin horas
- **WHEN** se calcula su recargo
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Un encargo que no es urgente no tiene recargo
- **GIVEN** un encargo con un subtotal de 370,40 € que se marcó como urgente y se ha desmarcado
- **WHEN** se calculan sus importes
- **THEN** no tiene recargo, y el IVA es 77,78 €, el importe total 448,18 €, el anticipo 224,09 € y el último pago 224,09 €

## MODIFIED Requirements

### Requirement: IVA del encargo
El IVA de un encargo SHALL ser el 21 % de su subtotal o, si es urgente, de su subtotal más el
recargo por urgencia, redondeado al céntimo con el medio céntimo hacia arriba (RF-17, RF-37,
RNF-3).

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

#### Scenario: IVA de un encargo urgente
- **GIVEN** un encargo urgente con un subtotal de 370,40 € y un recargo de 185,20 €
- **WHEN** se calcula su IVA
- **THEN** el resultado es 116,68 € (el 21 % de 555,60 €, 116,676 redondeado; sin contar el recargo saldrían 77,78 €)

### Requirement: Importe total del encargo
El importe total de un encargo SHALL calcularlo el dominio cada vez que se pide, con el
redondeo en el mismo sitio que los demás cálculos, y MUST NOT guardarse ya calculado
(ADR-0014). Es su subtotal, más el recargo por urgencia si es urgente, más su IVA, al
céntimo, sin volver a redondear la suma. Mientras un encargo no tenga entregables, o sus
entregables no tengan horas, su importe total MUST ser 0,00 € (RF-17, RF-37, RNF-3).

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

#### Scenario: Importe total de un encargo urgente
- **GIVEN** un encargo urgente con un subtotal de 370,40 €
- **WHEN** se calcula su importe total
- **THEN** el resultado es 672,28 €: 370,40 € de subtotal, más 185,20 € de recargo, más 116,68 € de IVA

### Requirement: Plazo de cambios del encargo
El plazo de cambios de un encargo SHALL ser el doble de su plazo de realización o, si es
urgente, 0, en días laborables, calculado cada vez que se pide y sin guardarse (RF-19,
ADR-0014).

#### Scenario: Plazo de cambios del contrato 20240024
- **GIVEN** un encargo con un plazo de realización de 5 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 10 días laborables

#### Scenario: Plazo de cambios de un encargo sin horas
- **GIVEN** un encargo con un plazo de realización de 0 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 0 días laborables

#### Scenario: Plazo de cambios de un encargo urgente
- **GIVEN** un encargo urgente con un plazo de realización de 5 días laborables
- **WHEN** se calculan sus plazos
- **THEN** el plazo de cambios es de 0 días laborables, y el de realización sigue siendo de 5
