# Guía de interfaz

Actualizado: 25/12/2026.

Cómo se ven y se comportan las pantallas de *ContractMaker*: el tema, el catálogo de
componentes, los patrones, el tono y cómo se prueba. Se aplica a `contractmaker/ui/` y la
leen quien implementa y quien revisa. Lo que hace el producto lo dice el
[PRD](prd/prd.md), y lo que significa cada término, el [glosario](glossary.md); si esta
guía choca con alguno de los dos, mandan ellos y la guía se corrige.

## 1. Principios

- **Se entiende sin instrucciones** (RNF-2): cada pantalla dice qué es y qué se puede
  hacer en ella, con las palabras del glosario.
- **Rápida de usar** (RNF-1): se escribe con el teclado sin pasar por diálogos; una sola
  acción principal por pantalla.
- **Nada se pierde** (RNF-7): no hay botón «Guardar»; cada cambio se guarda al salir del
  campo o al elegir. Un fallo nunca parece un éxito.
- **Cabe en un portátil** (RNF-9): a 1366 × 768, sin desplazamiento horizontal.
- **En castellano y con formatos españoles** (RNF-10): «1.234,56 €» y «dd/mm/aaaa».

## 2. Pantallas y navegación

| Ruta | Pantalla | Qué tiene |
|---|---|---|
| `/` | Encargos | El formulario para crear un encargo y la lista de encargos |
| `/encargo/{número}` | Encargo | Sus datos, entregables, documentación, desglose y totales, y la acción de generar el PDF |

- Un encargo se abre pulsando su fila en la lista. Su número es además un enlace, para
  abrirlo con el teclado o en otra pestaña.
- Desde el encargo se vuelve con «← Encargos», arriba, o con el botón Atrás del
  navegador.
- Un número que no existe muestra «No existe el encargo 20269999.» y el enlace a la
  lista.
- Una dirección que no existe muestra «Esta página no existe.», y una página que falla,
  «No se ha podido mostrar la página», las dos con «← Encargos» (`ErrorPage`).
- No hay menú ni barra lateral.

## 3. Tema

Todo el aspecto se fija en `contractmaker/ui/theme.py` (E1-1.4). Las páginas y los
componentes solo usan los nombres de esta sección.

### Colores

Dos capas. La **paleta** son los valores en hexadecimal, cada uno escrito una sola vez en
`theme.py` con un nombre descriptivo. La capa **semántica** son los nombres de color de
Quasar, fijados con `app.colors()`, y es la única que se usa fuera de `theme.py`:

| Nombre | Para qué | Valor | Contraste con el blanco |
|---|---|---|---|
| `primary` | La acción principal, los enlaces y el foco | #1f5f8b, azul acero oscuro | 6,84 |
| `negative` | Errores: un dato no válido, no se ha podido guardar | #b3261e, rojo ladrillo | 6,54 |
| `warning` | Avisos que no son errores: modo de demostración, PDF generado | #8a5a00, ocre oscuro | 5,93 |
| `positive` | Confirmaciones: PDF generado | #2e7d32, verde oscuro | 5,13 |
| `muted` | Texto secundario: subtítulos, «sin generar», ayudas | #5f6b76, gris pizarra | 5,45 |

- Todos superan el 4,5:1 de contraste con el blanco, el mínimo para texto normal.
- No se usan `secondary`, `accent` ni `info`.
- El color nunca es la única señal: un estado o un error siempre llevan texto.
- Fuera de `theme.py` no hay colores literales (`#…`, `rgb(…)`) ni clases de color de
  Tailwind (`text-red-500`, `bg-gray-200`). Se escribe `text-negative`, `bg-primary`… Lo
  comprueba un test (C-UI-4).

### Tipografía

Roboto, la que trae NiceGUI en su propio paquete, sin descargarla de internet. Cuatro
usos:

| Uso | Clase | Tamaño aprox. |
|---|---|---|
| Título de página | `text-h5` | 24 px |
| Título de sección | `text-h6` | 20 px |
| Texto normal, campos y tablas | ninguna | 14 px |
| Texto secundario | `text-muted` | 14 px |

