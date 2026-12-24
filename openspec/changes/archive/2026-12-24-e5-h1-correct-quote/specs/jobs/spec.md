# Spec Delta

## ADDED Requirements

### Requirement: Volver a poner en preparación desde la página
El botón «Poner en preparación» SHALL devolver el encargo a «en preparación» con una sola acción, sin
pedir confirmación, y guardarlo. La misma página MUST pasar a dejar cambiar todo lo que estaba
bloqueado, sin volver a cargarla. El encargo MUST conservar la fecha de su último PDF, y el fichero
MUST NOT cambiar (RF-7, RF-40, RF-5).

#### Scenario: Un encargo con «PDF generado» vuelve a «en preparación» con una sola acción
- **GIVEN** el encargo 20260031 de «Interiorismos García», con «PDF generado» el 01/02/2027
- **WHEN** el diseñador lo abre desde la lista y pulsa «Poner en preparación»
- **THEN** el encargo pasa a «en preparación» sin pedir confirmación
- **AND** la lista lo muestra «en preparación», con 01/02/2027 como fecha del último PDF

#### Scenario: De vuelta en preparación se puede cambiar todo
- **GIVEN** que el diseñador ha puesto en preparación el encargo 20260031
- **WHEN** cambia el cliente, el proyecto, la fecha de comienzo, una nota y unas horas, y añade y quita un entregable, una orden y un tipo de documentación
- **THEN** al volver a abrir el encargo están todos los cambios
- **AND** la lista muestra el cliente, el proyecto y el total nuevos

#### Scenario: El PDF anterior sigue ahí mientras se corrige
- **GIVEN** el encargo 20260031, con «PDF generado» y «20260031 - Interiorismos García.pdf» en el directorio de salida
- **WHEN** el diseñador lo pone en preparación y cambia el cliente y unas horas, sin generar el contrato
- **THEN** «20260031 - Interiorismos García.pdf» sigue en el directorio de salida, sin cambios

#### Scenario: La vuelta a preparación se conserva tras un cierre forzado
- **GIVEN** que el diseñador acaba de poner en preparación el encargo 20260031
- **WHEN** la herramienta se cierra de golpe y la vuelve a abrir
- **THEN** el encargo sigue «en preparación» y se puede editar

### Requirement: Aviso si no se puede poner en preparación
Si la vuelta a «en preparación» no se puede guardar, el diseñador MUST ver un aviso de que no se ha
podido y de qué directorio debe comprobar. El encargo MUST seguir con «PDF generado» y sin poder
editarse, en todas las ventanas y en lo guardado, y SHALL poder volver a intentarse (RF-40, RNF-7,
RNF-10).

#### Scenario: Si no se puede guardar la vuelta a preparación, se avisa
- **GIVEN** el encargo 20260031, con «PDF generado», y que no se puede escribir en el directorio de datos
- **WHEN** el diseñador pulsa «Poner en preparación»
- **THEN** ve «El encargo no se ha puesto en preparación, porque no se ha podido guardar. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el encargo sigue con «PDF generado» y no se puede editar

#### Scenario: Se puede volver a intentar
- **GIVEN** que poner el encargo en preparación acaba de fallar, y que ya se puede escribir en el directorio de datos
- **WHEN** el diseñador pulsa otra vez «Poner en preparación»
- **THEN** el encargo pasa a «en preparación», el aviso desaparece y se puede editar

### Requirement: Una ventana atrasada no deshace lo corregido en otra
Al pulsar «Poner en preparación» en una ventana que se pintó antes de que otra lo hiciera, la
herramienta MUST NOT mostrar ningún error ni deshacer ningún cambio. La ventana SHALL pasar a mostrar
el encargo tal como está, y dejar editarlo (RF-40, RNF-7).

#### Scenario: Poner en preparación desde una ventana atrasada
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas con «PDF generado», y que en la primera el diseñador lo ha puesto en preparación y ha cambiado el proyecto a «Reforma de baño y aseo»
- **WHEN** en la segunda pulsa «Poner en preparación»
- **THEN** no aparece ningún error, y la segunda ventana muestra el encargo «en preparación», con el proyecto «Reforma de baño y aseo», y deja editarlo

## MODIFIED Requirements

### Requirement: Página de un encargo con «PDF generado»
La página de un encargo con «PDF generado» SHALL mostrar todos sus datos y el aviso «PDF
generado el dd/mm/aaaa. Para cambiar algo, vuelve a ponerlo en preparación.», con el botón «Poner en
preparación». Sus campos MUST estar en solo lectura, no deshabilitados, y MUST NOT haber ningún
botón ni desplegable para añadir, quitar o generar (RF-7, RF-40).

#### Scenario: Un encargo con «PDF generado» se puede leer, pero no cambiar
- **GIVEN** que el encargo 20260031 tiene el PDF generado el 01/02/2027
- **WHEN** el diseñador lo abre
- **THEN** ve todos sus datos, sus entregables con sus notas, órdenes, horas e importes, su documentación, sus totales y sus plazos, y «PDF generado el 01/02/2027. Para cambiar algo, vuelve a ponerlo en preparación.» con el botón «Poner en preparación»
- **AND** no puede cambiar el cliente, el proyecto, la fecha de comienzo, los entregables, sus notas, la documentación, las órdenes ni las horas, ni volver a generar el contrato

#### Scenario: La página pasa a solo lectura al generar
- **GIVEN** que el diseñador tiene abierto un encargo completo
- **WHEN** genera el contrato
- **THEN** la misma página pasa a mostrar «PDF generado», el aviso con la fecha y su botón, y sus datos en solo lectura, sin volver a cargarla

### Requirement: Otra ventana no cambia un encargo con «PDF generado»
Una ventana que se abrió antes de generar el PDF MUST NOT cambiar el encargo ni volver a
generar el contrato. Al intentarlo, SHALL pasar a mostrar el encargo tal como está, en solo
lectura y con el aviso de su «PDF generado» a la vista (RF-40, RNF-7).

#### Scenario: Otra ventana abierta tampoco puede cambiarlo
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador cambia unas horas
- **THEN** el encargo y su PDF no cambian, y la segunda ventana avisa de que el encargo tiene el PDF generado y muestra las horas con las que salió

#### Scenario: Otra ventana abierta no puede volver a generar el contrato
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador intenta generar el contrato
- **THEN** el PDF no cambia, y la segunda ventana avisa de que el encargo tiene el PDF generado

#### Scenario: Ningún cambio desde otra ventana llega al encargo
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador intenta cambiar el cliente, el proyecto, la fecha de comienzo, una nota o la documentación, o añadir o quitar un entregable o una orden
- **THEN** en cada caso el encargo no cambia y la segunda ventana avisa de que tiene el PDF generado
