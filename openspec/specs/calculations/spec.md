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
El importe total de un encargo SHALL calcularlo el dominio, en el mismo sitio que los
demás cálculos, cada vez que se pide, y MUST NOT guardarse ya calculado (ADR-0014). Es
un importe con IVA, al céntimo. Mientras un encargo no tenga entregables, o sus
entregables no tengan órdenes de trabajo, su importe total MUST ser 0,00 €.

#### Scenario: Encargo sin entregables
- **GIVEN** que existe el encargo 20260031, sin entregables
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

#### Scenario: Entregables sin órdenes de trabajo
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior», sin órdenes de trabajo
- **WHEN** se calcula su importe total
- **THEN** el resultado es 0,00 €, como cantidad exacta y no de coma flotante

### Requirement: Importes con formato español
Un importe MUST escribirse para el diseñador con el punto de los miles, la coma decimal,
dos decimales y el símbolo del euro detrás, separado por un espacio (RNF-10).

#### Scenario: Importe cero
- **WHEN** se escribe el importe 0
- **THEN** el resultado es «0,00 €»

#### Scenario: Importe con miles
- **WHEN** se escribe el importe 1234,56
- **THEN** el resultado es «1.234,56 €»

#### Scenario: Importe con millones
- **WHEN** se escribe el importe 1234567,8
- **THEN** el resultado es «1.234.567,80 €»
