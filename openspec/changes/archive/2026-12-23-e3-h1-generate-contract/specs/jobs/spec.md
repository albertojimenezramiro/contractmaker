# Spec Delta

## MODIFIED Requirements

### Requirement: Fecha del último PDF
Cada encargo SHALL tener la fecha de su último PDF generado, vacía mientras no se haya
generado ninguno (RF-5). Al generar el PDF, el encargo MUST quedarse con la fecha del
contrato y conservarla después de cerrar la herramienta, también de golpe (RF-4).

#### Scenario: Un encargo nuevo no tiene PDF
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo
- **THEN** el encargo no tiene fecha del último PDF

#### Scenario: El encargo queda con «PDF generado» y la fecha del PDF
- **GIVEN** que el diseñador ha generado el contrato del encargo 20260031 el 01/02/2027
- **WHEN** la herramienta se cierra de golpe y la vuelve a abrir
- **THEN** la lista muestra el encargo con el estado «PDF generado» y la fecha del último PDF 01/02/2027

### Requirement: Bloqueo con «PDF generado»
Generar el PDF SHALL pasar el encargo a «PDF generado». Un encargo con «PDF generado» MUST
rechazar cualquier cambio, y que se vuelva a generar su PDF, venga de donde venga la orden,
hasta que se vuelva a poner en preparación (RF-40).

#### Scenario: Cambio en un encargo con PDF generado
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se intenta cambiar su cliente
- **THEN** se rechaza con un error y el cliente no cambia

#### Scenario: Volver a poner en preparación
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se vuelve a poner en preparación y se cambia su cliente
- **THEN** el cambio se acepta

## ADDED Requirements

### Requirement: Página de un encargo con «PDF generado»
La página de un encargo con «PDF generado» SHALL mostrar todos sus datos y el aviso «PDF
generado el dd/mm/aaaa.». Sus campos MUST estar en solo lectura, no deshabilitados, y MUST NOT
haber ningún botón ni desplegable para añadir, quitar o generar (RF-7, RF-40).

#### Scenario: Un encargo con «PDF generado» se puede leer, pero no cambiar
- **GIVEN** que el encargo 20260031 tiene el PDF generado el 01/02/2027
- **WHEN** el diseñador lo abre
- **THEN** ve todos sus datos, sus entregables con sus notas, órdenes, horas e importes, su documentación, sus totales y sus plazos, y «PDF generado el 01/02/2027.»
- **AND** no puede cambiar el cliente, el proyecto, la fecha de comienzo, los entregables, sus notas, la documentación, las órdenes ni las horas, ni volver a generar el contrato

#### Scenario: La página pasa a solo lectura al generar
- **GIVEN** que el diseñador tiene abierto un encargo completo
- **WHEN** genera el contrato
- **THEN** la misma página pasa a mostrar «PDF generado», el aviso con la fecha y sus datos en solo lectura, sin volver a cargarla

### Requirement: Otra ventana no cambia un encargo con «PDF generado»
Una ventana que se abrió antes de generar el PDF MUST NOT cambiar el encargo ni volver a
generar el contrato. Al intentarlo, SHALL pasar a mostrar el encargo tal como está, en solo
lectura y con el aviso «PDF generado el dd/mm/aaaa.» a la vista (RF-40, RNF-7).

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
