# Glosario

Términos del dominio de negocio de *ContractMaker*, comunes a todo el proyecto: PRD,
historias de usuario, código y cualquier otro documento. Las entradas van en orden
alfabético.

## Formato de una entrada

```markdown
### <Término>
**En código:** `<identificador>`, `<otroIdentificador>`

<Definición: qué es, en lenguaje de negocio, con un ejemplo si ayuda.>

**No confundir con:** <término parecido con otro significado>. **No usar:** *<sinónimo a evitar>*.
**Relacionado:** [<Otro término>](#<ancla-del-otro-termino>)
```

- **Término** (obligatorio): nombre del concepto. Puede ser un sustantivo o un verbo
  (o expresión verbal), en singular o en infinitivo.
- **En código** (opcional): identificadores con los que aparece en el código.
- **Definición** (obligatoria): qué significa en el negocio, sin reglas ni requisitos,
  que van en el PRD.
- **No confundir con** (opcional): términos cercanos que significan otra cosa.
- **No usar** (opcional): sinónimos que no deben usarse en su lugar.
- **Relacionado** (opcional): enlaces a otras entradas del glosario.

Los campos opcionales que queden vacíos se omiten.

## Términos

### Anticipo
**En código:** `deposit`

Parte del importe total que el cliente paga antes de que empiece el trabajo, al firmar
el contrato. Hoy es la mitad. Ejemplo: 224,09 € de 448,18 € en el encargo 20240024.

