# Proposal

## Why

I0 dejó crear un encargo solo con el nombre del cliente. La historia E1-1
(`docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md`) pide darlo de alta con lo que
el diseñador ya sabe —cliente, proyecto y fecha de comienzo, todos opcionales—, ver su
número de contrato al crearlo y que nunca parezca guardado algo que no se ha guardado
(RF-1, RF-2, RF-4, RF-43, RNF-7). Es el primer paso del recorrido de E1 y lo necesitan
todas las historias que vienen detrás. La historia también estrena el tema y el catálogo
de estados de la [guía de interfaz](../../../docs/interfaz.md) (ADR-0017), que usarán
todas las pantallas siguientes.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E1-1.1 · El encargo nace con cliente, proyecto y fecha de comienzo.** El encargo
  tiene fecha de comienzo; un dato formado solo por espacios cuenta como vacío; una fecha
  que no existe o que no está escrita como «dd/mm/aaaa» se rechaza con un mensaje en
  castellano; el encargo se crea con los tres datos a la vez; existe el error de encargo
  no guardado. Los criterios de numeración (CA-6, CA-7, CA-8) y el de dos pestañas
  (CA-11), que ya se cumplen, quedan enlazados a sus scenarios y tests.
- **E1-1.4 · Tema y catálogo de estados.** El tema de la guía (paleta, colores
  semánticos y aspecto por defecto) en un solo módulo, y un test que prohíbe colores
  literales fuera de él. El catálogo de estados, un programa aparte que se arranca con
  `./components.sh` y muestra con el tema cada estado de los componentes existentes, con
  un test que los abre todos. La imagen de producción no lo incluye, y `tests.sh` lo
  comprueba. El tema todavía no se aplica en la herramienta.
- **E1-1.2 · Guardar la fecha de comienzo.** La fecha se guarda y se recupera, también
  tras un cierre forzado y en una base de datos anterior al cambio (primera migración
  real, a la versión 2 del esquema). Un fallo de la base de datos al crear o guardar un
  encargo llega como el error de encargo no guardado, sin el detalle técnico.
- **E1-1.3 · Crear el encargo con los tres datos desde la pantalla.** El formulario pide
  cliente, proyecto y fecha de comienzo (con calendario); al crear, el diseñador ve
  «Encargo 20260025 creado»; una fecha no válida se señala debajo del campo y no se crea
  el encargo; si no se ha podido guardar, un aviso en pantalla lo dice y el formulario
  conserva lo escrito. La herramienta pasa a usar el tema. Se quita del README de E1 la
  nota «Pendiente de I0» de AR-5, que recoge CA-10.

## Capabilities

### New Capabilities

- `ui-theme`: el aspecto común de la interfaz: los colores y el aspecto por defecto salen
  de un único tema, y ningún componente escribe colores propios.
- `component-catalog`: el catálogo de estados, un programa de desarrollo aparte que
  muestra cada componente en cada uno de sus estados y que la herramienta nunca muestra.

### Modified Capabilities

- `jobs`: crear un encargo pasa a pedir cliente, proyecto y fecha de comienzo, con el
  número visible al crearlo; se añaden la validación de la fecha de comienzo (RF-43) y el
  aviso de encargo no guardado (CA-10).
- `calculations`: el número de contrato toma el año de la hora de España; los scenarios
  pasan a ser los de CA-6, CA-7 y CA-8.
- `job-storage`: el cierre forzado conserva también la fecha de comienzo (CA-9); una base
  de datos de la versión 1 se migra a la 2; los dos encargos creados en dos pestañas son
  los de CA-11; se añade el fallo al guardar.
- `quality-checks`: la imagen de producción tampoco incluye el catálogo de estados, y
  `tests.sh` lo comprueba.

## Impact

- **Código nuevo:** `contractmaker/domain/formats.py`, `contractmaker/ui/theme.py`,
  `contractmaker/ui/base.py` (`DateField`, `Notice`), `dev/component_catalog.py`,
  `components.sh`.
- **Código modificado:** `contractmaker/domain/job.py`, `contractmaker/domain/repository.py`
  (solo docstrings), `contractmaker/open_jobs.py`, `contractmaker/persistence/`
  (`migrations.py`, `sqlite_repository.py`, `memory_repository.py`),
  `contractmaker/ui/new_job_form.py`, `contractmaker/ui/home_page.py`,
  `contractmaker/app.py`, `Dockerfile` (`dev/` solo en la etapa `test`), `tests.sh`.
- **Datos:** el esquema pasa a la versión 2 (columna de la fecha de comienzo). Al
  arrancar, una base de datos existente se copia antes de migrar. Aún no hay encargos
  reales.
- **Documentación:** `README.md` (§1.4, `./components.sh`), `CLAUDE.md` («Dónde está cada
  cosa» apunta a la guía de interfaz; «Comandos» incluye `./components.sh`),
  `docs/backlog/E1-crear-encargo/README.md` (se quita la nota de AR-5).
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** mostrar el proyecto y la fecha en la lista y la lista vacía
  (E1-2); la página del encargo y editar sus datos (E1-3); las piezas base `EmptyState`,
  `StatusBadge`, `PageHeader` y siguientes, que reserva la guía para historias
  posteriores.