Los importes y las horas van alineados a la derecha y con cifras del mismo ancho
(`tabular-nums`). El total del encargo va en negrita.

### Espacios

Tres huecos de la escala de Tailwind:

- `gap-2` (8 px): dentro de un grupo, como un campo y su botón o dos botones.
- `gap-4` (16 px): entre grupos de una sección, y como margen de la página.
- `gap-8` (32 px): entre secciones.

### Aspecto por defecto

`theme.py` fija con `default_props()` el aspecto de los elementos de NiceGUI, para no
repetirlo en cada uso:

- Campos (`ui.input`, `ui.number`, `ui.select`…): `outlined dense`.
- Botones: `no-caps unelevated`.
- Tablas: `flat bordered dense`.

## 4. Catálogo de componentes

### Niveles

| Nivel | Dónde | Qué es | Quién decide crear uno |
|---|---|---|---|
| Piezas base | `ui/base.py` | Piezas genéricas, sin conocimiento del encargo | El usuario. Si falta una, quien implementa lo dice y para |
| Componentes del dominio | `ui/*.py` | Piezas del encargo, hechas con piezas base | El ticket que lo necesita |
| Páginas | `ui/*_page.py` | Componen componentes y tienen una ruta | El ticket que la necesita |

- Los componentes y las páginas solo escriben clases de disposición (`row`, `column`,
  `gap-*`, `w-*`, `items-*`, `grid`, `grid-cols-*`, `col-span-*`, `contents`) y las de
  tipografía de la sección 3.
- Cada componente lista sus estados con nombre en su docstring, y esos estados están en
  el catálogo de estados (sección 7).

### Piezas base

Cada una se escribe en el primer ticket que la usa; hasta entonces, aquí solo se reserva
su nombre y su comportamiento.

| Pieza | Para qué | Estados | Primera vez |
|---|---|---|---|
| `DateField` | Fecha «dd/mm/aaaa», escrita con máscara o elegida en un calendario | vacía, con fecha, no válida, solo lectura | E1-1.3 |
| `Notice` | Aviso en pantalla con tono `negative`, `warning` o `positive` y su texto; puede llevar un botón principal; una palabra que no cabe se parte | uno por tono, texto largo, con botón | E1-1.3 |
| `EmptyState` | Qué falta y dónde se pone, en el sitio del contenido | texto corto, texto largo | E1-H2 |
| `StatusBadge` | Estado del encargo, siempre con su texto | en preparación, PDF generado | E1-H2 |
| `PageHeader` | Título de la página y «← Encargos» | con y sin enlace de vuelta | E1-H3 |
| `ConfirmDialog` | Pregunta de confirmación con dos botones | abierto | E2-H1 |
| `HoursField` | Horas con coma decimal y hasta 2 decimales | vacías, con horas, no válidas, solo lectura | E2-H1 |
| `RateField` | Tarifa con coma decimal y hasta 2 decimales, en €/h | con tarifa, no válida, solo lectura | E6-H1 |
| `DaysField` | Número de días laborables, con teclado numérico | vacío, con días, no válido, solo lectura | E4-H3 |
| `Amount` | Importe «1.234,56 €», alineado a la derecha | cero, con miles, negrita | E1-H2 |

`StatusBadge` pinta «en preparación» en `primary` y «PDF generado» en `positive`, siempre
con su texto.

### Componentes del dominio que ya existen

