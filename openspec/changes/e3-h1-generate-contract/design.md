# Design

## Context

El motivo está en `proposal.md`. ADR-0023 ya decide con qué se compone el PDF, en qué orden se
escribe todo y que la plantilla va en el código. Lo que hay hoy y condiciona el resto:

- `Job` tiene `status` y `last_pdf_date`, y `mark_pdf_generated()` solo cambia el estado.
  Ningún repositorio guarda la fecha. Todos los métodos que cambian el encargo llaman a
  `_check_unlocked`, que lanza `JobLockedError`; en la interfaz nadie la captura.
- `OpenJobs` da la misma instancia de cada encargo a todas las pestañas. NiceGUI ejecuta las
  páginas y sus eventos en un solo hilo: dos operaciones no se mezclan. Pero si el encargo se
  bloquea en memoria y falla el guardado, queda bloqueado en todas y sin bloquear en disco.
- Los campos de la página guardan al salir de ellos (`blur`). El clic en un botón puede llegar
  antes que esa salida, aunque lo escrito ya ha llegado: por eso existe `has_written_hours`.
- Un dato no válido se queda en su campo y el encargo conserva el anterior. Nadie sabe, fuera
  del campo, que lo que se ve no es lo que tiene el encargo.
- `JobSaver` lo comparten todos los componentes de la página y avisa (`on_save`) cuando algo
  puede haber cambiado.
- NiceGUI ignora los eventos de un elemento que ya se ha borrado (`Client.handle_event`).
- `start.sh` monta `/output`, pero la aplicación no recibe esa ruta.

**Prueba desechable del 22/12/2026**, con el texto real de la plantilla, WeasyPrint 70.0 y la
imagen de test (Debian 13):

- 60 contratos (de 1 a 10 entregables con notas de 140 caracteres, 1, 3 y 6 documentos, cliente
  corto y de 100 letras sin espacios): 6 o 7 páginas, 0,37 s como mucho, con un usuario
  arbitrario, sin títulos solos.
- WeasyPrint trae `break-after: avoid` para `h1` a `h6` en su hoja por defecto. Quitar la regla
  del CSS no provoca el defecto; ponerla en `auto` sí, y la comprobación con `Page.anchors` lo
  detecta. Es lo que ADR-0023 dejó sin comprobar de los títulos de cláusula.
- `Page.anchors` da la caja entera de cada elemento, así que también sirve para los márgenes: sin
  `overflow-wrap`, una palabra de 100 letras llega a 1317 px con el margen en 718, y se detecta.

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E3-H1 tenga su scenario y su test (tabla al final).
- Que el contrato no pueda salir con un dato distinto del que se ve en pantalla.
- Una sola forma de pintar la página en solo lectura: al abrirla, al generar y en otra ventana.

**Non-Goals:**

- La tabla del presupuesto: el apartado «Presupuesto» lleva aquí solo su título y la frase de la
  validez (E3-H2).
- La firma, no generar sin ella y que «Conformidad» no se parta (E3-H3). Aquí el apartado lleva su
  texto y los nombres, con el hueco de la firma. La prueba con el contrato completo que pide
  ADR-0023 le toca a la última de esas dos historias.
- Volver a poner en preparación (E5). El borrado del PDF anterior con otro nombre se escribe aquí,
  porque es un paso de ADR-0023, y se prueba en integración; su recorrido es de E5.
- Avisar a las demás ventanas en el momento de generar: se enteran al intentar un cambio.
- Corregir erratas de la plantilla: el texto va palabra por palabra (CA-7).

## Decisions

### 1. El dominio da el contrato ya calculado

`domain/contract.py`, nuevo, con:

- `Contract`, un `@dataclass(frozen=True)` con todo lo que el PDF necesita del encargo: número,
  cliente, proyecto, `contract_date`, `valid_until`, `start_date`, `total`, `deposit`,
  `final_payment`, `turnaround_days`, `revision_days`, los entregables (descripción y nota) y las
  descripciones de la documentación. Son datos, no textos: el formato lo pone la plantilla con las
  funciones de `domain/formats.py`. Su `file_name` se calcula del número y el cliente.
- `GeneratedPdf(day, file_name)`, inmutable. `Job` pasa a tener `last_pdf: GeneratedPdf | None` en
  lugar de la fecha suelta, porque la fecha y el nombre van siempre juntos; `last_pdf_date` queda
  como propiedad que la lee.
