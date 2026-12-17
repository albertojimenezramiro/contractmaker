# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` (`domain/job.py`) tiene número, cliente, proyecto y estado, con atributos de solo
  lectura y setters que comprueban el bloqueo (RF-40). No tiene fecha de comienzo ni
  normaliza los espacios.
- `OpenJobs.create(client_name)` calcula el número con el reloj inyectado, llama a
  `repository.add()` y solo después guarda el encargo en memoria: un `add()` que falla no
  deja el encargo en la lista ni consume su número.
- El esquema está en la versión 1 (`migrations.py`), con la copia previa y los tests de
  migración ya hechos. El repositorio tiene dos implementaciones con tests comunes
  parametrizados.
- `tests/domain/test_layers.py` prohíbe que la interfaz importe la persistencia,
  `contractmaker.domain.repository` y `sqlite3` (ADR-0016).
- Los tests corren en Docker como root: quitar el permiso de escritura a un directorio no
  impide escribir en él.
- La guía de interfaz (`docs/interfaz.md`) y ADR-0017 fijan el tema, las piezas base
  `DateField` y `Notice`, los patrones de formularios y avisos y el catálogo de estados.

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E1-1 tenga su scenario y su test (tabla al final).
- Que la interfaz reconozca un encargo no guardado sin saltarse las capas.
- Dejar el tema y el catálogo listos para todos los tickets de interfaz siguientes.

**Non-Goals:**

- Mostrar el proyecto y la fecha en la lista, y editar los datos de un encargo en
  pantalla (E1-2, E1-3). El dominio y la persistencia ya permiten cambiar y guardar la
  fecha, porque E1-1.2 lo prueba, pero ninguna pantalla lo hace todavía.
- Guardar un campo al salir de él: en el formulario de creación no se guarda nada hasta
  pulsar «Crear encargo»; el guardado al salir del campo llega con la edición en E1-3.

## Decisions

### 1. Interpretación de fechas en `domain/formats.py`

Un módulo nuevo del dominio con `parse_date(text) -> date | None`, `format_date(value) ->
str` e `InvalidDateError` (subclase de `ValueError`, con el mensaje en castellano para el
diseñador, como `InvalidQuantityError`).

- `parse_date` quita los espacios de los extremos; un texto vacío da `None`. Acepta solo
  `[0-9]{2}/[0-9]{2}/[0-9]{4}`, comparado con el texto entero (`fullmatch`), y construye
  `date(año, mes, día)`; si el formato no encaja o la
  fecha no existe, lanza `InvalidDateError("La fecha no existe. Escríbela como
  dd/mm/aaaa")`. Un solo mensaje para «31/02/2027» y para «mañana»: es el de la guía y
  dice qué se espera en los dos casos.
- `[0-9]` y no `\d`: en Python, `\d` también acepta las cifras de otras escrituras, y
  «٠٥/٠٢/٢٠٢٧», en cifras arábigo-índicas, pasaría por el 05/02/2027.
- No se usa `datetime.strptime`: acepta «5/2/2027» y depende de cómo se escriba el
  formato; la expresión regular deja el formato exacto a la vista.
- `format_date` da «05/02/2027». Hoy solo lo usan los tests (ida y vuelta); lo usarán la
  lista (E1-2) y el PDF (E3).
- **Alternativas:** en `calculation.py`, que es el de las reglas y el redondeo
  (ADR-0012); en `job.py`, pero el PDF lo necesitará sin pasar por el encargo; en la
  interfaz, pero la guía (§4, «Formatos») lo pone en el dominio.

### 2. El encargo normaliza sus textos y tiene fecha de comienzo

- `Job` recibe `start_date: date | None = None` y gana `set_start_date()`, que comprueba
  el bloqueo como los otros setters. E1-1.2 necesita guardar un cambio de fecha para
  probar `save()`.
- El constructor y los setters de `client_name` y `project_name` quitan los espacios de
  los extremos: un texto de solo espacios queda vacío (CA-5), y «  Interiorismos García »
  queda «Interiorismos García». Está en el dominio porque es una regla del encargo, no de
  la pantalla, y vale también para lo que llegue de E1-3.
- `OpenJobs.create(client_name, project_name, start_date)` recibe la fecha ya
  interpretada (`date | None`). La pantalla llama a `parse_date`. Así, E1-3 reutilizará
  la misma interpretación al editar, y la aplicación no sabe nada de «dd/mm/aaaa».