**No confundir con:** [último pago](#último-pago), que es el resto y se paga al terminar.
**Relacionado:** [Último pago](#último-pago), [Importe](#importe)

### Catálogo
**En código:** `Catalog`

Conjunto de listas fijas de las que el diseñador elige al preparar un encargo: los tipos
de entregable, con sus órdenes habituales; los tipos de documentación requerida; y las
órdenes de trabajo con sus tarifas, agrupadas en categorías. Se mantienen fuera de la
herramienta, editando ficheros, y son comunes a todos los encargos.

**No confundir con:** lo que se elige para un [encargo](#encargo) concreto. Por ejemplo,
cambiar la tarifa de una orden en un encargo no cambia el catálogo.
**Relacionado:** [Tipo de entregable](#tipo-de-entregable),
[Documentación requerida](#documentación-requerida),
[Orden de trabajo](#orden-de-trabajo), [Órdenes habituales](#órdenes-habituales)

### Categoría
**En código:** `Category`

Agrupación de órdenes de trabajo del mismo tipo de trabajo, con un código de tres
cifras. Ejemplo: 140 «Imagen estática, render», que agrupa de la 140-100 a la 140-111. No
se le asignan horas: las horas siempre van a una orden de trabajo. El catálogo actual
tiene 7 categorías.

**No confundir con:** [orden de trabajo](#orden-de-trabajo), que es lo que se estima;
[tipo de entregable](#tipo-de-entregable), aunque hoy todos los tipos de entregable
correspondan a la categoría 140. **No usar:** *orden padre*, *orden de trabajo padre*.
**Relacionado:** [Orden de trabajo](#orden-de-trabajo), [Catálogo](#catálogo)

### Cliente
**En código:** `client_name` (en el MVP es solo un nombre, sin clase)

Persona o empresa que pide un encargo y paga el servicio. En el MVP es solo un nombre que
se escribe en cada encargo, no una ficha que se reutiliza. Ejemplos: «Óscar Armendía
Pérez», «Interiorismos García».

**No confundir con:** [diseñador](#diseñador), que es quien usa la herramienta. El
cliente nunca la usa: solo recibe el contrato. **No usar:** *usuario* (para el cliente).
**Relacionado:** [Encargo](#encargo), [Diseñador](#diseñador)

### Contrato
**En código:** `Contract`; lo que dice de cada entregable es `ContractDeliverable`, y cada cosa que impide
generarlo, `ContractObstacle`

Documento PDF que se genera a partir de un encargo y que recibe el cliente. Se compone
de las condiciones particulares, con los datos del encargo; el presupuesto simplificado;
las condiciones generales; y la firma del diseñador. Es lo único del encargo que ve el
cliente.

**No confundir con:** [encargo](#encargo), que es lo que se registra y de lo que sale el
contrato; [presupuesto simplificado](#presupuesto-simplificado), que es solo una parte
del contrato.
**Relacionado:** [Encargo](#encargo), [Oferta](#oferta),
[Presupuesto simplificado](#presupuesto-simplificado)

### Desglose de la estimación
**En código:** `EstimateBreakdown`

Vista detallada de la estimación que el diseñador consulta en la herramienta. Muestra,
por cada entregable, sus órdenes de trabajo con horas, tarifa e importe, y para el
encargo, los totales y los plazos. Nunca llega al cliente.

**No confundir con:** [presupuesto simplificado](#presupuesto-simplificado), que es lo
que ve el cliente. **No usar:** *presupuesto privado*.
**Relacionado:** [Estimación](#estimación),
[Presupuesto simplificado](#presupuesto-simplificado)

### Diseñador
**En código:** `Designer` (`name`, `email`, `iban`, `signature`)

Persona que vende los servicios de 3DMagister, prepara las ofertas y firma los
contratos. Es el único usuario de la herramienta. En el contrato aparece con sus datos
(nombre, email e IBAN) y su firma.

**No confundir con:** [cliente](#cliente). **No usar:** *usuario* en documentos de
negocio. En el PRD se usa «usuario primario» como rol, y queda claro que es el
diseñador.
**Relacionado:** [Cliente](#cliente), [Contrato](#contrato)

### Documentación requerida
**En código:** lo que pide un encargo es `RequiredDocument`, `required_documents`; el tipo de
documentación del catálogo, `RequiredDocumentType`, `required_document_types`

Información que el cliente tiene que aportar antes de que empiece el trabajo para que el
encargo quede definido: planos, esquemas acotados, detalles de materiales… Cada elemento
es un tipo de documentación del catálogo. Ejemplo: «Plano arquitectónico ortogonal de
planta a escala conocida…».

**No confundir con:** [entregable](#entregable), que es lo que el diseñador da al
cliente; la documentación requerida va en sentido contrario, del cliente al diseñador.
Especificación del proyecto, que es como las condiciones generales del contrato llaman a
la definición del espacio y los materiales que esa documentación describe.
**No usar:** *especificación de proyecto requerida*, *especificaciones* (para la lista de
documentos).
**Relacionado:** [Encargo](#encargo), [Catálogo](#catálogo)

### Encargo
**En código:** `Job`, `jobs`; el proyecto es `project_name` y el número de contrato, `contract_number`, de tipo `ContractNumber`

Trabajo concreto que un cliente pide al diseñador y que se registra para preparar su
oferta. Incluye los datos del cliente y del proyecto, los entregables, la documentación
requerida, si es urgente, la estimación y su estado. Cada encargo tiene un número de
contrato que lo identifica. Ejemplo: el encargo 20240024 de Interiorismos García.

**No confundir con:** proyecto, que es el nombre que el cliente da a su obra o espacio
(por ejemplo, «Reforma para baño estrecho») y es un dato del encargo;
[contrato](#contrato), que es el documento que se genera a partir del encargo.
**No usar:** *proyecto* (para referirse al encargo entero).
**Relacionado:** [Cliente](#cliente), [Contrato](#contrato), [Entregable](#entregable),
[Estimación](#estimación), [Estado del encargo](#estado-del-encargo),
[Petición](#petición)

### Entregable
**En código:** `Deliverable`, `deliverables`

Cada uno de los productos concretos de un encargo que el diseñador entregará al cliente
al terminar el servicio. Hoy son imágenes renderizadas. Cada entregable es de un tipo de
entregable y puede llevar una nota que lo distingue. Ejemplo: en el encargo 20240024 hay
tres entregables del mismo tipo, «Perspectiva interior con iluminación diurna y
artificial», distinguidos por sus notas («Vista de zona de baño», «Vista de zona
privada»…).

**No confundir con:** [tipo de entregable](#tipo-de-entregable), que es la entrada del
catálogo de la que sale el entregable; línea del
[presupuesto simplificado](#presupuesto-simplificado), que es cómo aparece el entregable
en el presupuesto.
**Relacionado:** [Tipo de entregable](#tipo-de-entregable), [Nota](#nota),
[Encargo](#encargo), [Estimación](#estimación)

### Estado del encargo
**En código:** `JobStatus`: «en preparación» es `draft` y «PDF generado» es `pdf_generated`

Situación de un encargo respecto a su PDF. Hay dos estados: «en preparación», mientras el
diseñador lo prepara o lo corrige; y «PDF generado», desde que genera el PDF hasta que lo
vuelve a poner en preparación. En «PDF generado», el encargo queda tal como salió en ese
PDF. Ejemplo: al generar el PDF del 20260025, el encargo pasa a «PDF generado». Si el
cliente pide un cambio, el diseñador lo vuelve a poner en preparación, lo corrige y genera
otro PDF.

**No confundir con:** el envío al cliente, que el diseñador hace fuera de la herramienta:
un encargo con PDF generado puede estar enviado o no; el seguimiento de la oferta (si está
firmada o cobrada), que no existe en el MVP; [oferta](#oferta). **No usar:** *enviado al
cliente* (era el nombre anterior; generar no es enviar), *bloqueado* como nombre del
estado.
**Relacionado:** [Encargo](#encargo), [Oferta](#oferta), [Contrato](#contrato)

### Estimación
**En código:** `Estimate`; cada orden de trabajo de un entregable con sus horas es `EstimateLine`, `estimate_lines`

Previsión de las horas que el diseñador dedicará a cada orden de trabajo de cada
entregable de un encargo. De ella salen los importes y el plazo de realización. Ejemplo:
8 horas de «Render – Renderizado» y 0,5 de «Postproducción» para la perspectiva del
baño.

**No confundir con:** [presupuesto simplificado](#presupuesto-simplificado), que es el
precio que resulta de la estimación y que ve el cliente;
[desglose de la estimación](#desglose-de-la-estimación), que es cómo se muestra la
estimación con sus importes. **No usar:** *cotización*.
**Relacionado:** [Orden de trabajo](#orden-de-trabajo), [Tarifa](#tarifa),
[Desglose de la estimación](#desglose-de-la-estimación),
[Plazo de realización](#plazo-de-realización)

### Fecha de comienzo
**En código:** `start_date`

Día que el diseñador propone para empezar el trabajo de un encargo, según su
disponibilidad y su carga de trabajo. Desde ese día cuentan el plazo de realización y el
plazo de cambios. Es una fecha propuesta: si ese día el cliente no ha pagado el
anticipo, devuelto el contrato firmado o aportado la documentación requerida, el
comienzo se puede retrasar. Ejemplo: 05/02/2024 en el encargo 20240024, cuyo contrato es
del 01/02/2024.

**No confundir con:** [fecha del contrato](#fecha-del-contrato), que es el día en que se
genera el contrato; el día en que el trabajo empieza de verdad, que puede ser posterior
si el cliente no cumple lo que le toca. **No usar:** *comienzo del trabajo* (así se
llama la columna del registro de contratos).
**Relacionado:** [Plazo de realización](#plazo-de-realización),
[Plazo de cambios](#plazo-de-cambios), [Fecha del contrato](#fecha-del-contrato),
[Encargo](#encargo)

### Fecha del contrato
**En código:** `contract_date`

Fecha que figura en la cabecera del contrato: el día en que se generó. Ejemplo:
01/02/2024 en el contrato 20240024.

**No confundir con:** la [fecha de comienzo](#fecha-de-comienzo), que es el día
propuesto para empezar el trabajo; el día en que se creó el [encargo](#encargo), que es
el que da el año del número de contrato. **No usar:** *fecha de redacción* (salvo en el
texto fijo del contrato, que conserva esa forma).
**Relacionado:** [Contrato](#contrato), [Validez del presupuesto](#validez-del-presupuesto)

### Fecha del último PDF
**En código:** `last_pdf_date`; el último PDF, con esa fecha y el nombre de su fichero, es `GeneratedPdf`,
`last_pdf`

Día en que se generó el PDF más reciente de un encargo. Un encargo del que todavía no se
ha generado ningún PDF no la tiene. Ejemplo: 16/12/2026, si ese día se generó por última
vez el PDF del encargo 20260031.

**Relacionado:** [Encargo](#encargo), [Estado del encargo](#estado-del-encargo),
[Fecha del contrato](#fecha-del-contrato)

### Importe
**En código:** `amount`; el subtotal es `subtotal`, el IVA `vat` y el importe total `total`

Cantidad de dinero sin IVA: la de una orden de trabajo (tarifa por horas), la de un
entregable (la suma de sus órdenes) o la del encargo (el subtotal). Cuando hace falta la
cantidad con IVA se dice importe total, o simplemente total. Ejemplo: en el encargo
20240024, el importe de «Perspectiva baño 4K» es de 117,60 €, el subtotal de 370,40 € y
el importe total de 448,18 €. En un encargo urgente, el recargo por urgencia se suma al
subtotal antes de calcular el IVA.

**No confundir con:** importe total, que incluye el IVA y es lo que paga el cliente.
**Relacionado:** [Tarifa](#tarifa), [Presupuesto simplificado](#presupuesto-simplificado)

### Lugar en el catálogo
**En código:** `position` (en `WorkOrder` y en la tabla `job_work_orders`), `catalog_position`
(en `RequiredDocument` y en su columna)

Sitio que ocupa una orden de trabajo, o un tipo de documentación requerida, entre todas las
del catálogo: la primera es la 1, y se cuentan en el orden en que el diseñador las escribe
en el fichero, categoría tras categoría. Es el que da el orden en que se ven las órdenes de
un entregable y la documentación de un encargo. Ejemplo: en el catálogo de ejemplo, la
140-100 ocupa el lugar 1 y la 140-111, el 12. El de la documentación queda fijado al
añadirla al encargo; el de una orden de trabajo se pone al día con el del catálogo cuando
entra un entregable con esa orden, o cuando esa orden se añade a un entregable.

**No confundir con:** [orden de trabajo](#orden-de-trabajo), que es la tarea que se cobra;
el lugar solo dice dónde va en la lista. **No usar:** *orden* a secas, que se confunde con
orden de trabajo.
**Relacionado:** [Catálogo](#catálogo), [Orden de trabajo](#orden-de-trabajo)

### Nota
**En código:** `note`

Texto libre y breve que el diseñador añade a un entregable para distinguirlo de otros del
mismo tipo, normalmente diciendo qué muestra la imagen. Ejemplo: «Vista de zona
privada». Aparece tras la descripción del tipo en el contrato, y tras el nombre corto en
el presupuesto simplificado.

**No confundir con:** la descripción del [tipo de entregable](#tipo-de-entregable), que
es fija y viene del catálogo.
**Relacionado:** [Entregable](#entregable), [Tipo de entregable](#tipo-de-entregable)

### Oferta

Contrato enviado al cliente que todavía no ha firmado. «Preparar la oferta» es llegar a
ese contrato listo para enviar.

**No confundir con:** [contrato](#contrato), que es el documento en sí, esté enviado o
no.
**Relacionado:** [Contrato](#contrato), [Encargo](#encargo),
[Estado del encargo](#estado-del-encargo)

### Orden de trabajo
**En código:** `WorkOrder`, `code`

Tipo de tarea que el diseñador realiza en un encargo y por la que cobra según las horas
dedicadas. Tiene un código y una tarifa por hora, y pertenece a una categoría. Ejemplo:
140-110 «Render – Renderizado», a 7 €/h, de la categoría 140 «Imagen estática, render».
Cuando se habla de «orden de trabajo» sin más, se entiende la hija. La padre se llama
siempre categoría.

**No confundir con:** [categoría](#categoría), que agrupa órdenes de trabajo y no se
puede estimar. **No usar:** *tarea*, *subtarea*, *orden padre* (en su lugar,
«categoría»), *orden hija* (es redundante).
**Relacionado:** [Categoría](#categoría), [Tarifa](#tarifa), [Estimación](#estimación),
[Catálogo](#catálogo)

### Órdenes habituales
**En código:** `default_work_orders`

Órdenes de trabajo que suele llevar un tipo de entregable y que el catálogo asocia a ese
tipo. Son el punto de partida para estimar cada entregable de ese tipo: el diseñador quita
las que no necesita y añade otras. Ejemplo: las de una perspectiva van de la 140-100
«Render – Dirección creativa» a la 140-111 «Render – Postproducción y generación de
entregables».

**No confundir con:** [categoría](#categoría), que agrupa órdenes por tipo de trabajo; las
órdenes habituales de un tipo pueden ser solo parte de una categoría, o de varias; las
órdenes de un entregable concreto, que son las que quedan después de quitar y añadir.
**No usar:** *bloque* (salvo para el bloque de filas de la hoja de cálculo actual),
*plantilla de órdenes*.
**Relacionado:** [Tipo de entregable](#tipo-de-entregable),
[Orden de trabajo](#orden-de-trabajo), [Categoría](#categoría), [Catálogo](#catálogo)

### Petición

Lo que el cliente pide al diseñador antes de que exista el encargo: el trabajo que
quiere, normalmente descrito con sus palabras en un correo o una llamada. A partir de
ella el diseñador crea el encargo, elige los entregables y estima. Ejemplo: «Necesito
tres vistas del salón comedor reformado para enseñárselo a un comprador, y lo necesito
en dos semanas».

**No confundir con:** [encargo](#encargo), que es lo que el diseñador registra y prepara
a partir de la petición, con sus entregables, su estimación y su número de contrato.
**Relacionado:** [Encargo](#encargo), [Cliente](#cliente)

### Plazo de cambios
**En código:** `revision_days`; el plazo de cambios acordado, `agreed_revision_days`

Días laborables, contados desde la [fecha de comienzo](#fecha-de-comienzo), durante
los cuales el cliente puede pedir cambios o revisiones sin coste, siempre que no
contradigan la especificación del proyecto. En un encargo urgente no existe. Ejemplo: 10
días laborables en el encargo 20240024.

El **plazo de cambios acordado** es el que el diseñador pone a
mano en un encargo no urgente y sustituye al calculado.

**No confundir con:** [plazo de realización](#plazo-de-realización); el antiguo plazo de
trabajo adicional, que ya no existe. **No usar:** *tiempo de cambios*, *tiempo para
cambios* (salvo en el texto fijo del contrato, que conserva esa forma).
**Relacionado:** [Plazo de realización](#plazo-de-realización), [Urgente](#urgente)

### Plazo de realización
**En código:** `turnaround_days`; el plazo acordado, `agreed_turnaround_days`

Días laborables que el diseñador necesita para hacer el trabajo de un encargo, contados
desde la [fecha de comienzo](#fecha-de-comienzo). Normalmente sale de la estimación; en
un encargo urgente se acuerda con el cliente. Ejemplo: 5 días laborables en el encargo
20240024.

El **plazo acordado** es el que el diseñador pone a mano en un encargo urgente y
sustituye al que sale de la estimación.

**No confundir con:** [plazo de cambios](#plazo-de-cambios), que empieza a contar el
mismo día y, salvo que se ponga a mano, dura el doble. **No usar:** *tiempo de
realización* (salvo en el texto fijo del contrato, que conserva esa forma), *duración*.
**Relacionado:** [Estimación](#estimación), [Plazo de cambios](#plazo-de-cambios),
[Urgente](#urgente)

### Presupuesto simplificado
**En código:** `QuoteSummary`; cada una de sus líneas, `QuoteLine`

Parte del contrato que muestra el precio al cliente: una línea por entregable, con el
nombre corto de su tipo seguido de la nota, y el importe; el subtotal, el recargo por
urgencia si el encargo es urgente, el IVA y el importe total; el anticipo y el último
pago; y los plazos. No muestra órdenes de
trabajo, horas ni tarifas. En el texto del contrato aparece con el título «Presupuesto».

**No confundir con:** [desglose de la estimación](#desglose-de-la-estimación), que tiene
todo el detalle y solo lo ve el diseñador. **No usar:** *presupuesto público*.
**Relacionado:** [Contrato](#contrato), [Importe](#importe),
[Desglose de la estimación](#desglose-de-la-estimación)

### Recargo por urgencia
**En código:** `rush_surcharge`

Cantidad que se añade al precio de un encargo urgente para compensar el esfuerzo de
entregarlo antes: dedicarle más horas al día o retrasar otros encargos. Es un porcentaje
del subtotal (hoy el 50 %) y aparece como una línea propia en el presupuesto
simplificado. Ejemplo: 185,20 € sobre un subtotal de 370,40 €.

**No confundir con:** [tarifa](#tarifa), porque el recargo no cambia la tarifa de
ninguna orden de trabajo; el [importe](#importe) de un entregable: el recargo no se
estima, se calcula sobre el subtotal, igual que el IVA. **No usar:** *encarecimiento de
la tarifa* (salvo en el texto fijo del contrato, que conserva esa forma).
**Relacionado:** [Urgente](#urgente), [Importe](#importe),
[Presupuesto simplificado](#presupuesto-simplificado)

### Retoque

Corrección que hay que hacer fuera de la herramienta para que el contrato de una oferta
concreta diga lo acordado con el cliente: a mano en el PDF, o en un fichero del catálogo
o en el texto del contrato solo para esa oferta. Por ejemplo, una fecha que sale como
número, un importe mal calculado o un entregable que falta. No lo es un cambio que el
diseñador quiere para todos los contratos a partir de entonces, ni lo que el MVP deja
fuera a propósito.

**No confundir con:** un cambio hecho dentro de la herramienta antes de generar el PDF o
volviendo a generarlo, que no es un retoque.
**Relacionado:** [Contrato](#contrato), [Catálogo](#catálogo)

### Tarifa
**En código:** `rate`

Precio por hora de una orden de trabajo, sin IVA. El catálogo fija la tarifa de cada
orden, y en un encargo concreto se puede negociar otra. Ejemplo: 22 €/h en la mayoría de
órdenes y 7 €/h en el renderizado.

**No confundir con:** [importe](#importe), que es tarifa por horas; la «tarifa por el
servicio» del contrato, que en la cláusula «Tarifa y forma de pago» es el precio total
del encargo, no el precio por hora. **No usar:** *coste de hora de trabajo*, *coste*.
**Relacionado:** [Orden de trabajo](#orden-de-trabajo), [Importe](#importe),
[Catálogo](#catálogo)

### Tipo de entregable
**En código:** `DeliverableType` (`short_name`, `description`)

Cada clase de producto que ofrece el negocio, tal como figura en el catálogo. Tiene un
nombre corto, que es el que aparece en el presupuesto simplificado, y una descripción
completa, con la resolución, el formato y el soporte de entrega, que es la que aparece en
el contrato. También tiene una lista de [órdenes habituales](#órdenes-habituales), que
son el punto de partida para estimar los entregables de ese tipo. Ejemplo: «Perspectiva
peatonal interior», cuya descripción es «Perspectiva
peatonal interior a una resolución de 2160 px de alto… mediante un fichero *.JPG». La
misma perspectiva a otra resolución es otro tipo de entregable.

**No confundir con:** [entregable](#entregable), que es un producto concreto de un
encargo hecho a partir de un tipo. **No usar:** *producto*.
**Relacionado:** [Entregable](#entregable), [Catálogo](#catálogo),
[Presupuesto simplificado](#presupuesto-simplificado),
[Órdenes habituales](#órdenes-habituales)

### Total de horas
**En código:** `total_hours`

Suma de las horas de todas las órdenes de trabajo de todos los entregables de un encargo,
también las de tarifa 0 €/h. De él sale el plazo de realización. Ejemplo: 33,2 horas en el
encargo 20240024.

**Relacionado:** [Estimación](#estimación), [Orden de trabajo](#orden-de-trabajo),
[Plazo de realización](#plazo-de-realización)

### Último pago
**En código:** `final_payment`

Resto del importe total, que el cliente paga al terminar el servicio y antes de recibir
los entregables. Ejemplo: 224,09 € en el encargo 20240024.

**No confundir con:** [anticipo](#anticipo). **No usar:** *último plazo*, *importe a
abonar contra entrega*.
**Relacionado:** [Anticipo](#anticipo), [Importe](#importe)

### Urgente
**En código:** `is_rush`

Se dice de un encargo que el cliente necesita en menos tiempo del que propone el
diseñador, o que debe empezar antes de la fecha que el diseñador propone. A cambio, el
cliente paga un [recargo por urgencia](#recargo-por-urgencia) y renuncia a pedir cambios
y a reclamar por el resultado. Es la definición de la cláusula «Urgencias» de las
condiciones generales del contrato.

**No confundir con:** un encargo con plazo corto. Lo que lo hace urgente es exigir menos
plazo del que propone el diseñador, no que el plazo sea breve.
**Relacionado:** [Encargo](#encargo), [Plazo de cambios](#plazo-de-cambios),
[Recargo por urgencia](#recargo-por-urgencia)

### Validez del presupuesto
**En código:** `valid_until`

Fecha hasta la que se mantiene el precio ofrecido. Pasada esa fecha sin aceptar el
contrato, hay que presupuestar de nuevo. Ejemplo: hasta el 02/03/2024 en el encargo
20240024.

**No confundir con:** la validez del contrato, que es el plazo que tiene el cliente para
firmarlo (los 30 días de las condiciones particulares); hoy las dos caen en la misma
fecha, pero son cosas distintas. La [fecha del contrato](#fecha-del-contrato).
**Relacionado:** [Fecha del contrato](#fecha-del-contrato),
[Presupuesto simplificado](#presupuesto-simplificado)
