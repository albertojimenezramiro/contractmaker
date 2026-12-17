# ui-theme Specification

## Purpose

Que todas las pantallas de la herramienta se vean como una sola: los colores y el aspecto
por defecto salen de un único tema, el de la guía de interfaz, y ningún componente
escribe colores propios (ADR-0017, RNF-2).

## Requirements

### Requirement: Un único tema
El tema SHALL fijar los colores semánticos de la guía de interfaz —`primary` #1f5f8b,
`negative` #b3261e, `warning` #8a5a00, `positive` #2e7d32 y `muted` #5f6b76— y el aspecto
por defecto: campos `outlined dense`, botones `no-caps unelevated` y tablas
`flat bordered dense`. Cada valor de color MUST escribirse una sola vez, en el tema.

#### Scenario: Colores semánticos
- **WHEN** se aplica el tema
- **THEN** `primary`, `negative`, `warning`, `positive` y `muted` tienen los valores de la guía de interfaz

#### Scenario: Aspecto por defecto
- **GIVEN** que el tema está aplicado
- **WHEN** se crean un campo de texto, un botón y una tabla sin indicar su aspecto
- **THEN** el campo es `outlined dense`, el botón `no-caps unelevated` y la tabla `flat bordered dense`

### Requirement: Ningún color fuera del tema
Fuera del tema, el código de la interfaz MUST NOT contener colores literales (`#…`,
`rgb(…)`) ni clases de color de Tailwind (`text-red-500`, `bg-gray-200`…), y SHALL usar
los nombres semánticos. Un test SHALL comprobarlo y, si falla, nombrar el fichero, la
línea y el color (C-UI-4).

#### Scenario: Color literal en un componente
- **GIVEN** un componente de la interfaz que escribe `#b3261e` o `text-red-500`
- **WHEN** se ejecutan los tests
- **THEN** el test de colores falla y nombra el fichero, la línea y el color

#### Scenario: Nombre semántico en un componente
- **GIVEN** un componente de la interfaz que escribe `text-negative`
- **WHEN** se ejecutan los tests
- **THEN** el test de colores pasa

### Requirement: La herramienta usa el tema
Todas las páginas de la herramienta SHALL mostrarse con el tema.

#### Scenario: Página de inicio con el tema
- **WHEN** se abre la página de inicio de la herramienta
- **THEN** se muestra con los colores y el aspecto por defecto del tema