### 3. `JobNotSavedError` en `domain/job.py`

- La excepción está junto a `JobLockedError`: los dos son errores de una operación sobre
  un encargo que la pantalla tiene que reconocer. El contrato del repositorio
  (`domain/repository.py`) la declara en los docstrings de `add()` y `save()`.
- No va en `domain/repository.py` porque la interfaz no puede importar ese módulo
  (`test_layers.py`, ADR-0016), y abrirle una excepción al test debilitaría lo que
  protege.
- `SqliteJobRepository.add()` y `save()` traducen a `JobNotSavedError`, sin el texto de
  SQLite y encadenando la original (`from error`) para el registro, los errores de
  escritura: un `sqlite3.OperationalError` con un código propio de escritura
  (`SQLITE_READONLY`, `SQLITE_FULL`, `SQLITE_IOERR`, `SQLITE_BUSY`…: sin permiso de
  escritura, disco lleno, fallo de E/S, base de datos bloqueada) y un
  `sqlite3.DatabaseError` de base dañada. Los errores de programación siguen saliendo tal
  cual: `IntegrityError` distinto del número repetido, `ProgrammingError` y el
  `OperationalError` con el código genérico `SQLITE_ERROR`, que es el de un SQL que no
  encaja con el esquema.
  `DuplicateJobError` sigue igual: un número repetido no es un fallo de escritura.
- `OpenJobs.create()` no captura nada: si `add()` falla, la excepción sube y el encargo
  no entra en `_jobs`, como ya ocurre hoy.
- La pantalla captura solo `JobNotSavedError`; un error de programación sigue saliendo
  como error y no como «no se ha guardado».

### 4. Cómo se prueba un directorio sin escritura

- **Persistencia:** la conexión de prueba ejecuta `PRAGMA query_only=ON`, y SQLite
  rechaza cualquier escritura aunque el proceso sea root. Los tests comprueban que
  `add()` y `save()` lanzan `JobNotSavedError` y que la base de datos no cambia.
- **C-DAT-2:** los tests comunes de `add()` y `save()` siguen pasando con las dos
  implementaciones. El de la traducción del error es solo de SQLite, porque el
  repositorio en memoria no puede fallar al escribir; no es un incumplimiento de C-DAT-2.
- **Aplicación:** un repositorio de prueba (subclase de `InMemoryJobRepository` cuyo
  `add()` lanza `JobNotSavedError`) comprueba que el número no se consume.
- **Interfaz:** los tests de `tests/ui` arrancan `main.py`, que crea su propio
  `SqliteJobRepository`. El test sustituye con `monkeypatch` su método `add()` por uno
  que lanza `JobNotSavedError` y comprueba el aviso, que el formulario conserva lo
  escrito y que la lista no cambia. No depende de E1-1.2, así que E1-1.3 puede empezar
  antes. El estado «no guardado» del catálogo usa el repositorio de prueba en memoria.
- **De punta a punta (N-FUN-2):** a mano, con `./start.sh` y un directorio de datos sin
  permiso de escritura. El contenedor corre con el usuario del equipo, así que ahí sí
  falla de verdad.

### 5. Migración 2

`_add_start_date` ejecuta `ALTER TABLE jobs ADD COLUMN start_date TEXT`, que admite
`NULL`. La fecha se guarda como texto ISO (`date.isoformat()`, «2027-02-05») y se lee con
`date.fromisoformat()`: el orden alfabético coincide con el cronológico y no depende del
formato de pantalla. La migración 1 no se toca (C-DAT-1).

### 6. Tema en `ui/theme.py`

- La paleta en constantes con nombre descriptivo (`STEEL_BLUE = "#1f5f8b"`…), escritas una
  sola vez; `apply_theme()` fija los colores semánticos con `app.colors()` y el aspecto
  por defecto con `default_props()` de `ui.input`, `ui.number`, `ui.select`, `ui.button`
  y `ui.table`.
- El test de colores recorre `contractmaker/ui/` y `dev/`, salvo `theme.py`, y busca
  `#` seguido de 3, 4, 6 u 8 cifras hexadecimales, `rgb(`/`rgba(` y clases de color de
  Tailwind (`(text|bg|border)-<color>-<número>`). Informa del fichero, la línea y el
  color. Si un texto en castellano diera un falso positivo, se reescribe el texto; si
  pasa a menudo, ADR-0017 dice cuándo cambiar a revisión.
