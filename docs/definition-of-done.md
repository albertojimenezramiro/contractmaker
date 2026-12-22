# Definición de terminado

Actualizado: 22/12/2026.

Condiciones para dar un ticket por terminado y entregable. No dicen qué hace el ticket
(eso son sus criterios de aceptación), sino cómo se entrega cualquier ticket de su tipo.

El DoD de un ticket = **proyecto + su naturaleza + cada una de sus capas + sus condiciones
propias**. Los tickets citan las condiciones por id. Los ids no se reutilizan. Una
condición retirada se queda tachada con su fecha: ~~C-<CAPA>-n~~ retirada <fecha>.

## Cómo se garantiza

- `[hook]`: un hook de Claude Code bloquea al agente si no se cumple.
- `[CI]`: un paso del pipeline lo comprueba y bloquea la fusión.
- `[revisión]`: lo comprueba la revisión adversarial del ticket.
- `[manual]`: lo comprueba una persona antes de cerrar.

## Proyecto

- **P-1** `./tests.sh` pasa en la integración continua tras el push del ticket: lint,
  formato, tests de los tres niveles y prueba de humo. `[CI]`
- **P-2** Cada test cita en su nombre o en su docstring el RF, RNF o ADR que prueba. `[CI]`
- **P-3** Se ha hecho `/adversarial-review` sobre los commits del ticket; el veredicto no es
  FAIL y cada Major está corregido o aceptado por el usuario. `[manual]`
- **P-4** Cada tarea del ticket está marcada en el `tasks.md` del cambio y tiene su propio
  commit en Conventional Commits, con el id del ticket como ámbito. `[manual]`
- **P-5** Ningún fichero tiene una firma, un IBAN o un email que no sean de ejemplo; el
  único email real admitido es `3dmagister@gmail.com`. `[CI]` en el código, los tests y la
  configuración de ejemplo; `[revisión]` en el resto.
- **P-6** Los términos del dominio en el código son los de «En código» del glosario, y un
  término nuevo está añadido al glosario. `[revisión]`

## Naturalezas

Cada ticket declara una.

### Funcionalidad: entrega criterios de una o varias historias

Incluye los hallazgos aplazados de una revisión que recoge un criterio.

- **N-FUN-1** Cada criterio que el ticket cierra tiene un scenario en las specs del cambio
  y un test que comprueba su `THEN`. `[revisión]`
- **N-FUN-2** Los criterios que el ticket cierra se han recorrido de punta a punta en la
  aplicación arrancada con `./start.sh`: al terminar el ticket, si tiene capa de
  interfaz; si no, al terminar la historia, junto con los de los demás tickets. Lo que
  tiene un test de `tests/browser` (ADR-0021) no se vuelve a recorrer a mano. `[manual]`
- **N-FUN-3** El último ticket de la última historia de una épica añade un test de
  `tests/ui` que recorre el «Terminada cuando» de su README, con los mismos pasos y datos:
  parte de la pantalla de inicio y termina comparando con lo que hay en disco leído con un
  repositorio nuevo. Cita en su docstring los RF que recorre y pasa en la integración
  continua antes de archivar. Un cambio posterior que modifique el recorrido lo hace con un
  scenario modificado en las specs, no editando las aserciones. `[revisión]`

### Bug: hace cumplir un criterio o requisito que se incumplía

Incluye los hallazgos aplazados de una revisión que no recoge ningún criterio.

- **N-BUG-1** Hay un test que falla sin la corrección y pasa con ella, y cita el criterio o
  requisito que se incumplía. `[revisión]`
- **N-BUG-2** El ticket dice de dónde viene el fallo (criterio, requisito o hallazgo AR-n);
  si estaba apuntado como pendiente en el backlog, la nota se quita. `[manual]`

### Refactorización: cambia el código sin cambiar el comportamiento

- **N-REF-1** El diff no borra tests ni cambia las aserciones de los existentes; solo los
  mueve o los renombra. `[revisión]`
- **N-REF-2** El cambio no tiene specs delta: `openspec/specs/` no cambia. `[revisión]`

### Habilitador: permite que otros tickets se puedan hacer o cerrar

- **N-HAB-1** El ticket nombra los tickets o historias que desbloquea, y lo que entrega
  tiene tests propios aunque aún no lo pida ningún criterio. `[revisión]`
- **N-HAB-2** No entrega nada visible para el usuario que no pida un criterio. `[revisión]`

### Verificación: demuestra que algo ya construido cumple un RF o RNF

Añade tests que faltaban, o una medición o comprobación manual registrada. No cambia el
código de producción.

- **N-VER-1** Cada medición o comprobación manual queda en `docs/prd/mediciones-rnf.md`
  con su fecha, sus condiciones y el resultado frente al umbral del RNF. `[manual]`
- **N-VER-2** Un resultado que no cumple abre un ticket Bug; no se corrige en este
  ticket. `[manual]`
