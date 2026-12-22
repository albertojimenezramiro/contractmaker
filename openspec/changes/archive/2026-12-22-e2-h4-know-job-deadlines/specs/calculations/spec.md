## ADDED Requirements

### Requirement: Total de horas del encargo
El total de horas de un encargo SHALL ser la suma de las horas de todas las órdenes de
todos sus entregables, también las de las órdenes a 0,00 €/h, sin redondear. Un encargo
sin entregables, o con entregables sin horas, MUST tener un total de 0 horas (RF-18,
RF-21, RNF-3).

#### Scenario: Total de horas del contrato 20240024
- **GIVEN** un encargo con las horas del contrato 20240024 en la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario, la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K»
- **WHEN** se calcula su total de horas
- **THEN** el resultado es 33,2 horas

#### Scenario: Total de horas del contrato 20230023
- **GIVEN** un encargo con las horas del contrato 20230023 en la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV, y en la «Perspectiva 1080 – detalle mueble de tv», con el aparador
- **WHEN** se calcula su total de horas
- **THEN** el resultado es 26,85 horas

#### Scenario: Las horas de una orden a 0 €/h cuentan
- **GIVEN** un encargo cuyo único entregable tiene 1 hora en la 140-107 «Render – Adquisición de mapas o texturas», a 0,00 €/h, y ninguna más
- **WHEN** se calculan su total de horas y su importe total
- **THEN** el total de horas es 1 y el importe total, 0,00 €

#### Scenario: Total de horas de un encargo sin horas
- **GIVEN** un encargo con una «Perspectiva peatonal interior» con sus órdenes habituales, sin horas
- **WHEN** se calcula su total de horas
- **THEN** el resultado es 0, como cantidad exacta y no de coma flotante

### Requirement: Plazo de realización del encargo
El plazo de realización de un encargo SHALL ser su total de horas dividido entre 8 y
redondeado hacia arriba al día entero, en días laborables, calculado cada vez que se pide
y sin guardarse (ADR-0012, ADR-0014). Un encargo sin horas MUST tener un plazo de
realización de 0 días laborables (RF-18, RNF-3).

#### Scenario: Plazo de realización del contrato 20240024
- **GIVEN** un encargo con un total de 33,2 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 5 días laborables (4,15 redondeado hacia arriba; redondeado al más cercano saldrían 4)

#### Scenario: Plazo de realización del contrato 20230023
- **GIVEN** un encargo con un total de 26,85 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 4 días laborables

#### Scenario: Unas horas justas dan días enteros, y una centésima más da otro día
- **GIVEN** un encargo cuyas únicas horas están en la 140-110
- **WHEN** se calcula su plazo de realización con 8, 8,01 y 32 horas
- **THEN** el resultado es 1, 2 y 4 días laborables, respectivamente

#### Scenario: Plazo de realización de un encargo sin horas
- **GIVEN** un encargo con un total de 0 horas
- **WHEN** se calcula su plazo de realización
- **THEN** el resultado es 0 días laborables

### Requirement: Plazo de cambios del encargo
El plazo de cambios de un encargo SHALL ser el doble de su plazo de realización, en días
laborables, calculado cada vez que se pide y sin guardarse (RF-19, ADR-0014).

#### Scenario: Plazo de cambios del contrato 20240024
- **GIVEN** un encargo con un plazo de realización de 5 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 10 días laborables

#### Scenario: Plazo de cambios de un encargo sin horas
- **GIVEN** un encargo con un plazo de realización de 0 días laborables
- **WHEN** se calcula su plazo de cambios
- **THEN** el resultado es 0 días laborables