- E1-1.4 solo aplica el tema en el catálogo (N-HAB-2). E1-1.3 lo aplica en la
  herramienta llamando a `apply_theme()` desde `setup()`.

### 7. Catálogo de estados en `dev/`, solo en la imagen de test

- `dev/component_catalog.py` declara los estados una sola vez, en un diccionario
  componente → estado → función que lo pinta con datos fijos y un `OpenJobs` sobre
  `InMemoryJobRepository` con un reloj fijo. Registra una página índice (`/`) y una por
  estado (`/{componente}/{estado}`), aplica el tema y arranca en el puerto 8081.
- El test (`tests/ui/test_component_catalog.py`) usa la marca `nicegui_main_file` para
  arrancar el catálogo en lugar de `main.py`, lee los enlaces del índice y abre cada
  página. No importa el módulo del catálogo: registraría sus páginas fuera de la
  simulación de NiceGUI, y así los estados siguen declarándose una sola vez.
  ADR-0017 dejó sin comprobar que esa marca funcione con la fixture `user` del proyecto:
  es lo primero que se prueba en E1-1.4. Si no funcionara, el test importa el módulo del
  catálogo y registra sus páginas en el `user` de siempre; se cuenta en la tarea.
- El `Dockerfile` copia `dev/` solo en la etapa `test`, así que Ruff, los tests y el
  catálogo lo ven y producción no. `./components.sh` construye esa etapa, avisa de que
  son datos fijos y la arranca con `python -m dev.component_catalog` (con
  `python dev/component_catalog.py`, Python buscaría los módulos en `dev/` y no
  encontraría `contractmaker`), publicada en `127.0.0.1:8081` (ADR-0013).
- `tests.sh` añade, tras la prueba de humo,
  `docker run --rm --entrypoint test contractmaker ! -e /app/dev`. Falla si `dev/` está
  en producción y también si la comprobación no se puede ejecutar, y lo dice.
- El catálogo no lleva el filtro de `Host` de ADR-0013. Solo enseña datos fijos de
  ejemplo y no monta ningún directorio, así que una web que intente un ataque de *DNS
  rebinding* contra `localhost:8081` no ve nada del diseñador. Si algún día mostrara
  datos reales, necesitaría el filtro.
- **Alternativas:** una etapa `dev` aparte (la etapa `test` también necesitaría `dev/`
  para su test) o montar `dev/` como volumen (dos formas de tenerlo). Se descartaron con
  el usuario.

### 8. Piezas base y formulario (E1-1.3)

- `ui/base.py` estrena `DateField` (un `ui.input` con máscara `##/##/####`, icono de
  calendario que abre `ui.date` en un menú con `mask="DD/MM/YYYY"`, y un método para
  mostrar u ocultar el error debajo del campo) y `Notice` (franja con tono `negative`,
  `warning` o `positive`, siempre con texto, que se puede mostrar y ocultar). Las dos ya
  están reservadas en la guía con sus estados; se añaden al catálogo.
- Las piezas base crean los elementos de NiceGUI en lugar de heredar de ellos.
  `DateField` contiene un `ui.input` y no es una subclase suya: el tema pone el aspecto
  por defecto en cada clase al arrancar, y NiceGUI copia ese aspecto cuando se define
  una subclase, así que una subclase definida antes al importar `ui/base.py` se quedaría
  sin él. Un test del tema comprueba que `DateField` tiene el aspecto de los demás
  campos.
- La máscara de Quasar actúa en el navegador; quien garantiza la fecha es `parse_date`.
  Los tests de la interfaz escriben directamente el valor (por ejemplo «mañana») y
  prueban que el dominio lo rechaza.
- `NewJobForm` pide «Cliente», «Proyecto» y «Fecha de comienzo». Al pulsar «Crear
  encargo»: interpreta la fecha; si no vale, muestra el error en el `DateField` y no
  crea nada. La fecha también se valida al salir del campo (`blur`), como pide la guía
  (§5, «Validar»): el error aparece sin pulsar el botón, y desaparece al salir con una
  fecha válida o vacía. Si vale, crea el encargo; con `JobNotSavedError`, muestra el `Notice`
  negativo «No se ha podido guardar el encargo. Comprueba que se puede escribir en el
  directorio de datos.», registra la excepción con `logging` y conserva lo escrito. Si
  va bien, oculta el aviso y el error, vacía los campos, notifica «Encargo 20260025
  creado» (`ui.notify`, tipo `positive`) y refresca la lista.
