# Spec Delta

## ADDED Requirements

### Requirement: Elegir la documentación requerida
La página del encargo SHALL mostrar los tipos de documentación del catálogo, cada uno con
una casilla, marcada si el encargo pide ese documento. Marcarla SHALL añadirlo y
desmarcarla SHALL quitarlo, y cada cambio se guarda sin más acciones. Un encargo MUST NOT
pedir dos veces la misma descripción. Si no pide ninguna, MUST decirlo (RF-12, RNF-7).

#### Scenario: Un tipo de documentación se añade desde el catálogo
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador marca «Plano arquitectónico ortogonal de planta…»
- **THEN** el encargo pide ese documento, también al volver a abrirlo

#### Scenario: Un tipo ya añadido no se puede añadir otra vez
- **GIVEN** que el encargo 20260031 ya pide «Plano arquitectónico ortogonal de planta…»
- **WHEN** el diseñador abre su página
- **THEN** ese tipo aparece una sola vez, con la casilla marcada, y no hay otra forma de añadirlo

#### Scenario: Un tipo quitado deja de aparecer en el encargo
- **GIVEN** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…» y «Plano arquitectónico ortogonal de alzado…»
- **WHEN** el diseñador desmarca el de planta
- **THEN** el encargo solo pide «Plano arquitectónico ortogonal de alzado…», también al volver a abrirlo

#### Scenario: Un tipo quitado se puede volver a añadir
- **GIVEN** que el diseñador ha quitado «Plano arquitectónico ortogonal de planta…» del encargo 20260031
- **WHEN** lo vuelve a marcar
- **THEN** el encargo lo pide de nuevo, una sola vez

#### Scenario: Un encargo sin documentación lo dice
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador lo abre
- **THEN** ve «Este encargo aún no pide documentación. Marca la que debe aportar el cliente.» y ninguna casilla marcada

### Requirement: Orden de la documentación requerida
La documentación de un encargo SHALL aparecer en el orden que cada tipo tenía en el
catálogo al añadirse, sea cual sea el orden en que se añadió. Reordenar después el catálogo
MUST NOT cambiar el orden de lo ya añadido. Si dos documentos tenían la misma posición, va
antes el que se añadió antes (RF-12, RF-39).

#### Scenario: La documentación aparece en el orden del catálogo
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador añade, por este orden, «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas», «Plano arquitectónico ortogonal de alzado…» y «Plano arquitectónico ortogonal de planta…»
- **THEN** el encargo los pide en el orden del catálogo: el plano de planta, el plano de alzado y los esquemas de puertas y ventanas

#### Scenario: Reordenar el catálogo no cambia un encargo
- **GIVEN** que el encargo 20260031 pide el plano de planta y el plano de alzado, añadidos cuando eran el primero y el segundo del catálogo
- **WHEN** el catálogo se cambia para que el alzado vaya antes que la planta y la herramienta se reinicia
- **THEN** el encargo los sigue pidiendo en el orden planta y alzado

#### Scenario: Dos documentos que tenían la misma posición
- **GIVEN** que el encargo 20260031 pide el plano de planta, añadido cuando era el primero del catálogo, y que ahora el primero es el plano de alzado
- **WHEN** el diseñador añade el plano de alzado
- **THEN** el encargo los pide en el orden planta y alzado

### Requirement: Descripción entera de la documentación
Cada tipo de documentación SHALL verse en la página del encargo con su descripción
completa, la que irá al contrato, sin recortar, esté o no marcado. La herramienta SHALL
ofrecer los 6 tipos de la plantilla desde el primer arranque (RF-12, RF-32, RNF-2).

#### Scenario: El catálogo tiene los 6 tipos de documentación desde el primer arranque
- **GIVEN** que la herramienta se arranca por primera vez, sin configurar nada
- **WHEN** el diseñador abre el encargo 20260031
- **THEN** puede elegir entre los 6 tipos de la plantilla, en su mismo orden y cada uno con su descripción completa

#### Scenario: Las descripciones se ven enteras
- **GIVEN** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…», cuya descripción tiene 248 caracteres
- **WHEN** el diseñador abre su página
- **THEN** la descripción se ve entera, en varias líneas si hace falta, sin recortar

### Requirement: Documentación que ya no está en el catálogo
Un documento del encargo cuya descripción ya no está en el catálogo SHALL seguir
apareciendo en su página, marcado y con la descripción que tenía al añadirse. Un texto
corregido en el catálogo cuenta como otro tipo. Al quitar ese documento, MUST desaparecer
de la página, porque solo se puede añadir lo que tiene el catálogo (RF-12, RF-39).

#### Scenario: Una descripción corregida en el catálogo no cambia el encargo
- **GIVEN** que el encargo 20260031 pide el plano de planta y que después se ha corregido su descripción en el catálogo
- **WHEN** el diseñador abre el encargo
- **THEN** ve marcado el documento con la descripción anterior y, sin marcar, el tipo con la descripción corregida

#### Scenario: Quitar un documento que ya no está en el catálogo
- **GIVEN** que el encargo 20260031 pide un documento que se ha borrado del catálogo
- **WHEN** el diseñador lo desmarca
- **THEN** el encargo deja de pedirlo y desaparece de la página

## MODIFIED Requirements

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
también al añadir, anotar o quitar un entregable y al marcar o desmarcar un documento, y
MUST seguir a la vista al desplazarse por ella. Lo cambiado MUST seguir en pantalla. Cualquier guardado posterior que vaya bien
SHALL incluir lo pendiente y quitar el aviso, venga de los datos, de los entregables o
de la documentación (RNF-7, RNF-10).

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
