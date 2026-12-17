# component-catalog Specification

## Purpose

Ver cada componente de la interfaz en cada uno de sus estados, con datos fijos y sin
reproducirlos en la herramienta, para revisarlos a mano y para que un test compruebe que
todos se pintan (ADR-0017).

## Requirements

### Requirement: Catálogo de estados
El catálogo de estados SHALL ser un programa aparte de la herramienta que muestra, con el
tema y con datos fijos que no tocan el directorio de datos, cada estado declarado de cada
componente: `HomePage` (normal, modo de demostración), `NewJobForm` (vacío) y `JobList`
(sin encargos, con encargos, nombre largo), y los que añadan los tickets siguientes.

#### Scenario: Índice del catálogo
- **WHEN** se abre la página principal del catálogo
- **THEN** aparece un enlace por cada estado de cada componente, con el nombre del componente y del estado

#### Scenario: Un estado del catálogo
- **WHEN** se abre el estado «nombre largo» de `JobList`
- **THEN** se ve la lista de encargos con un cliente de nombre largo, con el tema aplicado

### Requirement: Cada estado se pinta
Un test SHALL abrir cada estado del catálogo y MUST fallar, nombrando el componente y el
estado, si alguno no se pinta.

#### Scenario: Un estado que deja de pintarse
- **GIVEN** un estado del catálogo cuyo componente lanza un error al pintarse
- **WHEN** se ejecutan los tests
- **THEN** el test del catálogo falla y nombra el componente y el estado

### Requirement: Arranque del catálogo
El catálogo SHALL arrancarse con `./components.sh` en `http://localhost:8081`, publicado
solo en el propio equipo, y MUST avisar al arrancar de que muestra datos fijos y no los
encargos del diseñador. La herramienta MUST NOT mostrar el catálogo.

#### Scenario: Arrancar el catálogo
- **WHEN** se ejecuta `./components.sh`
- **THEN** el catálogo responde en `http://localhost:8081`, solo desde el propio equipo, y el script avisa de que son datos fijos

#### Scenario: La herramienta no muestra el catálogo
- **GIVEN** la herramienta arrancada
- **WHEN** se pide una página del catálogo a la herramienta
- **THEN** responde que no existe
