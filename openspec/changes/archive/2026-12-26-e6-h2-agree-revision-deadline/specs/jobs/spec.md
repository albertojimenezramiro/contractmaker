## ADDED Requirements

### Requirement: El plazo de cambios acordado se conserva con el encargo
El plazo de cambios acordado SHALL guardarse al salir de su campo, sin más acciones (RF-20, RNF-7).

#### Scenario: El plazo de cambios acordado se conserva aunque la herramienta se cierre de golpe
- **GIVEN** que el diseñador ha puesto un plazo de cambios de 7 días en el encargo 20260031, no urgente, y ha pasado a otro dato
- **WHEN** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir
- **THEN** el encargo tiene un plazo de cambios de 7 días laborables

### Requirement: Una ventana atrasada no deshace el plazo de cambios acordado
Un cambio hecho en una ventana que aún no muestra el plazo de cambios acordado en otra MUST NOT deshacerlo (RF-20, RNF-7).

#### Scenario: Un cambio de proyecto en una ventana atrasada conserva el plazo de cambios
- **GIVEN** que el encargo 20260031, no urgente, está abierto en dos ventanas y en la primera el diseñador ha puesto un plazo de cambios de 7 días
- **WHEN** en la segunda cambia el proyecto a «Reforma de baño y aseo»
- **THEN** al volver a abrir el encargo se ven los dos cambios

### Requirement: El plazo de cambios acordado de un encargo con «PDF generado»
Con «PDF generado», el campo del plazo de cambios acordado SHALL verse en solo lectura, y ninguna ventana MUST poder cambiarlo (RF-20, RF-40).

#### Scenario: Con «PDF generado», el plazo de cambios se ve, pero no se cambia
- **GIVEN** que el encargo 20260031, no urgente, tiene un plazo de cambios acordado de 7 días y «PDF generado»
- **WHEN** el diseñador lo abre
- **THEN** ve 7 días laborables de cambios y no puede cambiarlos
- **AND** si lo pone en preparación, siguen siendo 7 y ya puede cambiarlos

#### Scenario: Otra ventana abierta tampoco puede cambiar el plazo de cambios
- **GIVEN** que el encargo 20260031, no urgente, está abierto en dos ventanas y en la primera se ha generado el contrato con 10 días laborables de cambios
- **WHEN** en la segunda el diseñador pone un plazo de cambios de 7 días
- **THEN** el encargo sigue con 10 días laborables de cambios
- **AND** la segunda ventana avisa de que tiene el PDF generado

## MODIFIED Requirements

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
sea de sus datos, sus entregables, sus notas, sus horas, su documentación, su urgencia o sus plazos acordados, y
MUST seguir a la vista al desplazarse por ella. Lo cambiado MUST seguir en pantalla. Cualquier
guardado posterior que vaya bien SHALL incluir lo pendiente y quitar el aviso, venga del dato
que venga (RNF-7, RNF-10).

#### Scenario: Si no se puede guardar un entregable, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador añade un entregable al encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el entregable añadido se sigue viendo

#### Scenario: Un cambio en los datos guarda el entregable pendiente
- **GIVEN** que un entregable añadido no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador sale del campo del cliente, aunque no lo cambie
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, el entregable está

#### Scenario: Si no se puede guardar un documento, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador marca un tipo de documentación en el encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la casilla sigue marcada

#### Scenario: Un documento guarda lo pendiente
- **GIVEN** que un cambio del cliente no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador marca un tipo de documentación
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, tiene el cliente cambiado y pide ese documento

#### Scenario: Si no se pueden guardar las horas, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador escribe horas en una orden del encargo 20260031 y sale del campo
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la orden sigue mostrando esas horas y su importe

#### Scenario: Unas horas guardan lo pendiente
- **GIVEN** que unas horas no se han podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador sale del campo de las horas de cualquier orden, aunque no lo cambie
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, la orden tiene esas horas

#### Scenario: Si no se puede guardar la urgencia, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador marca como urgente el encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la casilla sigue marcada y los importes llevan el recargo

#### Scenario: La urgencia guarda lo pendiente
- **GIVEN** que un cambio del cliente no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador marca el encargo como urgente
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, tiene el cliente cambiado y es urgente

#### Scenario: Si no se puede guardar el plazo acordado, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador pone un plazo acordado de 3 días en el encargo 20260031, urgente
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo sigue mostrando el 3

#### Scenario: Si no se puede guardar el plazo de cambios acordado, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador pone un plazo de cambios de 7 días en el encargo 20260031, no urgente
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo sigue mostrando el 7