- `ContractObstacle`, inmutable: un motivo (`Enum`) y, si es de un entregable, el entregable.
- `ContractNotReadyError(obstacles)` y `ContractNotSavedError`. La segunda es para el PDF lo que
  `JobNotSavedError` para el encargo (ADR-0018): sin el detalle técnico, que queda encadenado.

`Job` gana:

- `contract_obstacles(contract_date)`: todos los motivos por los que no se puede generar, en el
  orden de la página (cliente, proyecto, fecha, entregables u horas, documentación).
- `contract(contract_date)`: el `Contract`, o `JobLockedError`, o `ContractNotReadyError`.
- `mark_pdf_generated(pdf)` y `undo_pdf_generated(previous)`, que lo deja «en preparación» con el
  último PDF que tenía. Solo la usa `OpenJobs` cuando falla el guardado.
- `is_locked`. Y el constructor rechaza «PDF generado» sin `last_pdf`: ningún encargo guardado
  puede estar así, porque hasta ahora no se generaba ninguno. Ese rechazo entra en T3, con la
  migración: antes, los repositorios no guardan el PDF y no podrían releer un encargo bloqueado.

La validez es `valid_until(contract_date)`, con `VALIDITY_DAYS = 30`, en `domain/calculation.py`,
junto a `contract_date`. El nombre del fichero se recorta por bytes en UTF-8, quitando caracteres
enteros del final del cliente. El mensaje de `JobLockedError` queda en «El encargo 20260031 tiene
el PDF generado y no se puede cambiar.».

- **Alternativa:** que la plantilla reciba el `Job`. La plantilla podría llamar a cualquier método
  suyo, también a los que lo cambian, y habría que tener un encargo para probarla.

### 2. `contract_pdf/`: el único módulo con Jinja2 y WeasyPrint

`ContractPdfRenderer(designer)`, con dos pasos que se prueban por separado: `compose(contract)`
da el HTML, y `render(contract)`, el PDF en `bytes`. La plantilla, el CSS y el logotipo van en el
mismo paquete.

- **Jinja2:** `autoescape=True` y `StrictUndefined`: un dato que falta hace fallar la generación.
- **Recursos:** WeasyPrint solo puede leer los ficheros del paquete; cualquier otra dirección
  falla. Los datos se escapan, así que no debería haber ninguna: es una segunda barrera.
- **CSS:** A4 con márgenes de 2 cm, Liberation Serif y Liberation Sans en los títulos, como el
  contrato actual; `overflow-wrap: anywhere`; `break-after: avoid` en los títulos, escrito aunque
  WeasyPrint lo traiga; el logotipo, a 7,5 cm de ancho y alto automático, arriba a la derecha.
- **Texto fijo:** se saca del `.odt` con un programa, no se teclea. El nombre del diseñador, que
  sale cuatro veces, el email y el IBAN son datos.
- **«Urgencias»:** la cláusula de las condiciones particulares no se escribe hasta E4.
- **Plazos:** una macro da «5 días laborables, que empezarán a contar» o «1 día laborable, que
  empezará a contar».

El logotipo es el fichero que lleva dentro la plantilla (755 × 200 px), copiado sin cambios.

### 3. El texto se compara con la propia plantilla

Un test lee el texto del `.odt` y el del HTML compuesto y los compara, quitados los datos, la
cláusula «Urgencias» y la concordancia de los plazos. También compara el logotipo, byte a byte, con
el que lleva dentro el `.odt`. Para eso, `.dockerignore` deja pasar solo ese `.odt` y la etapa
`test` del `Dockerfile` lo copia; no llega a la imagen de producción.

- **Alternativa:** una copia del texto en los tests. Una errata al copiar estaría en los dos lados.

### 4. Maquetación: qué comprueba el test y qué no

El test pone un `id` a cada título, párrafo y elemento de lista del HTML compuesto, y envuelve en un
`span` con `id` cada dato largo (cliente, proyecto y nota): la caja de un bloque no crece con una
palabra que no cabe, y la del `span` sí. Con `Page.anchors` (API pública), comprueba con 1 y con 10 entregables (C-CON-3), y con una franja de altura creciente
delante, que mueve los saltos de página, que:

- cada título está en la página en la que empieza lo que le sigue;
- ninguna caja pasa de los márgenes.

Dos controles demuestran que el test puede fallar: con `break-after: auto` detecta títulos solos, y
sin `overflow-wrap`, texto fuera. La medida de RNF-4 sigue siendo la revisión visual.

### 5. Migración 6: dos columnas en `jobs`

