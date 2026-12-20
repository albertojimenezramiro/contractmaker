# Spec Delta

## ADDED Requirements

### Requirement: Añadir entregables desde el catálogo
La página del encargo SHALL mostrar sus entregables en el orden en que se añadieron, o
decir que no tiene ninguno, y permitir añadir uno eligiendo su tipo entre los del
catálogo. El mismo tipo se puede añadir varias veces, y cada vez MUST crear un entregable
distinto, sin nota. Añadir uno SHALL guardarlo, sin más acciones (RF-9, RNF-7).

#### Scenario: Un entregable se añade eligiendo un tipo del catálogo
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador elige el tipo «Perspectiva peatonal interior» y pulsa «Añadir entregable»
- **THEN** el encargo muestra un entregable «Perspectiva peatonal interior», sin nota

#### Scenario: El mismo tipo se puede añadir varias veces
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior»
- **WHEN** el diseñador añade otro entregable del mismo tipo
- **THEN** el encargo muestra dos entregables «Perspectiva peatonal interior» distintos

#### Scenario: Los entregables aparecen en el orden en que se añaden
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador añade, por este orden, «Perspectiva peatonal exterior», «Perspectiva de planta con corte superior» y «Perspectiva peatonal interior»
- **THEN** el encargo los muestra en ese mismo orden, también al volver a abrirlo

#### Scenario: Un encargo sin entregables lo dice
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador lo abre
- **THEN** ve «Este encargo aún no tiene entregables. Añade el primero desde el catálogo.»

### Requirement: Elegir el tipo de entregable viendo su descripción
Al elegir un tipo de entregable, el diseñador SHALL ver su descripción completa, la que
irá al contrato, antes de añadirlo. Sin un tipo elegido MUST NOT poder añadirse nada.
Cambiar de tipo sin pulsar el botón MUST NOT cambiar el encargo (RF-9, RF-32, RNF-2).

#### Scenario: Se puede elegir entre los 8 tipos, cada uno con su descripción
- **GIVEN** que la herramienta se arranca por primera vez, sin configurar nada
- **WHEN** el diseñador elige, uno tras otro, cada tipo de entregable en el encargo 20260031
- **THEN** puede elegir los 8 tipos del catálogo y, con cada uno, ve su descripción completa

#### Scenario: Sin tipo elegido no se puede añadir
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún tipo elegido y el botón «Añadir entregable» está deshabilitado

#### Scenario: Elegir un tipo no añade nada
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador elige un tipo, sin pulsar «Añadir entregable»
- **THEN** el encargo sigue sin entregables

### Requirement: Nota de un entregable
Cada entregable SHALL tener una nota opcional, que se escribe en la página del encargo y
se guarda al salir de su campo, solo si ha cambiado. Los espacios de los extremos MUST
quitarse: una nota de solo espacios queda vacía. La nota MUST NOT pasar de 140 caracteres
(RF-10, RNF-7).

#### Scenario: Cada entregable conserva su propia nota
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior»
- **WHEN** el diseñador escribe la nota «Vista de zona de baño» en el primero y «Vista de zona privada» en el segundo
- **THEN** al volver a abrir el encargo, cada entregable muestra su nota

#### Scenario: Una nota vacía o de solo espacios cuenta como ninguna
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior»
- **WHEN** el diseñador no escribe nota en el primero y escribe solo espacios en el segundo
- **THEN** al volver a abrir el encargo, los dos entregables aparecen sin nota

#### Scenario: La nota admite 140 caracteres, y ni uno más
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior»
- **WHEN** el diseñador escribe una nota de 140 caracteres e intenta escribir uno más
- **THEN** la nota se queda con los 140 caracteres, enteros, y el carácter 141 no se escribe

#### Scenario: Salir de una nota sin cambiarla no guarda nada
- **GIVEN** que el encargo 20260031 tiene un entregable con la nota «Vista de zona de baño»
- **WHEN** el diseñador entra en el campo de la nota y sale sin cambiarla
- **THEN** el encargo no se guarda

### Requirement: Quitar un entregable
La página del encargo SHALL permitir quitar cada entregable con una sola acción, que se
guarda sin más. Los demás entregables MUST conservar su orden y su nota, incluida la que
se acaba de escribir (RF-11, RNF-7).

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

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
también al añadir, anotar o quitar un entregable, y MUST seguir a la vista al desplazarse
por ella. Lo cambiado MUST seguir en pantalla. Cualquier guardado posterior que vaya bien
SHALL incluir lo pendiente y quitar el aviso, venga de los datos o de los entregables
(RNF-7, RNF-10).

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
