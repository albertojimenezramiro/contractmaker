# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` (`domain/job.py`) tiene número, cliente, proyecto, fecha de comienzo y estado,
  con atributos de solo lectura. No tiene entregables: llegan en E1-H4, y sus horas e
  importes, en E2.
- `domain/calculation.py` es el único sitio que redondea (ADR-0012); `domain/formats.py`
  escribe e interpreta fechas «dd/mm/aaaa». La guía (§4, «Formatos») dice que convertir
  importes en texto también va en el dominio, porque lo necesita el PDF.
- `JobList` (`ui/job_list.py`) es un solo `ui.table` con las filas como datos y tres
  columnas. `HomePage` llama a `refresh()` al crear un encargo. NiceGUI 4.1 no pagina
  la tabla si no se le pide (`rowsPerPage: 0`).
- `OpenJobs.list_jobs()` vuelve a leer el repositorio en cada llamada, así que una
  pestaña que recarga ve lo que creó otra (CA-7 ya se cumple). El orden descendente lo da
  el repositorio, con sus tests (CA-2 ya se cumple).
- La guía de interfaz reserva `EmptyState` y `StatusBadge` para E1-H2, y en esta historia
  se adelanta `Amount`. Pide cabecera fija, `wrap-cells`, importes a la derecha con
  `tabular-nums`, «sin generar» en `text-muted` y ningún color fuera de `theme.py`
  (C-UI-4).
- RNF-6 se midió en I0 con tres columnas: unos 415 ms con 500 encargos
  (`docs/prd/mediciones-rnf.md`).

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E1-H2 tenga su scenario y su test (tabla al final).
- Que las piezas base se usen igual dentro y fuera de la tabla, sin dos versiones que
  puedan separarse.

**Non-Goals:**

- Abrir un encargo desde su fila (E1-H3): la fila todavía no es un enlace.
- Guardar la fecha del último PDF (E3, «Pendiente de E1-H2» en su README).
- El total con entregables, IVA y recargo (E2): `job_total` tiene ya su sitio y su firma,
  pero sin entregables no hay nada que sumar.

## Decisions

### 1. El importe total, en `calculation.py`

`job_total(job: Job) -> Decimal` en `domain/calculation.py`: hoy devuelve
`round_to_cent(Decimal(0))`, es decir, `Decimal("0.00")`. Cuando E2 añada los
entregables, sumará sus importes, el recargo y el IVA aquí mismo. La interfaz lo llama
al montar cada fila, como dice ADR-0014: no se guarda.

- **Alternativa:** una propiedad `Job.total`. Pondría la regla en el encargo, y ADR-0012
  la quiere en el módulo de cálculo; y `calculation.py` ya importa del dominio sin ciclos.
- **Alternativa:** que la interfaz escriba «0,00 €» sin preguntar al dominio. Sería
  rápido, pero E2 tendría que buscar ese texto para cambiarlo, y CA-1 pasaría sin probar
  el camino real.

### 2. Escribir importes en `formats.py`

`format_amount(value: Decimal) -> str` en `domain/formats.py`: «1.234,56 €», con el punto
de los miles, la coma decimal, dos decimales y « €» detrás. No redondea: recibe importes
ya redondeados por `calculation.py` y, si le llega uno con más de dos decimales, lo
rechaza con `ValueError` en vez de ocultarlo. Se construye con `f"{value:,.2f}"` e
intercambiando los separadores, sin `locale`, que depende del sistema donde corre.

### 3. La fecha del último PDF, solo en el dominio

`Job` recibe en el constructor `last_pdf_date: date | None = None` y la expone como
propiedad de solo lectura, sin setter: quien la fija es la generación del PDF (E3). Los
dos repositorios la descartan: SQLite porque no tiene columna, y el de memoria porque
`_copy` no la copia. Así los dos se portan igual (C-DAT-2) y un test común lo fija.

- El nombre en código es `last_pdf_date`. El glosario no tenía el término «fecha del
  último PDF»: se añade con esa traducción, aprobada por el usuario (P-6).
- **Alternativa:** guardarla ya con una migración. Descartada en la descomposición de la
  historia: no hay ningún PDF hasta E3.

### 4. Las piezas dentro de la tabla: datos ya escritos y plantillas de celda

La lista sigue siendo un solo `ui.table` (guía, «Tablas»; H-6, RNF-6). En una celda no
cabe un componente de Python, así que cada fila lleva sus datos **ya escritos como
texto** por el dominio (número, cliente, proyecto, «0,00 €», «16/12/2026» o «sin
generar», «en preparación») y el aspecto lo ponen las columnas y las plantillas de celda
(*slots* `body-cell-<columna>` de Quasar):

- **`Amount`** (en `ui/base.py`): una etiqueta con `format_amount(value)`, alineada a la
  derecha, con `tabular-nums` y `whitespace-nowrap`, y en negrita si se pide. Las clases
  están en una constante, `AMOUNT_CLASSES`, que usa también la columna del importe de la
  tabla (`align: right`, `classes`). No hace falta plantilla.
