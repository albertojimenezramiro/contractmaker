# Spec Delta

## MODIFIED Requirements

### Requirement: Quitar un entregable
La página del encargo SHALL permitir quitar cada entregable con una sola acción, que se
guarda sin más. Los demás entregables MUST conservar su orden y su nota, incluida la que
se acaba de escribir. Si el entregable tiene horas, quitarlo MUST pedir confirmación antes,
y si se cancela, el entregable sigue con sus horas; uno sin horas se quita sin preguntar
(RF-11, RNF-7).

#### Scenario: Al quitar un entregable, solo se va ese
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior», uno con la nota «Vista de zona de baño» y otro con «Vista de zona privada»
- **WHEN** el diseñador quita el de «Vista de zona de baño»
- **THEN** el encargo muestra solo el entregable «Perspectiva peatonal interior» con la nota «Vista de zona privada», también al volver a abrirlo

#### Scenario: Al quitar el último, el encargo dice que no tiene entregables
- **GIVEN** que el encargo 20260031 tiene un solo entregable
- **WHEN** el diseñador lo quita
- **THEN** ve «Este encargo aún no tiene entregables. Añade el primero desde el catálogo.»

#### Scenario: Quitar uno nada más escribir la nota de otro
- **GIVEN** que el encargo 20260031 tiene dos entregables y el diseñador acaba de escribir «Vista de zona privada» en la nota del segundo, sin salir del campo
- **WHEN** pulsa «Quitar» en el primero
- **THEN** al volver a abrir el encargo, solo está el segundo, con la nota «Vista de zona privada»

#### Scenario: Quitar un entregable con horas pide confirmación, que se puede cancelar
- **GIVEN** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110
- **WHEN** el diseñador lo quita y cancela la confirmación
- **THEN** el entregable sigue en el encargo con sus 8 horas, también al volver a abrirlo

#### Scenario: Al confirmar, el entregable con horas se quita
- **GIVEN** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110
- **WHEN** el diseñador lo quita y confirma
- **THEN** el entregable desaparece del encargo, también al volver a abrirlo

#### Scenario: Un entregable sin horas se quita sin preguntar
- **GIVEN** que el encargo 20260031 tiene un entregable con sus órdenes habituales, sin horas
- **WHEN** el diseñador lo quita
- **THEN** el entregable desaparece sin que se pida confirmación

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
también al añadir, anotar o quitar un entregable, al escribir las horas de una orden y al
marcar o desmarcar un documento, y MUST seguir a la vista al desplazarse por ella. Lo
cambiado MUST seguir en pantalla. Cualquier guardado posterior que vaya bien
SHALL incluir lo pendiente y quitar el aviso, venga de los datos, de los entregables, de
las horas o de la documentación (RNF-7, RNF-10).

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
