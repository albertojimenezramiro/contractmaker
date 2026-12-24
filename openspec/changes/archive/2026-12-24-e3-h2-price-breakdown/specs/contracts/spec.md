# Spec Delta

## ADDED Requirements

### Requirement: Presupuesto con una línea por entregable
El presupuesto del contrato SHALL tener, bajo las cabeceras «Concepto» e «Importe», una línea por
entregable del encargo, en el orden en que se añadieron y ninguna más. Cada línea MUST mostrar el
nombre corto del tipo, seguido de un punto y la nota si la tiene, y el importe sin IVA del
entregable, también si es de 0,00 € (RF-28).

#### Scenario: El presupuesto tiene una línea por entregable
- **GIVEN** el encargo de referencia, con tres entregables «Perspectiva peatonal interior con iluminación diurna y artificial»: el primero sin nota, el segundo con «Vista de zona de baño» y el tercero con «Vista de zona privada»
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto tiene, bajo las cabeceras «Concepto» e «Importe», exactamente estas líneas y en este orden

| Concepto | Importe |
|---|---|
| Perspectiva peatonal interior con iluminación diurna y artificial | 159,40 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona de baño | 117,60 € |
| Perspectiva peatonal interior con iluminación diurna y artificial. Vista de zona privada | 93,40 € |

#### Scenario: Un entregable de 0 € también tiene su línea
- **GIVEN** un encargo completo con dos entregables con horas, y que las del segundo son solo de la orden 140-107, a 0 €/h
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto tiene dos líneas, y la segunda muestra 0,00 €

### Requirement: El nombre corto del presupuesto es el que tenía al añadir el entregable
Cada línea del presupuesto SHALL mostrar el nombre corto que tenía el tipo en el catálogo cuando se
añadió ese entregable. Un cambio posterior en el fichero del catálogo MUST afectar solo a los
entregables que se añadan después (RF-33, RF-39).

#### Scenario: Un nombre corto cambiado en el catálogo solo afecta a los entregables nuevos
- **GIVEN** un encargo con un entregable «Perspectiva peatonal interior», y que después el diseñador ha cambiado ese nombre corto a «Vista interior» en el fichero del catálogo y ha reiniciado la herramienta
- **WHEN** añade otro entregable de ese tipo, le pone horas y genera el contrato
- **THEN** el presupuesto muestra la primera línea como «Perspectiva peatonal interior» y la segunda como «Vista interior»

### Requirement: Del importe de las líneas se llega al total
Debajo de las líneas, el presupuesto SHALL mostrar «Subtotal», que es la suma de sus importes, «IVA
(21 %)» y «Total», en ese orden. Un encargo que no es urgente MUST NOT llevar ninguna línea de
recargo por urgencia (RF-28, RF-17).

#### Scenario: De las líneas se llega al total
- **GIVEN** el encargo de referencia, que no es urgente
- **WHEN** el diseñador genera el contrato
- **THEN** debajo de las líneas aparecen «Subtotal» con 370,40 €, que es su suma, «IVA (21 %)» con 77,78 € y «Total» con 448,18 €
- **AND** no aparece ninguna línea de recargo por urgencia

### Requirement: Pagos y plazos en el presupuesto
Debajo del total, el presupuesto SHALL mostrar «Anticipo», «Último pago», «Plazo de realización» y
«Plazo de cambios», en ese orden. Sus valores MUST ser los mismos que en las condiciones
particulares (RF-28).

#### Scenario: El presupuesto muestra los pagos y los plazos
- **GIVEN** el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto muestra «Anticipo» con 224,09 €, «Último pago» con 224,09 €, «Plazo de realización» con 5 días laborables y «Plazo de cambios» con 10 días laborables
- **AND** son los mismos valores que en las condiciones particulares

#### Scenario: El anticipo y el último pago no se intercambian
- **GIVEN** un encargo completo con un total de 448,45 €
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto y las condiciones particulares muestran un anticipo de 224,23 € y un último pago de 224,22 €

### Requirement: El contrato no revela la estimación
El contrato MUST NOT contener ningún código ni descripción de las órdenes de trabajo del encargo, ni
sus horas, ni sus tarifas (RF-28).

#### Scenario: El cliente no ve cómo se ha estimado el precio
- **GIVEN** un encargo completo, con unas horas y unas tarifas que no coinciden con ningún otro dato de su contrato
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF no contiene ningún código ni descripción de las órdenes de trabajo del encargo, ni sus horas, ni sus tarifas por hora

### Requirement: El presupuesto está en una sola página
El título «Presupuesto», la frase de su validez y la tabla entera, hasta los plazos, MUST estar en la
misma página y dentro de los márgenes, con 1 a 10 entregables de nombres cortos del catálogo de
ejemplo, plazos de hasta dos cifras y notas de hasta 140 caracteres de texto corriente, en minúsculas
o mayúsculas, o de una sola palabra de «W». Con otras notas, la tabla MAY pasar entera a la página
siguiente. Un importe MUST NOT partirse en dos líneas (RNF-4).

#### Scenario: El presupuesto nunca se parte entre dos páginas
- **GIVEN** diez encargos completos, de 1 a 10 entregables, todos con notas de 140 caracteres de texto corriente, en minúsculas o en mayúsculas
- **WHEN** el diseñador genera sus contratos
- **THEN** en cada uno, el título «Presupuesto», la frase de su validez y la tabla entera, hasta los plazos, están en la misma página y dentro de los márgenes

#### Scenario: Las notas más anchas tampoco parten el presupuesto
- **GIVEN** un encargo completo con 10 entregables del tipo con el nombre corto más largo del catálogo de ejemplo, y en cada uno una nota que es una sola palabra de 140 letras «W»
- **WHEN** el diseñador genera el contrato
- **THEN** el presupuesto entero está en una sola página y dentro de los márgenes, y cada importe, en una sola línea