- Estados nuevos de `NewJobForm` en el catálogo: vacío, fecha no válida, no guardado.
- `HomePage` muestra el aviso del modo de demostración con `Notice` `warning`, como pide
  la guía (§5, «Avisos»), en lugar de la etiqueta en rojo actual. Es la consecuencia de
  C-UI-5 al tocar la página para aplicar el tema; el texto no cambia.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Crear un encargo» (`jobs`) | interfaz, recorrido con los tres datos | E1-1.3 |
| CA-2 | «El diseñador ve el número que le corresponde al crearlo» (`jobs`) | interfaz, notificación | E1-1.3 |
| CA-3 | «Se puede crear solo con el cliente» (`jobs`) | interfaz | E1-1.3 |
| CA-4 | «Cliente vacío» (`jobs`) | interfaz | E1-1.3 |
| CA-5 | «Un dato de solo espacios cuenta como vacío» (`jobs`) | dominio (`Job`, `parse_date`) e interfaz | E1-1.1, E1-1.3 |
| CA-6 | «Siguiente encargo» (`calculations`) | dominio, `next_contract_number` | E1-1.1 |
| CA-7 | «Cambio de año» (`calculations`) | dominio, `next_contract_number` | E1-1.1 |
| CA-8 | «El año es el de España» (`calculations`) | integración, `OpenJobs` con reloj fijo | E1-1.1 |
| CA-9 | «Cierre forzado» (`job-storage`) | integración, `SIGKILL` | E1-1.2 |
| CA-10 | «Si no se puede guardar, se avisa» (`jobs`) | interfaz, repositorio que falla | E1-1.3 |
| CA-11 | «Dos pestañas crean encargos» (`job-storage`) | interfaz, dos usuarios | E1-1.1 |
| CA-12 | «Una fecha que no existe…», «Un texto que no es una fecha…», «Corregida la fecha…» (`jobs`) | dominio (`parse_date`) e interfaz | E1-1.1, E1-1.3 |
| CA-13 | «Se acepta una fecha anterior a hoy» (`jobs`) | dominio e interfaz | E1-1.1, E1-1.3 |

## Risks / Trade-offs

- [«05/02/2027» leída como 2 de mayo: error silencioso que movería los plazos del
  contrato] → `parse_date` toma siempre día/mes, y hay tests con 05/02, 13/02 y 29/02 de
  un año no bisiesto; el calendario usa `mask="DD/MM/YYYY"`, con un test de interfaz que
  elige una fecha.
- [La fecha se guarda al crear pero no al guardar un cambio, o al revés] → tests comunes
  del repositorio para `add()` y `save()` con fecha y sin ella, y el test de `SIGKILL`
  con fecha.
- [Un fallo al guardar parece un éxito (AR-5)] → test de interfaz con el repositorio que
  falla y comprobación manual con un directorio sin escritura.
- [Un guardado que falla deja el cambio en el encargo abierto, que comparten todas las
  pestañas: se vería como guardado y el siguiente guardado que funcione lo escribiría sin
  avisar] → la base de datos conserva lo último que se guardó, como pide «Fallo al
  guardar un encargo». Qué pasa con el encargo abierto se decide en E1-3, cuando se
  puedan editar los encargos.
- [Activar el tema cambia algo que los tests no ven] → revisión manual de C-UI-6 sobre
  todos los estados del catálogo.
- [El test del catálogo da falsa tranquilidad: comprueba que se pinta, no que se vea
  bien] → lo cubre la revisión manual de C-UI-6 (ADR-0017).
- [La marca `nicegui_main_file` no funciona con la fixture del proyecto] → plan B de la
  decisión 7.
- [`./components.sh` no arranca desde un clon limpio] → se prueba desde un clon limpio
  al cerrar E1-1.4.

## Migration Plan

- Al arrancar la versión nueva, una base de datos en la versión 1 se copia junto a ella
  (`contractmaker-v1-<momento>.sqlite3`) y pasa a la versión 2; los encargos quedan con
  la fecha de comienzo vacía.
- Volver atrás: la versión anterior no arranca con una base de datos en la versión 2
  (`SchemaTooNewError`); se recupera la copia en la versión 1. Aún no hay encargos
  reales.
