# Spec Delta

## ADDED Requirements

### Requirement: Marcar un encargo como urgente
La página del encargo SHALL mostrar una casilla «Urgente», marcada si el encargo lo es.
Marcarla o desmarcarla SHALL cambiarlo, y el cambio se guarda sin más acciones. Un encargo
MUST NOT ser urgente hasta que el diseñador lo marca, tampoco los creados antes de que la
herramienta permitiera marcarlo (RF-13, RNF-7).

#### Scenario: Un encargo recién creado no es urgente
- **WHEN** el diseñador crea un encargo
- **THEN** su página muestra la casilla «Urgente» sin marcar y ningún recargo por urgencia

#### Scenario: Un encargo anterior a la urgencia no es urgente
- **GIVEN** un encargo con un total de 448,18 €, creado antes de que la herramienta permitiera marcar la urgencia
- **WHEN** el diseñador lo abre
- **THEN** la casilla «Urgente» está sin marcar, no aparece ningún recargo y el total sigue siendo 448,18 €

#### Scenario: La marca se conserva aunque la herramienta se cierre de golpe
- **GIVEN** que el diseñador acaba de marcar como urgente el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €)
- **WHEN** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir
- **THEN** el encargo sigue marcado como urgente, con un total de 672,28 €

#### Scenario: Desmarcar también se conserva
- **GIVEN** que el encargo 20260031 está guardado como urgente
- **WHEN** el diseñador lo desmarca y lo vuelve a abrir
- **THEN** la casilla «Urgente» está sin marcar

### Requirement: La lista muestra el total con el recargo
El importe total de un encargo urgente en la lista de encargos SHALL ser el mismo que en su
página, con el recargo por urgencia (RF-5, RF-37).

#### Scenario: La lista muestra el total de un encargo urgente
- **GIVEN** que el diseñador ha marcado como urgente el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €)
- **WHEN** vuelve a la lista de encargos
- **THEN** la fila del 20260031 muestra 672,28 €

### Requirement: Una ventana atrasada no quita la urgencia
Una ventana que se pintó antes de que otra cambiara la urgencia MUST NOT deshacer ese cambio
al guardar otro dato, y SHALL ponerse al día con él: la casilla, el recargo, los importes y
los plazos (RF-13, RNF-7, ADR-0016).

#### Scenario: Un cambio de horas en una ventana atrasada conserva la marca
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos ventanas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda cambia la 140-110 del segundo entregable de 8 a 7 horas
- **THEN** la segunda ventana muestra la casilla «Urgente» marcada y un total de 659,57 €
- **AND** al volver a abrir el encargo se ven los dos cambios

#### Scenario: Marcar lo que ya se marcó en otra ventana
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda, que todavía lo muestra sin marcar, lo marca
- **THEN** la casilla queda marcada, sin ningún error, y el encargo es urgente

### Requirement: La urgencia de un encargo con «PDF generado»
Con «PDF generado», la página SHALL mostrar si el encargo es urgente y su recargo, y MUST NOT
dejar cambiar la marca, tampoco desde una ventana que se abrió antes de generar. De vuelta en
preparación, el encargo MUST conservar la marca, y SHALL poder cambiarse (RF-13, RF-40).

#### Scenario: Con «PDF generado», la marca se ve, pero no se cambia
- **GIVEN** el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €), marcado como urgente y con «PDF generado»
- **WHEN** el diseñador lo abre
- **THEN** ve la casilla «Urgente» marcada y el recargo de 185,20 €
- **AND** no puede desmarcarla, ni con el ratón ni con el teclado

#### Scenario: Otra ventana abierta tampoco puede cambiar la marca
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €), que no es urgente, está abierto en dos ventanas, y que en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador lo marca como urgente
- **THEN** el encargo sigue sin ser urgente, con un total de 448,18 €
- **AND** la segunda ventana avisa de que tiene el PDF generado y muestra la casilla sin marcar

#### Scenario: De vuelta en preparación, la marca se conserva y se puede cambiar
- **GIVEN** que el encargo 20260031 está marcado como urgente y con «PDF generado»
- **WHEN** el diseñador lo pone en preparación
- **THEN** la casilla «Urgente» sigue marcada, y al desmarcarla el encargo deja de ser urgente

## MODIFIED Requirements

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
sea de sus datos, sus entregables, sus notas, sus horas, su documentación o su urgencia, y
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