`last_pdf_date TEXT`, en ISO (ADR-0019), y `last_pdf_file_name TEXT`, las dos `NULL` sin PDF. Van en
la fila del encargo, así que se guardan en la misma transacción que el estado (ADR-0016). Un
`CHECK` obliga a que las dos estén vacías o llenas a la vez.

### 6. `OpenJobs.generate_contract(job)`

Devuelve el nombre del fichero y sigue el orden de ADR-0023:

1. pide el `Contract` al encargo con la fecha de España del reloj;
2. compone el PDF en memoria;
3. `ContractFolder.save` lo escribe en `.contrato-<número>.tmp`, en el directorio de salida, lo
   lleva a disco (`fsync`), sustituye el definitivo con `os.replace` y borra el anterior si tenía
   otro nombre;
4. marca el encargo y lo guarda. Si el guardado falla, con el error que sea, deshace la marca y
   relanza el error: las demás pestañas comparten esa instancia.

`OpenJobs` recibe en el constructor dos roles nuevos: cómo componer el PDF
(`Callable[[Contract], bytes]`) y dónde dejarlo (un `Protocol`, `ContractStore`).
`ContractFolder`, en `contractmaker/contract_folder.py`, es su implementación. `main.py` los crea
con los datos del diseñador y `CONTRACTMAKER_OUTPUT_DIR`; sin esa variable usa un directorio
temporal y lo avisa por la salida de errores, como con los datos.

El fichero temporal se crea con los permisos normales del usuario, no con los de `tempfile`, que
solo dejan leer a su dueño. Tiene un nombre fijo por encargo, así que uno que quede de un cierre a
mitad se sobrescribe. Un `OSError` en cualquier paso de la carpeta es `ContractNotSavedError`.

Todo ocurre sin ceder el hilo: con 0,37 s por contrato no hace falta, y así ninguna otra pestaña
puede cambiar el encargo mientras se genera.

- **Alternativa:** componer en otro hilo (`run.cpu_bound`). Obligaría a comprobar otra vez el
  encargo al volver. Si algún contrato pasara de 2 s, se revisa.
- **Alternativa:** una clase aparte para generar. C-APP-1 dice que la interfaz solo cambia encargos
  a través de `OpenJobs`.

### 7. La página sabe qué campos tienen algo sin tomar

`PageFields` (`ui/page_fields.py`) es el registro de los campos de una página, y lo lleva
`JobSaver`, que ya comparten todos los componentes. Cada campo (los de `saved_field`, la fecha y las
horas) se registra con tres cosas: si tiene algo escrito que el encargo no ha tomado, cómo tomarlo,
que es lo mismo que hace al salir de él, y qué decir si no es válido.

Al pulsar «Generar contrato»:

1. se toman los campos con algo pendiente, como si se saliera de ellos;
2. si alguno sigue pendiente, es que no es válido, y no se genera;
3. si no, se genera.

Así da igual en qué orden lleguen el clic y la salida del campo, que es la nota de riesgo de T5. Si
la salida llega después, su campo ya no existe y NiceGUI la ignora. Un campo borrado con su fila
deja de contar.

Otra ventana puede haber cambiado el encargo sin que esta lo muestre (ADR-0016). `OpenJobs` cuenta
los cambios de cada encargo, se guarden o no, y el `JobSaver` de cada página recuerda los que ha
visto: los suyos no la dejan atrasada. Al pulsar «Generar contrato», después de tomar lo pendiente,
si la página está atrasada no se genera: se vuelve a pintar (decisión 9) y se avisa. Si algo de lo
pendiente no vale, no se repinta, porque se perdería lo escrito: se avisa de que no se puede generar.

- **Alternativa:** comparar lo pintado en cada campo, casilla y fila con el encargo. Habría que
  registrar también lo que no se escribe, y un olvido pasaría sin notarse.

- **Alternativa:** que el botón no quite el foco o espere un momento. Depende del navegador y no
  resuelve los datos no válidos (CA-15).

### 8. `ContractGeneration`: el botón y sus avisos

Un componente en `ui/contract_generation.py`, al final de la página, detrás de los plazos: es donde
acaba el recorrido. Lleva «Generar contrato», el único botón principal de la página, y encima su
aviso, junto a lo que se acaba de pulsar.