| Componente | Fichero | Estados |
|---|---|---|
| `HomePage` | `ui/home_page.py` | normal, modo de demostración |
| `NewJobForm` | `ui/new_job_form.py` | vacío, fecha no válida, no guardado |
| `JobList` | `ui/job_list.py` | sin encargos, con encargos, nombre largo |
| `JobPage` | `ui/job_page.py` | con datos, sin datos, encargo que no existe, con PDF generado |
| `JobSaver` | `ui/job_saver.py` | no guardado |
| `JobDataForm` | `ui/job_data_form.py` | con datos, vacío, fecha no válida, solo lectura |
| `DeliverableList` | `ui/deliverable_list.py` | sin entregables, con entregables, solo lectura |
| `DeliverableEstimate` | `ui/estimate.py` | con horas, sin horas, sin órdenes, solo lectura |
| `EstimateLineRow` | `ui/estimate.py` | los de las filas de `DeliverableEstimate` |
| `WorkOrderPicker` | `ui/estimate.py` | sin elegir, orden elegida |
| `DeliverablePicker` | `ui/deliverable_picker.py` | sin elegir, tipo elegido |
| `RequiredDocumentList` | `ui/required_document_list.py` | sin documentación, con documentación, documento que ya no está en el catálogo, solo lectura |
| `RushMark` | `ui/rush_mark.py` | sin marcar, marcado, solo lectura |
| `JobAmounts` | `ui/job_amounts.py` | sin horas, con importes, urgente, urgente sin horas |
| `JobDeadlines` | `ui/job_deadlines.py` | sin horas, con horas, urgente |
| `AgreedDaysField` | `ui/agreed_days.py` | sin plazo acordado, con plazo acordado, no válido, solo lectura; los cuatro, con el de realización y con el de cambios |
| `ContractGeneration` | `ui/contract_generation.py` | lista para generar, falta algo, falta la firma, no se ha podido guardar, cambiado en otra ventana |
| `ErrorPage` | `ui/error_page.py` | dirección que no existe, página que falla |
| `PdfGeneratedNotice` | `ui/pdf_generated_notice.py` | con PDF generado, no se ha podido guardar |

### Botones

`ui.button` con el aspecto por defecto; no es una pieza propia. Hay dos clases:

- **Principal:** relleno de `primary`. Hay uno por pantalla.
- **Secundario:** con la prop `flat`.

### Formatos

Convertir importes, horas y fechas en texto, y al revés, no es un componente: también lo
necesita el PDF. Va en el dominio, junto a la interpretación de «dd/mm/aaaa» (E1-1.1), y
la interfaz lo llama.

## 5. Patrones

### Formularios

- **Crear un encargo.** El formulario de la lista pide cliente, proyecto y fecha de
  comienzo, con el botón principal «Crear encargo». Ningún dato es obligatorio. Al
  crearlo se abre su página, donde el diseñador ve su número sin buscarlo.
- **Editar.** No hay botón «Guardar»: un campo se guarda al salir de él (`blur`), y una
  lista o una casilla, al elegir. Si va bien, no se dice nada.
  - Solo se guarda lo que se ha cambiado en esa página: salir de un campo sin tocarlo no
    guarda nada, así que una pestaña con un dato antiguo no deshace lo que se cambió en
    otra.
  - Si no se puede guardar, sale un aviso en pantalla `negative`, el campo conserva lo
    escrito y se reintenta al salir de cualquier campo. El aviso es uno por página, va
    debajo de la cabecera y sigue a la vista al desplazarse. Se queda hasta que un
    guardado vaya bien, venga de la parte de la página que venga.
  - Lo que la página calcula de todo el encargo, como sus importes, se pone al día cuando
    la página guarda, vaya bien o mal el guardado, y al salir de un campo sin cambiarlo.
    Cambia solo el texto, sin volver a pintar el bloque. El componente se apunta con
    `JobSaver.on_save`.
  - Elegir un día en el calendario no hace salir del campo de la fecha, así que la fecha se
    comprueba y se guarda al elegirla.
  - A la lista se vuelve desde el servidor: «← Encargos» conserva su enlace, pero un
    clic normal avisa al servidor, que navega; así la lista se pinta después de guardar
    lo último escrito. Con Ctrl, Mayús o Comando actúa el navegador.
- **Tarifa de una orden.** Cada fila la tiene en un campo, con dos decimales. Es del encargo, no del
  entregable: al salir del campo cambia en todas las filas de esa orden. Vacía no vale.
