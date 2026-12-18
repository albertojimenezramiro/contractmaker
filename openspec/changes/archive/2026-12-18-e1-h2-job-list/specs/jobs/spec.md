# Spec Delta

## MODIFIED Requirements

### Requirement: Lista de encargos
La página de inicio SHALL mostrar todos los encargos con su número de contrato, cliente,
proyecto, importe total («1.234,56 €»), la fecha del último PDF («dd/mm/aaaa», o «sin
generar» si no hay) y su estado, del número más alto al más bajo, sin paginar. Un dato
vacío MUST verse en blanco y un texto largo MUST verse entero (RF-5, RNF-6, RNF-10).

#### Scenario: Cada encargo muestra sus seis datos sin abrirlo
- **GIVEN** que existe el encargo 20260031 de «Interiorismos García», con el proyecto «Reforma para baño estrecho», sin entregables y sin PDF generado
- **WHEN** el diseñador abre la lista de encargos
- **THEN** la fila del encargo muestra: 20260031, «Interiorismos García», «Reforma para baño estrecho», «0,00 €», «sin generar» y «en preparación»

#### Scenario: Tres encargos
- **GIVEN** que existen los encargos 20260031, 20260032 y 20270033
- **WHEN** el diseñador abre la lista de encargos
- **THEN** aparecen en el orden 20270033, 20260032 y 20260031

#### Scenario: El estado se ve en castellano
- **GIVEN** que existen el encargo 20260031, en preparación, y el 20260032, con «PDF generado»
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el estado del 20260031 es «en preparación» y el del 20260032, «PDF generado»

#### Scenario: Encargo recién creado
- **WHEN** se crea un encargo desde la página de inicio
- **THEN** aparece en la lista sin recargar la página

#### Scenario: La lista tiene los 500 encargos en 2 segundos o menos
- **GIVEN** que existen 500 encargos
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en 2 segundos o menos están en la lista los 500 encargos, cada uno con sus seis datos, aunque haya que desplazarse para verlos todos

#### Scenario: Un dato vacío se ve en blanco
- **GIVEN** que existe el encargo 20260031, sin cliente y sin proyecto
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en ese encargo, las casillas del cliente y del proyecto aparecen en blanco, sin ningún texto
- **AND** se ven igualmente su número, «0,00 €», «sin generar» y «en preparación»

#### Scenario: Un encargo creado en otra pestaña aparece al volver a cargar la lista
- **GIVEN** que la herramienta está abierta en dos pestañas y la lista solo tiene el encargo 20260031
- **WHEN** el diseñador crea en una pestaña el encargo 20260032 y, después, vuelve a cargar la lista en la otra pestaña
- **THEN** la lista de la segunda pestaña muestra el 20260032 y el 20260031

#### Scenario: Los nombres largos se ven enteros
- **GIVEN** que existe un encargo cuyo proyecto tiene 150 caracteres
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el proyecto se ve entero, en varias líneas si hace falta, sin recortar

## ADDED Requirements

### Requirement: Lista vacía
Sin encargos, en el sitio de la lista el diseñador SHALL ver «Todavía no hay encargos.
Crea el primero con el formulario de arriba.», que remite al formulario de crear un
encargo de la misma página. Al crear el primer encargo, el aviso MUST desaparecer y la
lista mostrarlo, sin recargar la página (RF-6).

#### Scenario: Sin encargos, la lista lo indica y ofrece crear uno
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador abre la lista de encargos
- **THEN** ve «Todavía no hay encargos. Crea el primero con el formulario de arriba.»
- **AND** el formulario para crear un encargo está en la misma página, encima del aviso

#### Scenario: Al crear el primer encargo, la lista deja de estar vacía
- **GIVEN** que no hay ningún encargo y es 2026
- **WHEN** el diseñador crea desde la lista vacía un encargo de «Interiorismos García»
- **THEN** el aviso de que no hay encargos desaparece
- **AND** la lista muestra el encargo 20260025 de «Interiorismos García»

### Requirement: Fecha del último PDF
Cada encargo SHALL tener la fecha de su último PDF generado, vacía mientras no se haya
generado ninguno (RF-5). Hasta que se generen PDF (E3), la fecha MUST NOT guardarse: un
encargo leído de los datos guardados la tiene siempre vacía.

#### Scenario: Un encargo nuevo no tiene PDF
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo
- **THEN** el encargo no tiene fecha del último PDF