- **No se ha podido guardar:** los dos textos de la spec, en `negative`, hasta el siguiente intento.
- **Cambiado en otra ventana:** el texto de la spec, en `negative`, hasta el siguiente intento.
- **No se puede generar:** en `negative`, una frase por motivo: «No se puede generar el contrato.
  Falta el proyecto. Faltan las horas del entregable 2, «Perspectiva peatonal interior» («Vista de
  zona de baño»). Corrige la fecha de comienzo.». El lugar en la lista distingue dos entregables
  iguales y sin nota. Una vez mostrado, se pone al día con `JobSaver.on_save` y desaparece cuando no
  queda ningún motivo. No sale antes del primer intento.
  El lugar es el del encargo, no el de las filas pintadas. En una página atrasada que no se repinta
  porque tiene un dato no válido, puede no coincidir con lo que se ve, y un entregable quitado en
  otra ventana se nombra sin número. Se acepta como límite: hacen falta a la vez dos ventanas, un
  dato no válido y entregables que el nombre no distinga, no sale ningún contrato erróneo y el
  campo sigue marcado.
- **Un dato no válido no se nombra además como dato que falta:** cada campo dice a qué motivos
  sustituye (la fecha, a que falte o sea anterior; las horas, a que su entregable no tenga).
- **Hecho:** la notificación de la guía, «PDF generado: 20260031 - Interiorismos García.pdf».

`Notice` gana `set_text`, porque el texto cambia mientras se ve. En T5, un encargo incompleto da un
aviso sin detalle; T6 le pone los motivos.

### 9. Solo lectura: la página se vuelve a pintar

`JobPage` pinta su contenido en un método, según `job.is_locked`. Al abrir un encargo bloqueado, al
generar y cuando otra ventana descubre el bloqueo, hace lo mismo: se vacía y se pinta otra vez. No
hay una segunda forma de poner en solo lectura unos campos ya dibujados.

- **Campos:** `readonly`, sin guardar nada al salir. `DateField` y `HoursField` ganan el estado
  «solo lectura»; la fecha, sin calendario.
- **Casillas:** `q-checkbox` no tiene `readonly`, solo `disable`, que baja el contraste y la guía
  descarta. Siguen todas, marcadas o no, sin foco y sin responder al ratón, con una clase del tema.
- **Lo que no se pinta:** los desplegables, «Añadir», «Quitar» y «Generar contrato».
- **Aviso:** `Notice` en `warning` debajo de la cabecera, que sigue a la vista al desplazarse, como
  el de `JobSaver`: en otra ventana, el intento puede ser al final de una página larga.

Para la otra ventana, cada manejador que cambia el encargo va dentro de `saver.unless_locked()`, un
gestor de contexto que captura `JobLockedError` y avisa a la página para que se vuelva a pintar. Lo
que se había escrito se pierde, y se ven los datos con los que salió el contrato.

- **Alternativa:** avisar a todas las ventanas al generar. Hay que llevar la cuenta de las páginas
  abiertas, y no evita tratar un cambio que ya estaba en camino.
- **Alternativa:** mostrar la documentación pedida como texto, sin casillas. Es más limpio, pero la
  guía y la nota pendiente de E1-H5 dicen casillas en solo lectura.

### 10. Catálogo de estados

- `ContractGeneration`: «lista para generar», «falta algo», «no se ha podido guardar», «cambiado en
  otra ventana».
- `JobPage`: «con PDF generado». `DateField`, `HoursField`, `JobDataForm`, `DeliverableList`,
  `DeliverableEstimate` y `RequiredDocumentList`: «solo lectura».

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- Las 2, 3, 4 y 6 aplican ADR-0023. `ContractNotSavedError` aplica la regla de ADR-0018 a otro
  fichero, y la 5, ADR-0016 y ADR-0019.
- Las 1, 6 y 7 son código interno y se deshacen sin tocar datos guardados.
- WeasyPrint ya está decidida. No hay otras dependencias: el texto y la maquetación se prueban sin
  una librería que lea PDF.
- Las 7, 8 y 9 son patrones de interfaz que seguirán E4, E5 y E6: el aviso de lo que impide
  generar, tomar lo pendiente antes de una acción de toda la página, y las casillas en solo lectura.
  Van a la guía de interfaz con la aprobación del usuario (tareas 5.3, 6.3 y 7.4).
- Ninguna decisión pide un ADR.

### Criterios, scenarios y tests

Todos los scenarios son de `contracts`, salvo donde se dice otra cosa.