- **Añadir desde el catálogo.** Un desplegable con los tipos, en el orden del catálogo, y
  el botón secundario que añade el elegido, deshabilitado hasta que se elige uno. La
  descripción completa del tipo elegido se ve debajo, antes de añadirlo. Elegir no añade
  nada: aquí guarda el botón, no la lista. Después de añadir, el tipo se queda elegido,
  para repetirlo con otra pulsación. Va debajo de la lista a la que añade.
- Cuando el catálogo está agrupado en categorías, como las órdenes de trabajo, cada
  categoría es una cabecera dentro del desplegable, seguida de sus elementos, cada uno con
  su código, su descripción y su tarifa. Las cabeceras y lo que ya está puesto no se pueden
  elegir. Como lo añadido no se puede repetir, después de añadir la elección se vacía y el
  foco vuelve al desplegable.
- **Elegir con casillas.** Para un conjunto corto del catálogo en el que cada elemento va
  una sola vez, como la documentación requerida: una casilla por elemento, en el orden del
  catálogo, con su texto entero como etiqueta. Marcar lo añade y desmarcar lo quita, y se
  guarda al momento, sin botón. Lo que el encargo tiene y ya no está en el catálogo sale
  marcado en su posición y desaparece al desmarcarlo. Si no hay nada marcado, lo dice un
  `EmptyState` encima de las casillas. Las casillas no se repintan al marcar, para que el
  teclado no pierda su sitio.
- **Marcar un sí o no.** Un dato del encargo que es sí o no, como la urgencia, es una sola casilla con el
  término del glosario como etiqueta. Se guarda al momento, sin botón, y se pone al día con lo que se cambie en
  otra ventana cuando la página guarda. «Urgente» va justo encima de los importes del encargo, para que se vea
  al lado lo que cambia.
- Una línea que solo existe a veces, como el recargo por urgencia, se pinta siempre y se oculta, sin repintar
  el bloque. Lo que decide es el dato, no el importe: un recargo de 0,00 € se ve.
- **Sustituir un valor calculado.** La fila del valor calculado sigue mostrando, solo para leer, el que
  cuenta. Debajo, un campo aparte para el valor a mano: vacío significa el calculado, nunca se rellena con
  él, y borrarlo vuelve al calculado. Se guarda al salir. Cuando no se admite un valor a mano, como en un
  encargo que no es urgente, el campo se oculta, y lo escrito en él deja de contar.
- **Validar.** Al salir del campo. Si el valor no vale, el error sale debajo del campo,
  en castellano y diciendo qué se espera: «La fecha no existe. Escríbela como
  dd/mm/aaaa». El valor no se guarda, pero el campo conserva lo escrito para corregirlo.
- **Etiquetas.** Cada campo lleva como etiqueta el término del glosario. No se usa un
  texto de ejemplo dentro del campo en su lugar. Solo hay ayuda debajo cuando el formato
  no es obvio.
- **Acciones de toda la página.** Una acción que usa todo el encargo, como generar el
  contrato, toma antes lo escrito en los campos de los que aún no se ha salido, porque
  el navegador puede enviar el clic antes que la salida del campo. Cada campo que guarda
  al salir se apunta en `JobSaver.fields` (`PageFields`) con cómo saber si tiene algo
  pendiente y cómo tomarlo. Si algo sigue pendiente porque no es válido, la acción no se
  hace y se dice en un aviso en pantalla junto a su botón. Si otra ventana ha cambiado el
  encargo desde que se pintó la página, la acción tampoco se hace: la página se vuelve a
  pintar y se avisa. «Generar contrato» solo responde al primer clic de un doble clic. El
  botón de la acción no quita el foco al campo que se está escribiendo (`KEEP_THE_FOCUS`): si
  al salir del campo se quitara un aviso o saliera un error, el botón se movería y el clic se
  perdería.