- **`StatusBadge`** (en `ui/base.py`): un `q-badge` con el texto del estado y su color.
  El color de cada estado está en un solo diccionario, `STATUS_COLORS`, y el módulo da
  también la plantilla de celda que usa `JobList`, generada a partir de ese diccionario.
  Así la pieza suelta (la página del encargo, en E1-H3) y la celda no pueden separarse.
  Colores, aprobados por el usuario: «en preparación» en `primary` y «PDF generado» en
  `positive`, siempre con su texto (el color no es la única señal). Se añaden a la guía.
- **«sin generar»**: una plantilla de celda en la columna del último PDF que añade
  `text-muted` cuando el encargo no tiene fecha.
- **`EmptyState`** (en `ui/base.py`): una etiqueta en `text-muted` con el texto de lo que
  falta, en el sitio del contenido. No va en la tabla: `JobList` contiene el
  `EmptyState` y la tabla, y `refresh()` enseña uno u otro.

Montar las filas es una función pura, `job_row(job) -> dict[str, str | int]`, en
`ui/job_list.py`: así la fecha real del último PDF («16/12/2026»), que todavía no puede
llegar a la pantalla desde el repositorio, se prueba al menos en la fila.

- **Alternativa:** un componente por fila con las piezas de Python. Lo prohíbe la guía y
  multiplica los elementos con 500 encargos (RNF-6).
- **Alternativa:** dos versiones de cada pieza escritas a mano, una en Python y otra en
  plantilla. Se separarían con el tiempo; por eso la plantilla se genera desde la pieza.

### 5. Columnas, textos largos y cabecera fija

Columnas, por orden (el título «Último PDF», aprobado por el usuario): «Número», «Cliente», «Proyecto», «Importe total», «Último PDF» y
«Estado». La tabla lleva `wrap-cells`, así que un proyecto de 150 caracteres se parte en
varias líneas (CA-8, C-UI-3). La cabecera fija necesita una altura máxima de la tabla y
una regla de CSS con el fondo de la cabecera; como lleva un color, va en `theme.py`
(`apply_theme()` la añade para toda la aplicación) con una clase, `sticky-header`, que
`JobList` usa sin escribir colores.

### 6. Catálogo de estados

- `EmptyState`: texto corto, texto largo.
- `StatusBadge`: en preparación, PDF generado.
- `Amount`: cero, con miles, negrita.
- `JobList`: sin encargos; con encargos (los seis datos, uno con «PDF generado» y otro
  sin cliente ni proyecto); nombre largo (un proyecto de 150 caracteres).

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Cada encargo muestra sus seis datos sin abrirlo» (`jobs`) | dominio (`job_total`, `format_amount`, `last_pdf_date`) e interfaz | E1-H2.T1, E1-H2.T2 |
| CA-2 | «Tres encargos» (`jobs`) | interfaz, con 20270033 | E1-H2.T2 |
| CA-3 | «Sin encargos, la lista lo indica y ofrece crear uno» (`jobs`) | interfaz | E1-H2.T2 |
| CA-4 | «Al crear el primer encargo, la lista deja de estar vacía» (`jobs`) | interfaz | E1-H2.T2 |
| CA-5 | «La lista tiene los 500 encargos en 2 segundos o menos» (`jobs`) | interfaz, 500 filas con sus seis datos; el tiempo, con la medición a mano | E1-H2.T2 |
| CA-6 | «Un dato vacío se ve en blanco» (`jobs`) | interfaz | E1-H2.T2 |
| CA-7 | «Un encargo creado en otra pestaña aparece al volver a cargar la lista» (`jobs`) | interfaz, dos usuarios | E1-H2.T2 |
| CA-8 | «Los nombres largos se ven enteros» (`jobs`) | interfaz (el texto entero y `wrap-cells`); a la vista, C-UI-3 | E1-H2.T2 |

## Risks / Trade-offs

- [Las plantillas de celda cuestan al pintar 500 filas] → Medir RNF-6 en cuanto la tabla
  tenga sus seis columnas. Si pasa de 2 segundos, se activa el desplazamiento virtual de
  Quasar, como prevé la guía.
- [La plantilla de `StatusBadge` es texto de Vue que los tests de `user` no ejecutan: un
  error en ella no se vería en los tests] → El test de la pieza comprueba la plantilla
  generada (cada estado con su color), y C-UI-6 la revisa a la vista en el catálogo.
- [La fecha del último PDF real no llega a la pantalla hasta E3] → Se prueba en
  `job_row`. La nota de E3 recuerda guardarla y comprobarla en la lista.
- [Seis columnas a 1366 × 768 con textos largos] → `wrap-cells` y el estado «nombre
  largo» del catálogo, revisado en C-UI-3.
- [La cabecera fija exige una altura máxima: con pocos encargos podría quedar un hueco]
  → La altura es máxima, no fija.
