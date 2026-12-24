# quality-checks Specification

## Purpose

Comprobar cada cambio con un solo comando, igual en el equipo que en la integración
continua: lint, tests en tres niveles dentro del contenedor, la imagen de producción y
la separación de capas (ADR-0003, ADR-0010, ADR-0011).

## Requirements

### Requirement: Un solo comando para todas las comprobaciones
`tests.sh` SHALL construir la imagen de test y ejecutar dentro del contenedor, en este
orden, `ruff check`, `ruff format --check` y los tests de `tests/domain`,
`tests/integration` y `tests/ui` con un informe de cobertura sin umbral. MUST terminar
con un código distinto de 0 si cualquier paso falla.

#### Scenario: Todo en verde
- **GIVEN** un código que cumple las reglas de Ruff y cuyos tests pasan
- **WHEN** se ejecuta `tests.sh`
- **THEN** termina con código 0 y muestra el informe de cobertura

#### Scenario: Fallo de lint
- **GIVEN** un fichero de Python que incumple una regla de Ruff o su formato
- **WHEN** se ejecuta `tests.sh`
- **THEN** termina con un código distinto de 0 e indica el fichero y la regla

#### Scenario: Fallo de un test
- **GIVEN** un test que falla
- **WHEN** se ejecuta `tests.sh`
- **THEN** termina con un código distinto de 0

### Requirement: Prueba de humo de la imagen de producción
`tests.sh` SHALL arrancar la imagen de producción con un usuario arbitrario y comprobar
que la página de inicio responde con 200 a `Host: localhost` y con 400 a un `Host`
ajeno, y MUST parar el contenedor al terminar, pase o falle.

#### Scenario: Imagen de producción sana
- **GIVEN** la imagen de producción recién construida
- **WHEN** `tests.sh` la arranca con un usuario arbitrario y le hace las peticiones
- **THEN** la imagen de producción responde 200 a `Host: localhost` y 400 a `Host: attacker.example`, y el contenedor queda parado

### Requirement: La imagen de producción no lleva herramientas de desarrollo
La imagen de producción MUST NOT incluir pytest, pytest-asyncio, pytest-cov ni Ruff, ni
Playwright ni su navegador, ni los tests, ni el catálogo de estados. `tests.sh` SHALL
comprobar que el catálogo de estados, el paquete de Playwright y el directorio de su
navegador no están en la imagen de producción (ADR-0017, ADR-0021).

#### Scenario: Imagen de producción
- **WHEN** se inspeccionan los paquetes instalados en la imagen de producción
- **THEN** no aparece ninguna herramienta de test ni de lint

#### Scenario: El catálogo de estados no está en la imagen de producción
- **GIVEN** la imagen de producción recién construida
- **WHEN** `tests.sh` busca en ella el directorio del catálogo de estados
- **THEN** no lo encuentra; si lo encontrara, `tests.sh` terminaría con un código distinto de 0 y lo diría

#### Scenario: Playwright no está en la imagen de producción
- **GIVEN** la imagen de producción recién construida
- **WHEN** `tests.sh` busca en ella el paquete de Playwright
- **THEN** no lo encuentra; si lo encontrara, `tests.sh` terminaría con un código distinto de 0 y lo diría

#### Scenario: El navegador de Playwright no está en la imagen de producción
- **GIVEN** la imagen de producción recién construida
- **WHEN** `tests.sh` busca en ella el directorio del navegador de Playwright
- **THEN** no lo encuentra; si lo encontrara, `tests.sh` terminaría con un código distinto de 0 y lo diría

### Requirement: El dominio no depende de la interfaz ni de la persistencia
Ningún módulo de la capa de dominio MUST importar la capa de interfaz, la de
persistencia, NiceGUI ni `sqlite3` (ADR-0003). Un test SHALL comprobarlo.

#### Scenario: Import prohibido en el dominio
- **GIVEN** un módulo del dominio que importa NiceGUI o la capa de persistencia
- **WHEN** se ejecutan los tests
- **THEN** el test de capas falla y nombra el módulo y el import

### Requirement: Integración continua en cada cambio
La integración continua SHALL ejecutar `tests.sh` y `tests-browser.sh` en cada push y en
cada pull request, cada uno en su propio trabajo, y el resultado de cada trabajo MUST verse
en GitHub.

#### Scenario: Pull request
- **WHEN** se abre o se actualiza un pull request contra `main`
- **THEN** GitHub ejecuta `tests.sh` y `tests-browser.sh` y muestra si ha pasado cada uno

#### Scenario: Falla solo la capa de navegador
- **GIVEN** un test de navegador que falla y unas comprobaciones de `tests.sh` en verde
- **WHEN** se abre o se actualiza un pull request contra `main`
- **THEN** el trabajo de `tests-browser.sh` falla y el de `tests.sh` pasa

### Requirement: Una capa de tests con navegador real, aparte de tests.sh
`tests-browser.sh` SHALL construir la imagen con Playwright y su Chromium y ejecutar
dentro del contenedor los tests de `tests/browser` con un navegador real, y MUST terminar
con un código distinto de 0 si cualquier test falla. `tests.sh` MUST NOT ejecutar los
tests de `tests/browser` ni necesitar Playwright en su imagen (ADR-0021).

#### Scenario: Todo en verde
- **GIVEN** tests de navegador que pasan
- **WHEN** se ejecuta `tests-browser.sh`
- **THEN** termina con código 0

#### Scenario: tests.sh no ejecuta la capa de navegador
- **GIVEN** tests en `tests/browser` y una imagen de test sin Playwright
- **WHEN** se ejecuta `tests.sh`
- **THEN** no ejecuta ninguno de los tests de `tests/browser` y su resultado no depende de ellos

### Requirement: Cada test de navegador usa la aplicación real y sus propios datos
Cada test de `tests/browser` SHALL arrancar la aplicación real en su propio proceso, en un
puerto libre y con un directorio de datos temporal, y abrir un navegador con una ventana de
1366 × 768 y el idioma que el test pida. Los datos de un test MUST NOT verse en otro.

#### Scenario: Ventana e idioma del navegador
- **WHEN** un test pide el idioma `en-US`
- **THEN** el navegador informa `en-US` como idioma y su ventana mide 1366 × 768

### Requirement: Un error de la consola del navegador hace fallar el test
Un test de navegador MUST fallar, o terminar con error al cerrarse, si la consola del
navegador registra un error mientras se ejecuta, aunque todas sus comprobaciones pasen.
La comprobación está en el cierre del test, no en su cuerpo.

#### Scenario: Error de consola
- **GIVEN** una página que registra un error en la consola
- **WHEN** un test de navegador la visita
- **THEN** el test falla o termina con error al cerrarse, y dice qué error registró

### Requirement: Solo el módulo del contrato usa las librerías que componen el PDF
Solo el módulo que convierte los datos del contrato en PDF MUST importar Jinja2 y WeasyPrint
(ADR-0023). Un test SHALL comprobarlo.

#### Scenario: Import prohibido fuera del módulo del contrato
- **GIVEN** un módulo de la aplicación, fuera del que compone el PDF, que importa Jinja2 o WeasyPrint
- **WHEN** se ejecutan los tests
- **THEN** el test de capas falla y nombra el módulo y el import
