# Spec Delta

## ADDED Requirements

### Requirement: Una tarifa no válida en pantalla impide generar
Mientras en la página haya una tarifa no válida, también la escrita en un campo del que aún no se ha
salido, el contrato MUST NOT generarse, y el aviso SHALL decir qué tarifa hay que corregir y de qué
entregable es, junto a lo demás que falte (RF-16, RF-22).

#### Scenario: Con una tarifa no válida en pantalla no se genera
- **GIVEN** el encargo de referencia, con `-1` escrito en la tarifa de la 140-100 de un entregable
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no se genera, y el aviso dice que hay que corregir esa tarifa

#### Scenario: Generar sin salir antes del campo de la tarifa
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador escribe 30 en la tarifa de la 140-100 y, sin salir del campo, pulsa «Generar contrato»
- **THEN** el contrato sale con un total de 464,64 €, y el encargo guardado tiene la 140-100 a 30,00 €/h

#### Scenario: El aviso desaparece al corregir la tarifa
- **GIVEN** que el aviso dice que hay que corregir una tarifa
- **WHEN** el diseñador escribe una válida y sale del campo
- **THEN** el aviso desaparece, y el contrato se puede generar

### Requirement: El contrato sale con la tarifa pactada
El contrato de un encargo con tarifas pactadas SHALL llevar los importes que salen de ellas, y MUST NOT
mostrar ninguna tarifa por hora (RF-16, RF-28).

#### Scenario: El contrato lleva los importes nuevos y ninguna tarifa
- **GIVEN** el encargo de referencia, con la 140-100 cambiada a 30 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra 167,40 €, 121,60 € y 95,00 €, y un total de 464,64 €
- **AND** no muestra ninguna tarifa por hora