- **Lo que impide una acción.** El aviso va en `negative` junto a su botón y dice a la vez todo
  lo que impide hacerla, con una frase por motivo: primero lo que falta y después «Corrige …»
  por cada dato no válido, en el orden de la página. Un dato no válido no se nombra además como
  que falta. Cada entregable se nombra por su lugar, su nombre corto y su nota. No sale antes
  del primer intento, se pone al día al guardar y desaparece cuando no queda ningún motivo.

### Avisos

| Tipo | Cómo se ve | Cuándo |
|---|---|---|
| Error de campo | Texto `negative` debajo del campo | Un dato no válido |
| Aviso en pantalla (`Notice`) | Franja en línea que se queda mientras dura la causa | Modo de demostración, encargo con PDF generado, el encargo no se ha guardado, lo que falta para generar el PDF (RF-22) |
| Notificación (`ui.notify`) | Mensaje pasajero | Solo la confirmación de una acción hecha: «PDF generado: 20260025 - Interiorismos García.pdf» |

Un error nunca es una notificación, porque desaparece sola. Si guardar falla, el
formulario conserva lo escrito y aparece un aviso en pantalla `negative`; el detalle
técnico va al registro.

### Confirmaciones

Solo una: quitar un entregable que ya tiene horas pide confirmación con `ConfirmDialog`,
porque se pierde su estimación. No piden confirmación quitar un entregable sin horas,
quitar una orden, poner en preparación (RF-40 pide una sola acción) ni generar el PDF.

### Encargo con PDF generado (RF-40)

- La página se ve entera, con los campos en solo lectura (`readonly`), no deshabilitados:
  se leen bien y se pueden copiar.
- Las casillas no tienen `readonly`: se ven todas, marcadas o no, sin deshabilitar, sin
  foco de teclado y sin responder al ratón, con una clase del tema.
- No se muestran los botones de añadir, quitar ni generar.
- Arriba, un aviso en pantalla `warning`: «PDF generado el 16/12/2026. Para cambiar algo,
  vuelve a ponerlo en preparación.», con el botón principal «Poner en preparación».

### Vacíos

- Lo que no tiene contenido lo dice, con `EmptyState`, en el sitio del contenido: qué
  falta y dónde se pone. Por ejemplo: «Todavía no hay encargos. Crea el primero con el
  formulario de arriba.» (RF-6) o «Este encargo aún no tiene entregables. Añade el
  primero desde el catálogo.». No repite el botón de la acción, que ya está en la
  pantalla.
- Un dato vacío se ve en blanco, sin «(sin cliente)» ni guiones. La excepción es «sin
  generar» en la fecha del último PDF (RF-5), en `text-muted`.

### Tablas

- Una lista larga de solo lectura, como la de encargos, es un solo `ui.table`, con las
  filas como datos y no como un componente por fila (H-6, RNF-6).
- Las filas que se editan, como las órdenes de un entregable, son un componente por fila.
- Las órdenes de un entregable son una rejilla de seis columnas (`grid`) con una
  `EstimateLineRow` por fila, que se pinta con `contents` para que sus celdas caigan en las
  columnas de la rejilla; la cabecera va en `text-muted` y la descripción larga se parte en
  varias líneas. La última columna, sin cabecera, es el botón secundario «Quitar», que quita
  la orden al momento y guarda. Solo responde al primer clic de un doble clic, porque la
  fila de abajo sube bajo el puntero. Con el teclado, de unas horas a las de la orden
  siguiente hay tres Tab: los dos primeros pasan por la tarifa y por «Quitar».
- Se muestran todas las filas, sin paginar, con la cabecera fija. Si la lista de 500
  encargos pasa de 2 segundos, se activa el desplazamiento virtual de Quasar.
- El texto largo se parte en varias líneas (`wrap-cells`), nunca se recorta ni obliga a
  desplazarse en horizontal.
- Una pieza base no cabe en una celda: la fila lleva sus datos ya escritos como texto
  por el dominio («0,00 €», «16/12/2026», «en preparación»), y el aspecto lo pone la
  columna, con las clases de la pieza (`AMOUNT_CLASSES` de `Amount`), o una plantilla de
  celda de Quasar (`body-cell-<columna>`). Una plantilla que repite una pieza se genera
  desde los mismos datos que la pieza (`STATUS_CELL` desde `STATUS_COLORS` de
  `StatusBadge`), para que las dos no se separen.