| Criterio | Scenario | Test | Cierra |
|---|---|---|---|
| CA-1 | «El contrato lleva los datos del encargo» | interfaz; integración; dominio | T5 |
| CA-2 | «Los datos del diseñador salen de su fichero» | interfaz, con otro fichero; integración | T5 |
| CA-3 | «Los entregables salen con su descripción completa y su nota, en su orden» | interfaz; integración | T5 |
| CA-4 | «Sale solo la documentación elegida, en el orden del catálogo» | interfaz; integración | T5 |
| CA-5 | «La validez es de 30 días desde la fecha del contrato» | interfaz; dominio | T5 |
| CA-6 | «La fecha del contrato es la de España» | interfaz, con el reloj fijado; dominio | T5 |
| CA-7 | «El texto fijo es el de la plantilla y no se puede cambiar» | integración, con el `.odt`; interfaz | T5 |
| CA-8 | «Un plazo de un solo día se escribe en singular» | interfaz; integración | T5 |
| CA-9 | «El contrato no tiene defectos de maquetación» | integración; revisión visual | T5 |
| CA-10 | «El PDF queda en el directorio de salida, con el número y el cliente» | interfaz; integración | T5 |
| CA-11 | «Caracteres que no valen en un nombre de fichero» y «Un cliente demasiado largo se recorta…» | interfaz; dominio | T5 |
| CA-12 | «Si no se puede guardar el PDF, se avisa» | interfaz; integración | T5 |
| CA-13 | «A un encargo incompleto no se le genera el contrato…» | interfaz; dominio | T6 |
| CA-14 | Los dos de «El comienzo no es anterior a la fecha del contrato» | interfaz; dominio | T6 |
| CA-15 | «Con una fecha no válida…» y «Con unas horas no válidas en pantalla no se genera» | interfaz | T6 |
| — | «Con el encargo cambiado en otra ventana no se genera» | interfaz | T5 |
| CA-16 | «El encargo queda con «PDF generado» y la fecha del PDF» (`jobs`) | interfaz, con otro repositorio; integración, con `SIGKILL` | T7 |
| CA-17 | «Un encargo con «PDF generado» se puede leer, pero no cambiar» (`jobs`) | interfaz; navegador real | T7 |
| CA-18 | Los tres de «Otra ventana no cambia un encargo con «PDF generado»» (`jobs`) | interfaz; integración | T7 |
| CA-19 | «El contrato lleva el logotipo» | integración; revisión visual | T5 |

Los tests de interfaz de T5 generan con la página y comprueban el fichero y el `Contract` que llega
al que compone el PDF, y con él, el texto del HTML. El recorrido a mano abre los PDF de verdad.

## Risks / Trade-offs

- [El contrato sale con las horas anteriores si el clic llega antes que la salida del campo] →
  Decisión 7, con un test en `tests/ui` que no manda la salida y otro en `tests/browser` que escribe
  y pulsa.
- [El encargo queda bloqueado en memoria y no en disco] → Decisión 6, con un test que hace fallar
  cada paso y mira el encargo desde otra pestaña y con un repositorio nuevo.
- [Si falla el guardado, o se corta la herramienta entre los pasos 3 y 4, queda en el directorio de
  salida un PDF de un encargo que sigue en preparación] → Aceptado en ADR-0023: se arregla
  generándolo otra vez.
- [Una errata en el texto fijo no hace fallar nada] → Decisión 3.
- [El nombre, el email o el IBAN del diseñador se quedan escritos en la plantilla] → Test con otros
  datos que busca los tres anteriores en todo el texto.
- [Un campo o un botón olvidado en solo lectura] → Un test recorre todos los elementos de la página
  bloqueada que admiten un cambio, y no una lista escrita a mano.
- [Un manejador sin `unless_locked` deja la segunda ventana sin aviso] → Un test por cada tipo de
  cambio desde una ventana pintada antes del bloqueo.
- [Entre esta historia y E3-H2 y E3-H3, el contrato sale sin la tabla del presupuesto y sin firma] →
  Es una versión intermedia: el diseñador no la usa para enviar ofertas hasta terminar E3.
- [Un carácter que las fuentes Liberation no tienen (chino, emoji) sale en blanco, sin aviso] →
  Aceptado: no se añade una fuente de respaldo, que agranda la imagen, ni se impide generar. La spec
  lo recoge como límite.
- [Las librerías de Debian no tienen la versión fijada] → Aceptado en ADR-0023; los tests de
  maquetación corren en cada cambio.

## Migration Plan

Al arrancar, la migración 6 añade las dos columnas después de copiar la base de datos, como las
anteriores. Para volver a la versión anterior se recupera esa copia. `start.sh` reconstruye la
imagen con las librerías nuevas: el primer arranque tarda más.
