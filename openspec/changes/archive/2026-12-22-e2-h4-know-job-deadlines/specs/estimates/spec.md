## ADDED Requirements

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
Cada cambio confirmado en la página del encargo que mueve unas horas (cambiarlas, quitar
un entregable o quitar una orden) SHALL poner al día el total de horas, el plazo de
realización y el plazo de cambios, sin ningún paso más del diseñador, sin volver a cargar
la página y en 1 segundo o menos con 10 entregables de 12 órdenes (RF-18, RF-19, RNF-5,
RNF-7).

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

### Requirement: El total de horas y los plazos no se escriben a mano
El total de horas, el plazo de realización y el plazo de cambios del encargo MUST NOT poder
escribirse ni cambiarse directamente en la página: solo cambian al cambiar las horas, las
órdenes o los entregables (RF-35). El plazo de cambios manual de RF-20 queda fuera de esta
regla y llega con E6.

#### Scenario: El total de horas y los plazos solo se leen
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables
- **WHEN** el diseñador intenta cambiar directamente el total de horas, el plazo de realización o el plazo de cambios
- **THEN** no puede: no hay ningún campo en el que escribirlos, y solo cambian a través de las horas, las órdenes y los entregables