- El texto, alineado a la izquierda; los números y los importes, a la derecha.
- El orden es fijo, del número más alto al más bajo. No hay ordenación por columna ni
  buscador.

### Fechas

- `DateField` es un campo de texto con la máscara `##/##/####` y un icono de calendario
  que abre `ui.date` en un menú. El calendario sale en castellano y empieza en lunes
  (`language="es"`).
- El calendario no tiene cabecera (`minimal`): la de Quasar pone el mes antes del día.
- Una fecha siempre se muestra como «dd/mm/aaaa», también en la lista.
- Una fecha que no existe se queda en el campo con su error y no se guarda: sigue
  valiendo la anterior.

## 6. Tono y vocabulario

- **Trato de tú** cuando se le pide algo al diseñador: «Crea el primero…».
- **Botones:** verbo en infinitivo y objeto: «Crear encargo», «Añadir entregable»,
  «Quitar», «Generar contrato», «Poner en preparación».
- **Errores:** qué ha pasado y qué puede hacer, sin culpar: «No se ha podido guardar el
  encargo. Comprueba que se puede escribir en el directorio de datos.». Nunca el texto de
  una excepción ni códigos técnicos.
- **Estilo:** frases cortas, sin exclamaciones ni emojis; mayúscula solo al principio;
  los estados en minúscula, como en el glosario: «en preparación», «PDF generado».
- **Números:** el número de contrato sin puntos (20260025); los importes, con ellos
  (1.234,56 €); las horas, con coma (1,5 h).
- **Vocabulario:** el del glosario, con sus «No usar»:

| Se dice | No se dice |
|---|---|
| encargo | proyecto u oferta, para el encargo entero |
| cliente | usuario |
| PDF generado | enviado o bloqueado, como nombre del estado |
| documentación requerida | especificaciones |

- Un término nuevo que vea el usuario se añade antes al glosario (P-6).
- Los textos se escriben en castellano en el componente que los muestra, sin sistema de
  traducciones.

## 7. Cómo se prueba

### Catálogo de estados

`dev/component_catalog.py` (E1-1.4) es un programa aparte que pinta cada componente en
cada uno de sus estados, con datos fijos y el repositorio en memoria. Se arranca con
`./components.sh` y se abre en `http://localhost:8081`. `main.py` no lo importa: la
herramienta nunca lo muestra.

- Los estados se declaran una sola vez, en el catálogo.
- Un test en `tests/ui` abre cada estado con la fixture `user`: si un estado deja de
  pintarse, falla aunque nadie haya abierto la página.
- Sirve para mirar los estados raros sin reproducirlos, y para las comprobaciones
  manuales (C-UI-3, C-UI-6).

### Dos alturas

- **Componente:** si un fallo se provoca fijando las entradas de una sola pieza, se
  prueba en el test de ese componente, con datos fijos.
- **Recorrido:** si aparece cuando dos o más piezas se pasan algo, se prueba en el
  recorrido: la fixture `user` con la base de datos SQLite real, de la lista al PDF.
  Hay un solo recorrido principal, que crece con cada épica.

### Lista de revisión manual

Se pasa sobre los estados del catálogo que toca cada ticket (C-UI-6):

- Cada campo tiene su etiqueta.
- Ningún botón es solo un icono.
- Ningún estado ni error se comunica solo con el color.
- A 1366 × 768 no hay desplazamiento horizontal (C-UI-3).
- Los textos siguen la sección 6.

### Lo que no se automatiza

La regresión visual por capturas y la accesibilidad automática necesitan un navegador
real dentro del contenedor y fallarían por las fuentes y los tiempos de carga. Las cubren
la lista de revisión manual y el contraste de la paleta, comprobado una vez en la
sección 3.