- **N-VER-3** El diff no toca el código de producción (`contractmaker/`, `main.py`).
  `[revisión]`

## Capas

Cada ticket declara una o varias.

### Dominio: `contractmaker/domain/`; encargo, catálogo, cálculos, reglas y estados, y el contrato del repositorio

- **C-DOM-1** Ningún módulo del dominio importa la interfaz, la persistencia, la
  configuración, `open_jobs`, NiceGUI, `sqlite3` ni `tomllib`. `[CI]`
- **C-DOM-2** Horas, tarifas e importes son `Decimal`, y solo se redondea en
  `domain/calculation.py`: los importes, con `ROUND_HALF_UP`; los plazos, hacia arriba al día
  entero (ADR-0012). `[revisión]`
- **C-DOM-3** Las fechas y los años salen del reloj inyectado, en hora de España; nunca de
  `datetime.now()` sin zona. `[revisión]`

### Aplicación: `open_jobs.py`, `app.py` y `main.py`; une la interfaz con el dominio y el repositorio, las pestañas que comparten encargo y el arranque

- **C-APP-1** La interfaz solo cambia encargos a través de `OpenJobs`: no importa la
  persistencia, el contrato del repositorio ni `sqlite3`. `[CI]`
- **C-APP-2** Cada operación nueva de `OpenJobs` que cambia un encargo tiene un test con dos
  pestañas sobre el mismo encargo. `[revisión]`

### Persistencia: `contractmaker/persistence/`; repositorios SQLite y en memoria, esquema y migraciones

- **C-DAT-1** Un cambio de esquema es una migración nueva y numerada, nunca la edición de
  una existente, con un test que migra desde la versión anterior y comprueba la copia
  previa. `[revisión]`
- **C-DAT-2** Cada método nuevo o modificado del repositorio pasa los mismos tests con el
  repositorio en memoria y con SQLite. `[revisión]`

### Interfaz: `contractmaker/ui/`; pantallas y componentes NiceGUI, y los textos y formatos que ve el usuario

- **C-UI-1** Los textos que ve el usuario están en castellano, y los importes y las fechas,
  como «1.234,56 €» y «dd/mm/aaaa». `[revisión]`
- **C-UI-2** Cada pantalla o componente nuevo tiene un test en `tests/ui` con la fixture
  `user` de NiceGUI. `[revisión]`
- **C-UI-3** Las pantallas que toca el ticket se usan a 1366 × 768 sin desplazamiento
  horizontal: a mano, o con su test de `tests/browser` cuando la pantalla lo tenga
  (ADR-0021). `[manual]`
- **C-UI-4** Los colores salen del tema: ningún color literal (`#…`, `rgb(…)`) ni clase de
  color de Tailwind fuera de `contractmaker/ui/theme.py` ([guía de interfaz](interfaz.md),
  §3). `[CI]`
- **C-UI-5** Cada componente nuevo o modificado lista sus estados en su docstring y los
  tiene en el catálogo de estados; sigue las piezas, los patrones y el tono de la
  [guía de interfaz](interfaz.md); y una pieza base nueva está aprobada por el usuario y
  añadida a la guía. `[revisión]`
- **C-UI-6** La lista de revisión manual de la [guía de interfaz](interfaz.md) (§7) se ha
  pasado sobre los estados del catálogo que toca el ticket. `[manual]`

### Configuración: `contractmaker/configuration/` y los TOML que edita el diseñador (sus datos y los catálogos)

- **C-CFG-1** Cada valor nuevo se valida al cargar; si no es válido, el mensaje dice en
  castellano el fichero, la clave y qué se esperaba, y hay un test de ese caso.
  `[revisión]`
- **C-CFG-2** `config-sample/` incluye lo nuevo, solo con datos de ejemplo. `[revisión]`

### Contrato: el módulo que convierte los datos del contrato en PDF, con su plantilla

- **C-CON-1** Solo este módulo importa Jinja2 y WeasyPrint (ADR-0023). `[CI]`, con un test
  que añade E3-H1.T2.
- **C-CON-2** Los datos se escapan al entrar en la plantilla, y un dato que falta hace fallar
  la generación; hay un test de cada caso. `[revisión]`
- **C-CON-3** Un cambio de la plantilla o de su CSS pasa los tests de maquetación con 1 y con
  10 entregables. `[CI]`

### Entorno: `Dockerfile`, `start.sh`, `tests.sh`, `ci.yml` y dependencias

- **C-ENT-1** La CI solo ejecuta `./tests.sh` y `./tests-browser.sh`; una comprobación
  nueva se añade a uno de los dos, y la que pide un navegador, al segundo (ADR-0021).
  `[revisión]`
- **C-ENT-2** Cada dependencia va con versión exacta (`==`) en `requirements*.txt`. `[CI]`
- **C-ENT-3** Si cambia cómo se arranca o se prueba, se actualizan la §1.4 del `README.md`
  y «Comandos» de `CLAUDE.md`. `[revisión]`
