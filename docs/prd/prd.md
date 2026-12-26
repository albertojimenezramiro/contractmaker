# ContractMaker — PRD del MVP

> **Versión del 26/12/2026.** Contrato de producto del MVP. Si difiere del borrador de
> alcance, manda este documento. Lo marcado `[SUPUESTO]` está sin comprobar.

## 1. Problema y contexto

**Situación.** El diseñador de 3DMagister recibe la petición de un cliente, estima el
trabajo y prepara una oferta formal para enviársela: un presupuesto y un contrato con
las condiciones de ese encargo. Hoy la estimación se hace en la hoja de presupuesto, que
es una pieza más del montaje de la oferta.

**Qué ocurre hoy.** La oferta se monta con plantillas de LibreOffice siguiendo seis
procedimientos escritos en un documento de instrucciones:

- dar de alta el contrato en una hoja de registro;
- duplicar en el presupuesto un bloque de filas por cada perspectiva;
- extender fórmulas a la hoja pública y enlazar los totales con el registro;
- generar el contrato por combinación de correspondencia;
- insertar a mano un párrafo por cada entregable y cada documento que debe aportar el
  cliente;
- borrar párrafos según si es urgente, incrustar el presupuesto como objeto y
  recolocarlo, pegar la firma y exportar a PDF.

A menudo hay que corregir fallos de la combinación de correspondencia antes de que el
contrato salga bien.

Caso concreto: el contrato 20240024 (Interiorismos García, febrero de 2024) no era
urgente, pero se envió con la cláusula de urgencias porque nadie la borró.

**Coste.**

- Preparar la oferta lleva **53 minutos**, sin contar el tiempo de poner las órdenes
  de trabajo y las horas de cada entregable (62 minutos en total). Es la línea base de
  M-1, cronometrada el 26/11/2026 con una petición escrita por otra persona (PA-3). Ese
  tiempo se reparte entre todos los pasos del procedimiento, sin que uno destaque: los
  que más, ajustar el presupuesto insertado en el contrato, insertar los textos de los
  entregables y de la especificación, y ajustar las celdas que pasan al registro de
  clientes. En esa oferta hubo además que consultar la guía 5 veces, resolver un fallo
  de la combinación de correspondencia (unos 5 minutos) y corregir 3 fechas que salían
  como un número.
- `[SUPUESTO]` Con el negocio en marcha, el volumen de encargos sería bastante mayor que
  el de los ejercicios de práctica (unos 4 al año). Ese tiempo se multiplicaría por cada
  encargo y se restaría del que queda para trabajar en los encargos ya contratados.
- Errores en el documento que recibe el cliente: hay al menos un caso documentado, el de
  la cláusula de urgencias. `[SUPUESTO]` Una cláusula que no aplica puede llevar a
  malentendidos sobre el derecho a pedir cambios.

**Alternativas actuales.**

- Las plantillas de LibreOffice más el documento de instrucciones. No bastan porque cada
  paso sigue siendo manual. Además, con la frecuencia de los ejercicios realizados, el
  procedimiento no se llega a memorizar y hay que consultarlo cada vez.
- No se han valorado herramientas existentes, por decisión del diseñador. Prefiere algo
  hecho a medida que tenga solo lo que necesita su proceso.

**Por qué ahora.** Es una mejora que el diseñador tiene pendiente desde hace tiempo. El
proyecto final del máster es la ocasión de hacerla, porque el problema es concreto y el
dominio es conocido. Además, empezar ahora permite tener la herramienta lista para
cuando se use de verdad.

**Qué no resolvemos.**

- Elegir las órdenes de trabajo de cada entregable y poner sus horas sigue siendo
  criterio del diseñador, y lleva lo mismo en la herramienta que en la hoja de cálculo
  `[SUPUESTO]`.
- Lo que pasa después de enviar la oferta (firma, cobros, seguimiento) se sigue
  gestionando fuera.
- Cambiar el texto fijo del contrato (las condiciones generales) sigue requiriendo
  intervención manual.

**Punto de partida.** No hay software. En `docs/flujo actual/` hay:

- el proceso documentado y las plantillas de contrato y presupuesto;
- el catálogo de 8 tipos de entregable y el de 6 tipos de documentación que debe
  aportar el cliente;
- 29 órdenes de trabajo con tarifa, agrupadas en 7 categorías;
- el registro de 11 contratos (2021–2024) y 2 ejemplos completos de presupuesto y
  contrato.

Hay también un borrador de alcance (`docs/prd/draft-scope.md`).

**Evidencia.**

- El proceso, el caso de García y los catálogos salen de los documentos del repo y
  están verificados.
- El dolor y que la estimación sea real los dice el diseñador. El tiempo de preparar
  una oferta está cronometrado en una oferta, la de la línea base de M-1, documentada
  en `docs/prd/mediciones-metricas.md`; antes, el diseñador lo estimaba en 30–45
  minutos.
- El volumen de un negocio real y la consecuencia del error son supuestos.

## 2. Usuarios

**Usuario primario.** El diseñador de 3DMagister: una sola persona que vende renders
arquitectónicos y estima y prepara personalmente cada oferta. El segmento es
exactamente ese: un negocio y su proceso.

**Otros usuarios.** Ninguno. Los evaluadores del máster, si prueban la herramienta, lo
hacen en el papel del diseñador.

**Quién decide y quién paga.** La misma persona, el diseñador. No hay compra.

**Contexto de uso.**

- **Momento:** desde que recibe la petición de un cliente hasta que envía la oferta. La
  estimación se hace dentro de la herramienta. Puede volver más tarde a la misma oferta
  para corregirla o completarla, incluso después de enviada.
- **Frecuencia:** una vez por encargo. En los ejercicios de práctica, unos 4 al año.
  `[SUPUESTO]` En un negocio real serían bastantes más, sin cifra.
- **Dispositivo:** solo ordenador. No se contemplan móvil ni tableta.
- **Nivel técnico:** alto, porque es desarrollador. Para configurar, por ejemplo cambiar
  la firma o los catálogos, acepta editar ficheros de texto o ejecutar comandos.
  Preparar ofertas se hace desde la herramienta.

**No-usuarios.**

- **Clientes:** solo reciben el PDF. Darles acceso añadiría superficie pública a una
  herramienta privada.
- **Personas externas:** no hay acceso público.
- **Otros diseñadores o negocios:** la herramienta se hace a medida del proceso de
  3DMagister, con sus catálogos, su contrato y sus reglas. Generalizarla va en contra de
  la decisión de hacer algo a medida.

**Si sus intereses chocan.** Solo hay un usuario. Si lo que conviene al diseñador choca
con lo que preferiría el cliente que recibe el PDF, decide el diseñador.

**Evidencia.** El usuario, los no-usuarios y el contexto de uso los dice el diseñador y
están en el borrador de alcance. El volumen de un negocio real es un supuesto.

## 3. Jobs-to-be-done

Job principal: JTBD-1. JTBD-2 va muy de la mano.

### JTBD-1 — Pasar de la petición de un cliente a una oferta enviable

- **Cuando:** un cliente me pide un encargo y espera la oferta.
- **Quiero:** estimarlo y tener listos el presupuesto y el contrato de ese encargo.
- **Para:** responder al cliente cuanto antes y volver a los encargos que ya tengo
  contratados, sin tener que pelearme con documentos ni recordar cómo se hacía.
- **Hoy se resuelve:** con las plantillas de LibreOffice, siguiendo el documento de
  instrucciones.
- **Coste:** 53 minutos por oferta en la línea base, sin contar el tiempo de poner
  órdenes y horas, incluidos los fallos de la combinación de correspondencia que hay
  que corregir.

### JTBD-2 — Enviar un contrato que diga exactamente lo acordado

- **Cuando:** voy a enviar la oferta al cliente.
- **Quiero:** estar seguro de que el contrato refleja este encargo, es decir, sus
  entregables, la documentación que debe aportar el cliente, la urgencia, los plazos y
  los importes, y que no contiene nada que no aplique.
- **Para:** no comprometerme a condiciones que no son las pactadas, y dar una imagen
  profesional.
- **Hoy se resuelve:** borrando e insertando párrafos a mano y revisando el resultado.
- **Coste:** errores que llegan al cliente, como la cláusula de urgencias en el contrato
  20240024, y el tiempo de revisarlo.

### JTBD-3 — Convertir las horas estimadas en precio y plazo

- **Cuando:** estimo cada entregable orden de trabajo por orden de trabajo.
- **Quiero:** que de mis horas y de las tarifas de cada orden de trabajo salgan el
  precio de cada entregable, el total con IVA, los pagos y los plazos.
- **Para:** dar un precio y un plazo que cubran el trabajo real.
- **Hoy se resuelve:** en la hoja de presupuesto, duplicando un bloque de filas por cada
  perspectiva y extendiendo fórmulas.
- **Coste:** la mecánica de copiar filas y fórmulas. El juicio de estimar no cambia:
  eso queda fuera (sección 1).

### JTBD-4 — Corregir una oferta ya preparada

- **Cuando:** detecto un error o el cliente pide cambios en una oferta que ya preparé,
  o que incluso ya envié.
- **Quiero:** ajustarla sin rehacerla.
- **Para:** reenviar una versión correcta enseguida.
- **Hoy se resuelve:**
  - La estimación se corrige en la hoja de presupuesto y luego se vuelve a incrustar en
    el contrato.
  - Si el plazo de cambios negociado no coincide con el de la fórmula, se cambia el
    número en la hoja de registro y se vuelve a generar el contrato con la combinación de
    correspondencia.
  - El texto de las condiciones casi nunca hay que corregirlo.
- **Coste:** repetir los pasos de incrustar y de combinación de correspondencia, con sus
  mismos fallos.

### Anti-jobs

### AJ-1 — El cliente quiere aceptar la oferta por su cuenta

- **Cuando:** recibe una oferta.
- **Quiere:** revisarla, aceptarla o firmarla sin intermediarios.
- **Para:** cerrar el encargo rápido.

No se atiende: el cliente no es usuario.

### AJ-2 — Otro diseñador busca una herramienta para su negocio

- **Cuando:** monta su propio negocio de renders.
- **Quiere:** una herramienta de ofertas que pueda configurar a su proceso.
- **Para:** no tener que hacerla desde cero.

No se atiende: la herramienta se hace a medida del proceso de 3DMagister.

## 4. Propuesta de valor

Para el diseñador de 3DMagister que tiene que responder a la petición de un cliente,
ContractMaker le permite estimar el encargo y obtener, de esa estimación y de unas pocas
elecciones, un contrato con su presupuesto que refleja exactamente el encargo y está
listo para enviar. Lo consigue sin seguir instrucciones, sin copiar fragmentos y sin
borrar cláusulas a mano, a diferencia de las plantillas de LibreOffice.

**Jobs en los que se centra:** JTBD-1 y JTBD-2. Son el job principal y su pareja
inseparable, y concentran el coste de la sección 1: los 53 minutos de preparación y
los errores que llegan al cliente. JTBD-3 y JTBD-4 les dan soporte: si la estimación se
hiciera fuera, habría que volver a copiar números a mano, y corregir una oferta forma
parte del uso real.

**Qué pide a cambio:**

- Estimar dentro de la herramienta en lugar de en la hoja de cálculo. Es un cambio de
  hábito, pero sustituye trabajo que ya se hace, no lo aumenta.
- Aceptar los catálogos y el texto del contrato tal como vienen cargados. Cambiarlos
  supone editar ficheros (sección 2), y debería ser raro.
- Aceptar que, en el MVP, el presupuesto solo tenga entradas que son entregables. Por
  eso todavía no sirve para clientes reales.

Es sostenible porque nada de esto añade ningún trabajo que hoy no se haga.

### Principios

- **Hecho a medida:** sirve al proceso de 3DMagister y a nada más. Quedan fuera las
  plantillas configurables, los varios negocios y las opciones pensadas para otros.
- **Lo que se puede calcular, se calcula:** importes, recargo por urgencia, IVA, pagos,
  plazo de realización, número de contrato, fecha de validez y cláusulas según la urgencia
  nunca se escriben a mano. Solo se puede cambiar a mano lo que se negocia: la tarifa de
  una orden de trabajo, el plazo de cambios y, en un encargo urgente, el plazo de
  realización.
- **Se elige, no se redacta:** el contenido del contrato sale de textos fijos y de lo que
  elige el diseñador. Lo único que se escribe es la nota libre de cada entregable. No se
  puede editar ninguna cláusula del contrato desde la herramienta.
- **El envío es cosa del diseñador:** la herramienta termina en el PDF. No envía correos
  ni comparte enlaces.

## 5. Alcance y no-alcance

**Recorrido de punta a punta del MVP:** creo un encargo con el cliente y el proyecto,
elijo los entregables (con su nota) y la documentación que debe aportar el cliente,
marco si es urgente, estimo cada entregable por órdenes de trabajo, reviso el desglose y
los totales, y genero el contrato en PDF, firmado y listo para enviar; al generarlo, el
encargo queda bloqueado. Si hay que corregirlo, lo vuelvo a poner en preparación, lo
corrijo y lo genero de nuevo.

### Alcance

| Candidato | Hasta dónde | Por qué entra | Prioridad |
|---|---|---|---|
| Crear un encargo | Nombre del cliente escrito a mano, nombre del proyecto y fecha de comienzo | Es el inicio del recorrido, y el contrato muestra estos datos. | Must |
| Elegir los entregables con una nota libre en cada uno | Del catálogo fijo de 8 tipos. Se puede repetir un mismo tipo; la nota los distingue. | Elimina copiar párrafos (JTBD-1, JTBD-2). | Must |
| Elegir la documentación que debe aportar el cliente | Del catálogo fijo de 6 tipos | Elimina copiar párrafos (JTBD-1, JTBD-2). | Must |
| Marcar el encargo como urgente | Sí o no. Añade la cláusula de urgencias, pone el plazo de cambios a cero y aplica el recargo por urgencia. | Evita el error del contrato 20240024 (JTBD-2). | Must |
| Ajustar a mano el plazo de realización de un encargo urgente | Solo en encargos urgentes. Por defecto sale de las horas. | En un urgente el plazo depende de la carga de trabajo del diseñador y de las horas al día que pueda dedicar, no de una fórmula (JTBD-2). | Must |
| Órdenes habituales al añadir un entregable | Cada tipo de entregable tiene en el catálogo su lista de órdenes habituales, que el entregable trae sin horas al añadirse. | Es como funciona hoy el bloque que se duplica en la hoja de presupuesto; sin esto, habría que añadir las órdenes una a una (JTBD-3). | Must |
| Estimar cada entregable por órdenes de trabajo | Horas por orden de trabajo, a la tarifa del catálogo. Se puede usar cualquier orden del catálogo, de cualquier categoría. Cada entregable crea su propia entrada en el presupuesto. | Elimina copiar bloques de filas (JTBD-3). Que se pueda usar cualquier orden permite cargar a un entregable el trabajo que no es entregable, como la maqueta o el mobiliario. No es perfecto, pero basta para el MVP. | Must |
| Cálculos automáticos | Importe de cada entregable, subtotal, recargo por urgencia del 50 %, IVA del 21 %, total, anticipo del 50 % y último pago, plazo de realización (horas ÷ 8, redondeando hacia arriba, en días laborables), plazo de cambios (el doble del de realización, o cero si es urgente), validez de 30 días y número de contrato | Principio «lo que se puede calcular, se calcula» (JTBD-3). | Must |
| Ver el desglose de la estimación | Órdenes, horas, tarifas e importes de cada entregable | Hace falta para revisar la estimación antes de enviar. Sustituye a la hoja «presupuesto privado». | Must |
| Ver la lista de encargos | Todos los encargos con su estado, sin búsqueda ni filtros | Hace falta para volver a un encargo (JTBD-4). | Must |
| Editar un encargo y volver a generar el PDF | Mientras está en preparación, antes y después de exportar. Cada generación guarda el PDF en el directorio de salida y sustituye al anterior del mismo encargo; el diseñador lo copia donde quiera. | Corregir sin rehacer (JTBD-4). | Must |
| Bloquear el encargo al generar el PDF y volver a ponerlo en preparación | Dos estados. Generar el PDF pasa el encargo a «PDF generado», que es solo de lectura y no vuelve a generar; una acción lo devuelve a «en preparación». | Un encargo bloqueado coincide siempre con su último PDF, que es el que se envía (JTBD-2, JTBD-4). | Must |
| Conservar en cada encargo los valores del catálogo | Cada elemento guarda los textos del catálogo del momento en que se añadió, y cada orden, la tarifa del momento en que entró por primera vez en el encargo. | Un cambio en el catálogo no altera una oferta ya preparada o enviada (JTBD-2). | Must |
| Generar el contrato en PDF | Texto fijo más las partes que dependen del encargo, y presupuesto simplificado con una línea por entregable, totales, pagos y plazos | Es el final del recorrido (JTBD-1, JTBD-2). | Must |
| Firma en el PDF | Imagen PNG que aporta el diseñador | Sin ella queda un paso manual después de exportar. | Must |
| Catálogos fijos | Entregables, documentación y órdenes de trabajo con sus tarifas, cargados con el contenido actual. Se cambian editando ficheros. | Para elegir de una lista hace falta que exista, pero no hace falta gestionarla. | Must |
| Cambiar la tarifa de una orden en un encargo | Solo para ese encargo, y para esa orden en todos sus entregables. La del catálogo es el valor por defecto. | Se negocia (principio «lo que se puede calcular, se calcula»). | Should |
| Ajustar a mano el plazo de cambios | Solo para ese encargo. Por defecto sale de la fórmula. | Se negocia (JTBD-4). | Should |

### No-alcance

| Candidato | Por qué queda fuera |
|---|---|
| Precio unitario por entregable | Es un segundo modo de precio. Queda para el futuro. |
| Entradas del presupuesto que no son entregables | Se aplazan a propósito. Hay que recuperarlas antes de usar la herramienta con clientes reales. |
| Gestionar los catálogos desde la herramienta | Recorte del MVP. Queda para el futuro, al menos para entregables y documentación. |
| Cambiar a mano el plazo de realización de un encargo no urgente | El plazo de realización mide el trabajo estimado. Si la carga de trabajo del diseñador no permite cumplirlo desde la fecha propuesta, lo que se mueve es la fecha de comienzo. Solo un encargo urgente lo acorta (RF-38). |
| Plazo de trabajo adicional | Se quitó del proceso por exceso de burocracia. |
| Editar cláusulas del contrato desde la herramienta | Principio «se elige, no se redacta». |
| Enviar la oferta desde la herramienta | Principio «el envío es cosa del diseñador». |
| Registro de clientes reutilizable | Recorte del MVP: escribir el nombre basta para el recorrido. Con más volumen podría volver. |
| Búsquedas y filtros de encargos | Recorte del MVP: la lista simple basta. Con más volumen podría volver. |
| Borrar un encargo | No sirve a ningún job y el MVP funciona sin esto. Si vuelve, el número de un encargo borrado no se reutiliza. |
| Historial de versiones del contrato | Basta con volver a generarlo. |
| Exportar el desglose de la estimación a hoja de cálculo | Ya se ve en la herramienta. |
| Exportar el contrato a .odt | El recorrido termina en el PDF. |
| Seguimiento después del envío (firmado, cobrado, horas reales) | El recorrido acaba al enviar. Queda para el futuro. El único estado que entra es «PDF generado», que bloquea el encargo al generar el PDF y no dice si se ha enviado (RF-40). |
| Parámetros modificables desde la herramienta (horas por día, validez, IVA, porcentaje de anticipo, porcentaje del recargo por urgencia) | Valores fijos bastan para el MVP. |
| Acceso para clientes o terceros | La herramienta es privada (sección 2). |

## 6. Requisitos funcionales

### Encargos

### RF-1 — Crear un encargo

El sistema debe permitir crear un encargo con el nombre del cliente, el nombre del
proyecto y la fecha de comienzo. Esos datos pueden quedar vacíos y completarse después.

- **Aceptación:** un encargo creado solo con el nombre del cliente queda guardado y
  aparece en la lista de encargos.
- **Traza:** Sirve a: JTBD-1.

### RF-2 — Asignar el número de contrato al crear el encargo

El sistema debe asignar a cada encargo nuevo un número formado por el año de creación
(4 cifras) y un correlativo de 4 cifras. El correlativo continúa la serie actual y no se
reinicia al cambiar de año.

- **Aceptación:** el primer encargo creado en 2026 recibe el 20260025. Si el último
  encargo es el 20260031, el siguiente creado en 2026 recibe el 20260032, y uno creado
  en 2027 después de esos dos recibe el 20270033.
- **Traza:** Sirve a: JTBD-1. Principio: Lo que se puede calcular, se calcula.
- **Motivo:** la serie actual termina en el 20240024.
- **Límite conocido:** los encargos de prueba y los creados sin querer consumen números
  de la serie, que puede quedar con huecos. Se acepta en el MVP. Si se arranca con un
  directorio de datos sin encargos, la serie vuelve a empezar en el 25.

### RF-43 — Aceptar solo fechas de comienzo válidas

El sistema debe aceptar como fecha de comienzo de un encargo solo una fecha que exista
en el calendario, o ninguna, tanto al crear el encargo como al cambiarla después. Si la
fecha no es válida, debe indicarlo y no guardarla. Una fecha anterior a hoy es válida.

- **Aceptación:** «31/02/2027» y «mañana» no se aceptan, y se indica que la fecha no es
  válida. Una fecha vacía se acepta. Con hoy a 12/12/2026, la fecha 01/12/2026 se
  acepta sin aviso.
- **Traza:** Habilitador de RF-1, RF-7.
- **Motivo:** con una fecha que no existe no se pueden contar los plazos de realización
  y de cambios (RF-18, RF-19). Una fecha anterior a hoy no impide preparar la oferta:
  solo impide generar el PDF (RF-22).

### RF-3 — Eliminado

Eliminado en la revisión de conjunto (H-1): sin borrado de encargos, no hace falta
evitar que se reutilicen los números. Si el borrado vuelve, el número de un encargo
borrado no se reutiliza.

### RF-4 — Conservar los encargos entre sesiones

El sistema debe conservar todos los datos de cada encargo al cerrar la herramienta y
volver a abrirla, sin que el diseñador tenga que hacer ninguna acción de guardado.

- **Aceptación:** después de cerrar y volver a abrir la herramienta, un encargo muestra
  exactamente los mismos datos que tenía. Con la herramienta arrancada de la forma
  documentada, tras confirmar un cambio (RNF-7) y cerrarla sin hacer nada más, el
  cambio sigue ahí. Cerrar la herramienta es cerrar su ventana del navegador o pararla,
  también de forma inesperada.
- **Traza:** Sirve a: JTBD-4.

### RF-5 — Lista de encargos

El sistema debe mostrar todos los encargos con su número de contrato, cliente, proyecto,
importe total, la fecha del último PDF generado (o «sin generar») y su estado, del número
más alto al más bajo.

- **Aceptación:** con tres encargos, se ven los tres en orden descendente de número y
  con esos seis datos sin tener que abrirlos.
- **Traza:** Sirve a: JTBD-4.

### RF-6 — Lista vacía

Cuando no hay encargos, el sistema debe indicarlo y ofrecer crear uno.

- **Aceptación:** sin encargos, la lista muestra un aviso y una forma directa de crear
  uno.
- **Traza:** Habilitador de RF-1.

### RF-7 — Abrir y editar un encargo

El sistema debe permitir abrir cualquier encargo de la lista y, si está en preparación,
cambiar cualquiera de sus datos editables, también después de haber generado su PDF. Un
encargo con el estado «PDF generado» se puede abrir, pero no editar (RF-40).

- **Aceptación:** en un encargo en preparación con PDF ya generado, se puede cambiar el
  nombre del proyecto, y el cambio se ve en la lista.
- **Traza:** Sirve a: JTBD-4.

### RF-8 — Eliminado

Eliminado en la revisión de conjunto (H-1): borrar encargos no sirve a ningún job y
pasa al no-alcance.

### RF-40 — Bloqueo al generar el PDF

Un encargo está «en preparación» o con «PDF generado». Al crearlo está en preparación.
Generar el PDF pasa el encargo a «PDF generado». En ese estado no se puede editar ni
añadir nada, ni volver a generar el PDF. El sistema debe permitir volver a ponerlo en
preparación con una sola acción; desde ahí se puede editar y, al generar de nuevo, vuelve
a «PDF generado».

- **Aceptación:** al generar el PDF de un encargo en preparación, pasa a «PDF generado» y
  no se puede cambiar ningún dato ni generar el PDF, aunque cambien el catálogo o los
  datos del diseñador. Al volver a ponerlo en preparación se puede editar, y al generar
  otra vez vuelve a «PDF generado». Si el encargo está abierto en dos ventanas y en una
  se genera el PDF, desde la otra no se puede cambiar ningún dato ni generar el PDF: el
  intento no cambia nada y avisa de que el encargo tiene el PDF generado.
- **Traza:** Sirve a: JTBD-2, JTBD-4.
- **Motivo:** un encargo bloqueado coincide siempre con su último PDF, que es el que se
  envía al cliente. Volver a generar sin cambios daría otra fecha del contrato y otra
  validez (RF-29). El estado no dice si el PDF se ha enviado: el envío es cosa del
  diseñador.

### Contenido del encargo

### RF-9 — Añadir entregables desde el catálogo

El sistema debe permitir añadir entregables a un encargo eligiendo un tipo del catálogo.
El mismo tipo se puede añadir varias veces. Los entregables aparecen siempre en el orden
en que se añadieron, en la herramienta y en el contrato, y no se pueden reordenar.

- **Aceptación:** se pueden añadir dos entregables del mismo tipo, y aparecen como dos
  entregables distintos. Si se añaden por este orden una «Perspectiva peatonal
  exterior», una «Perspectiva de planta con corte superior» y una «Perspectiva peatonal
  interior», aparecen en ese orden en el encargo, en la cláusula de entregables y en el
  presupuesto del contrato.
- **Traza:** Sirve a: JTBD-1, JTBD-2.
- **Motivo:** el orden en que el diseñador los añade es el que quiere ver en el
  contrato; reordenarlos no hace falta para el MVP.

### RF-41 — Órdenes habituales al añadir un entregable

Al añadir un entregable, el sistema debe añadirle sin horas las órdenes habituales de su
tipo, tal como figuran en el catálogo. Después se pueden añadir otras órdenes y quitar
las que no se necesiten. Una orden sin horas cuenta como 0 horas.

- **Aceptación:** al añadir un entregable de tipo «Perspectiva peatonal interior», trae
  las órdenes de la 140-100 a la 140-111 sin horas, y el importe del entregable es 0 €
  hasta que se escriben horas. Una orden que se queda sin horas no suma importe ni plazo.
- **Traza:** Sirve a: JTBD-3.
- **Motivo:** hoy, el bloque de cada entregable que se duplica en la hoja de presupuesto
  ya trae esas órdenes, y se quitan las que no interesan.

### RF-10 — Nota libre por entregable

El sistema debe permitir escribir una nota opcional de hasta 140 caracteres en cada
entregable.

- **Aceptación:** dos entregables del mismo tipo pueden tener notas distintas, y cada una
  se conserva en el suyo. Una nota de 140 caracteres se acepta entera; no se puede
  escribir un carácter más.
- **Traza:** Sirve a: JTBD-2.
- **Motivo:** la nota es breve y aparece en cada línea del presupuesto, que tiene que
  caber en una página (RNF-4). El límite lo elige el diseñador.

### RF-11 — Quitar un entregable

El sistema debe permitir quitar un entregable de un encargo. Con él desaparecen su
estimación y su entrada en el presupuesto. Si el entregable tiene horas, el sistema
debe pedir confirmación antes de quitarlo.

- **Aceptación:** al quitar un entregable de 100 € sin IVA, el subtotal baja 100 €. Al
  quitar un entregable con horas se pide confirmación, y si se cancela, sigue con sus
  horas; uno sin horas se quita sin preguntar.
- **Traza:** Sirve a: JTBD-4.
- **Motivo:** quitarlo borra su estimación, y no hay forma de deshacerlo.

### RF-12 — Elegir la documentación que debe aportar el cliente

El sistema debe permitir añadir a un encargo tipos de documentación del catálogo, y
quitarlos. Cada tipo aparece como mucho una vez. Los tipos aparecen siempre en el orden
que tenían en el catálogo al añadirse, en la herramienta y en el contrato, sea cual sea
el orden en que se añadieron.

- **Aceptación:** un tipo ya añadido no se puede añadir otra vez, y uno quitado deja de
  aparecer en el encargo. Si se añaden por este orden los esquemas de puertas y
  ventanas, el plano de alzado y el plano de planta, aparecen en el orden del catálogo
  (planta, alzado, puertas y ventanas) en el encargo y en la cláusula de documentación
  del contrato.
- **Traza:** Sirve a: JTBD-1, JTBD-2.
- **Motivo:** cada tipo aparece una sola vez, y el catálogo ya sigue un orden lógico
  (planos, materiales y esquemas de elementos). Se toma el orden del momento de añadirse
  para que un cambio en el catálogo no altere un encargo ya preparado (RF-39).

### RF-13 — Marcar el encargo como urgente

El sistema debe permitir marcar y desmarcar un encargo como urgente.

- **Aceptación:** la marca se conserva al cerrar y volver a abrir el encargo, y se puede
  quitar.
- **Traza:** Sirve a: JTBD-2.

### Estimación y cálculos

### RF-14 — Estimar un entregable por órdenes de trabajo

El sistema debe permitir añadir a un entregable cualquier orden de trabajo del catálogo,
de cualquier categoría, con un número de horas que admite hasta 2 decimales, y cambiar
después esas horas. Las categorías no se pueden estimar. Una misma orden no puede estar
dos veces en un mismo entregable.

- **Aceptación:** a un mismo entregable se le pueden añadir 130-102 con 0,2 horas y
  140-110 con 8 horas, y cambiar las de la 140-110 a 7 horas. No se puede añadir la 140
  (categoría), no se aceptan horas negativas, y si el entregable ya tiene la 140-110 no
  se puede añadir otra vez.
- **Traza:** Sirve a: JTBD-3.

### RF-42 — Quitar una orden de un entregable

El sistema debe permitir quitar una orden de trabajo de un entregable. Con ella
desaparecen sus horas y su importe.

- **Aceptación:** al quitar de un entregable la 140-109 con 0,2 horas a 22 €/h, el
  importe del entregable baja 4,40 € y el total de horas baja 0,2. Si ningún otro
  entregable del encargo tenía esa orden, al volver a añadirla toma la tarifa del
  catálogo (RF-39).
- **Traza:** Sirve a: JTBD-3, JTBD-4. Habilitador de RF-41.

### RF-15 — Importe de cada orden

El sistema debe calcular el importe de cada orden como horas × tarifa, redondeado al
céntimo con la regla de RF-17 (el medio céntimo hacia arriba). Por defecto, la tarifa es
la del catálogo.

- **Aceptación:** 0,7 horas de una orden a 22 €/h dan 15,40 €. 0,33 horas a 22,50 €/h dan
  7,43 € (7,425).
- **Traza:** Sirve a: JTBD-3. Principio: Lo que se puede calcular, se calcula.

### RF-16 — Cambiar la tarifa de una orden en un encargo (Should)

El sistema debe permitir cambiar la tarifa de una orden dentro de un encargo, sin que
cambie el catálogo ni los demás encargos. La tarifa es un importe por hora mayor o igual
que 0, con hasta 2 decimales. El cambio se aplica a esa orden en todos los
entregables del encargo, aunque se haga desde uno solo, y a los entregables a los que
se añada después.

- **Aceptación:** un encargo tiene la 140-100 a 22 €/h en dos entregables. Al cambiar su
  tarifa a 30 €/h en uno de ellos, los dos pasan a 30 €/h y el encargo recalcula sus
  importes; si después se añade la 140-100 a un tercer entregable, entra a 30 €/h. Otro
  encargo con la misma orden sigue a 22 €/h. Una tarifa negativa o con más de 2
  decimales no se acepta, y la orden conserva la anterior; una de 0 €/h se acepta. Si se
  quita la 140-100 de los tres entregables y se vuelve a añadir, entra a 22 €/h.
- **Traza:** Sirve a: JTBD-3.

### RF-17 — Importes del presupuesto

El sistema debe calcular:

- el importe de cada entregable, que es la suma de los importes ya redondeados de sus
  órdenes (RF-15);
- el subtotal, que es la suma de los entregables;
- si el encargo es urgente, el recargo por urgencia (RF-37);
- el IVA, al 21 % del subtotal más el recargo;
- el total, que es el subtotal más el recargo más el IVA;
- el anticipo, al 50 % del total;
- el último pago, que es el total menos el anticipo.

El recargo, el IVA y el anticipo se redondean al céntimo, y el medio céntimo hacia
arriba. Todo se recalcula en cuanto se confirma un cambio de cualquier dato (RNF-7), sin
ningún paso adicional: no hay que pedir que se recalcule ni que se guarde.

- **Aceptación:** con un subtotal de 370,40 € salen IVA 77,78 €, total 448,18 €,
  anticipo 224,09 € y último pago 224,09 €, que son los datos del contrato 20240024.
  Con un subtotal de 102,50 € salen IVA 21,53 € (21,525), total 124,03 €, anticipo
  62,02 € (62,015) y último pago 62,01 €. Anticipo y último pago siempre suman el total
  exacto. Para un encargo urgente, ver RF-37.
- **Traza:** Sirve a: JTBD-3. Principio: Lo que se puede calcular, se calcula.

### RF-18 — Plazo de realización

El sistema debe calcular el plazo de realización como el total de horas del encargo
dividido entre 8 y redondeado hacia arriba, expresado en días laborables. En un encargo
urgente se puede sustituir por un valor manual (RF-38).

- **Aceptación:** 33,2 h dan 5 días laborables, 32 h dan 4 y un encargo sin horas da 0.
- **Traza:** Sirve a: JTBD-3. Principio: Lo que se puede calcular, se calcula.
- **Motivo:** un plazo de 0 días nunca llega al contrato, porque para generar el PDF
  cada entregable debe tener más de 0 horas (RF-22).

### RF-19 — Plazo de cambios calculado

El sistema debe calcular el plazo de cambios como el doble del de realización, o cero si
el encargo es urgente.

- **Aceptación:** con 5 días de realización salen 10 días. Al marcar el encargo como
  urgente pasa a 0, y al desmarcarlo vuelve a 10.
- **Traza:** Sirve a: JTBD-2, JTBD-3.

### RF-20 — Ajustar a mano el plazo de cambios (Should)

En un encargo no urgente, el sistema debe permitir sustituir el plazo de cambios
calculado por un valor manual, un número entero de días laborables mayor o igual que 1,
y volver al automático. Mientras está en automático, se
recalcula al momento cada vez que cambian las horas o la urgencia. Si se pone un valor
manual, se queda fijo hasta que el diseñador vuelva al automático, y en ese momento se
recalcula. Un valor manual menor que el plazo de realización se acepta y se mantiene,
pero impide generar el PDF (RF-22). Marcar el encargo como urgente no borra el valor
manual: mientras es urgente el plazo de cambios es 0, y al desmarcarlo vuelve el valor
manual.

- **Aceptación:** en automático, al pasar de 4 a 5 días de realización, el plazo pasa de
  8 a 10 días. Con un valor manual de 7 días, al añadir horas el plazo sigue en 7, y al
  volver al automático sale el doble del de realización. En un encargo urgente no se
  puede poner un valor manual. Con un valor manual de 7 días, al marcar urgente pasa a 0
  y al desmarcarlo vuelve a 7. Un valor de 0 días, negativo o con decimales no se
  acepta, y el plazo conserva el anterior. El mínimo solo se aplica al valor manual: en
  automático, un encargo sin horas tiene 0 días de cambios (RF-18, RF-19).
- **Traza:** Sirve a: JTBD-4.

### RF-21 — Desglose de la estimación

El sistema debe mostrar, para cada entregable, sus órdenes con código, descripción,
horas, tarifa e importe, y el importe del entregable. Para el encargo debe mostrar el
total de horas, los plazos, el subtotal, el recargo por urgencia si lo hay, el IVA, el
total y los pagos. Las órdenes de cada entregable aparecen siempre según su lugar en el
catálogo (RF-39), sea cual sea el orden en que se añadieron.

- **Aceptación:** todos esos datos se pueden ver dentro del propio encargo, sin generar
  el PDF. Si a una «Perspectiva peatonal interior» con sus órdenes habituales se le
  añaden la 150-102 y después la 130-102, la 130-102 aparece la primera y la 150-102 la
  última. Si en el fichero del catálogo se pone la 140-102 antes que la 140-101 y se
  reinicia, un encargo nuevo con una «Perspectiva peatonal interior» muestra la 140-102
  antes que la 140-101.
- **Traza:** Sirve a: JTBD-3.
- **Motivo:** el catálogo que trae la herramienta sigue el orden de la hoja de presupuesto,
  y así una orden quitada y vuelta a añadir recupera su sitio. Si el diseñador reordena su
  catálogo, el desglose sigue el orden que él ha elegido.

### RF-37 — Recargo por urgencia

Si el encargo es urgente, el sistema debe calcular un recargo por urgencia del 50 % del
subtotal, redondeado como dice RF-17. Si no es urgente, no hay recargo.

- **Aceptación:** el encargo 20240024 marcado como urgente da subtotal 370,40 €, recargo
  185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €. Al
  desmarcarlo, el recargo desaparece y vuelven a salir los importes de RF-17.
- **Traza:** Sirve a: JTBD-2, JTBD-3. Principio: Lo que se puede calcular, se calcula.
- **Motivo:** la cláusula de urgencias de las condiciones generales dice que un servicio
  urgente implica un encarecimiento notable de la tarifa. En el sector, el recargo
  habitual es un porcentaje del precio en plazo normal. `[SUPUESTO]` El 50 % lo eligió
  el diseñador como un valor razonable, sin una fuente del sector.

### RF-38 — Ajustar a mano el plazo de realización de un encargo urgente

En un encargo urgente, el sistema debe permitir sustituir el plazo de realización
calculado por un valor manual, un número entero de días laborables mayor o igual que 1,
y volver al calculado. El valor manual se queda fijo aunque cambien las horas, hasta que
el diseñador vuelva al calculado, y en ese momento sale de las horas que haya. En un
encargo no urgente no se puede. Desmarcar urgente no borra el valor manual: mientras no
es urgente se usa el calculado, y al volver a marcarlo vuelve el valor manual.

- **Aceptación:** un encargo urgente de 33,2 h muestra 5 días; con un valor manual de 3
  días, el contrato muestra 3 días laborables. Con ese valor manual, al bajar de 33,2 a
  32 h el plazo sigue en 3, y al volver al calculado muestra 4. En un encargo no urgente
  no se puede poner un valor manual. Con un valor manual de 3 días, al desmarcar urgente
  muestra los 5 calculados y al volver a marcarlo vuelve a 3. Un valor de 0 días, negativo
  o con decimales no se acepta, y el plazo conserva el anterior.
- **Traza:** Sirve a: JTBD-2.
- **Motivo:** que un encargo sea urgente no cambia sus horas; lo que cambia es cuántas
  horas al día dedica el diseñador, y eso depende de su carga de trabajo y de su
  situación. El valor manual es el plazo acordado con el cliente, y por eso no cambia sin
  que el diseñador lo decida.

### Contrato en PDF

### RF-22 — Comprobar que el encargo está completo antes de generar

El sistema debe generar el PDF solo si el encargo tiene nombre del cliente, nombre del
proyecto, fecha de comienzo, al menos un entregable, al menos un tipo de documentación y
más de 0 horas en cada entregable, y si la fecha de comienzo no es anterior a la fecha
del contrato, que es la del día de la generación (RF-29). Tampoco debe generarlo mientras
en la página del encargo haya un dato no válido sin corregir. Si el encargo no es
urgente, tampoco debe generarlo cuando el plazo de cambios sea menor que el de
realización. Si no se cumple algo, debe indicar qué falla.

- **Aceptación:** si a un encargo solo le falta la documentación, no se genera el PDF y
  el aviso dice exactamente que falta la documentación. Si la fecha de comienzo es
  anterior al día de hoy, no se genera el PDF y el aviso dice que la fecha de comienzo
  es anterior a la fecha del contrato. Si es el mismo día, se genera. Si en un encargo
  completo se escribe «31/02/2027» en la fecha de comienzo, no se genera el PDF y el aviso
  dice que hay que corregir esa fecha. Con 5 días de realización y un plazo de cambios
  manual de 4, no se genera el PDF y el aviso dice que el plazo de cambios es menor que el
  de realización; con un valor manual de 5, se genera. Ese mismo encargo, con el valor
  manual de 4 y marcado como urgente, se genera.
- **Traza:** Sirve a: JTBD-2.
- **Motivo:** un dato no válido no se guarda, así que el contrato saldría con el valor
  anterior y no con lo que el diseñador ve en pantalla. Un plazo de cambios puesto a mano
  no crece con las horas (RF-20), y el contrato podría dar menos días para pedir cambios
  que para hacer el trabajo.

### RF-23 — Generar el contrato en PDF

El sistema debe permitir generar el contrato del encargo como un fichero PDF, que queda
guardado automáticamente en el directorio de salida del equipo del diseñador con el
nombre «<número> - <cliente>.pdf». Los caracteres del nombre del cliente que no valen en
un nombre de fichero, que son `/ \ : * ? " < > |`, se sustituyen por «-». Si el nombre es
demasiado largo para un fichero, se recorta el cliente. Si ya existe un PDF con ese
nombre, se sobrescribe. Si el PDF anterior del encargo tenía otro nombre, porque cambió el
cliente, se borra, para que en el directorio de salida quede solo el último PDF de cada
encargo. Después, el diseñador puede copiarlo donde quiera, fuera de la herramienta.

- **Aceptación:** con el encargo 20260025 del cliente «Interiorismos García», al generar
  el PDF queda en el directorio de salida el fichero «20260025 - Interiorismos
  García.pdf», accesible fuera de la herramienta. Si se genera otra vez, ese mismo
  fichero se sustituye por el nuevo. Si se cambia el cliente a «García Interiorismo» y
  se genera otra vez, queda solo «20260025 - García Interiorismo.pdf». Con el cliente
  «Pérez/Hijos», el fichero se llama «20260025 - Pérez-Hijos.pdf», y con «Estudio:
  Norte?», «20260025 - Estudio- Norte-.pdf». Con un cliente de 300 letras, el nombre del
  fichero empieza por «20260025 - », sigue con el principio del cliente y acaba en «.pdf».
  En los tres casos, el contrato muestra el cliente tal como se escribió.
- **Traza:** Sirve a: JTBD-1.
- **Motivo:** el PDF se envía a clientes que pueden usar Windows, donde hay más caracteres
  no válidos que en Linux.

### RF-24 — Datos del encargo y del diseñador en el contrato

El contrato debe mostrar, en los mismos sitios que la plantilla actual, el texto fijo de
la plantilla con estos datos del encargo y del diseñador:

- cliente, proyecto, número y fecha del contrato;
- importe total, anticipo y último pago;
- fecha de comienzo;
- plazo de realización y, si el encargo no es urgente, plazo de cambios;
- validez del presupuesto;
- nombre, email e IBAN del diseñador.

El texto fijo que acompaña a cada plazo debe concordar con su número de días.

El contrato debe llevar en la cabecera el logotipo de 3DMagister de la plantilla actual,
que es fijo.

- **Aceptación:** en un PDF generado no queda ningún dato sin sustituir, y cada uno
  coincide con el del encargo o con el del diseñador. Con un plazo de realización de un
  día, el contrato dice «1 día laborable, que empezará a contar»; con uno de 5, «5 días
  laborables, que empezarán a contar».
- **Traza:** Sirve a: JTBD-1, JTBD-2.

### RF-25 — Entregables en el contrato

La cláusula de entregables debe listar cada entregable del encargo con la descripción
completa de su tipo, seguida de su nota si la tiene.

- **Aceptación:** con 3 entregables, la cláusula contiene 3 elementos, y el que tiene
  nota la muestra al final.
- **Traza:** Sirve a: JTBD-1, JTBD-2.

### RF-26 — Documentación en el contrato

La cláusula de documentación requerida debe listar la descripción completa de cada
tipo de documentación del encargo.

- **Aceptación:** con 2 tipos elegidos, la cláusula contiene exactamente esos 2.
- **Traza:** Sirve a: JTBD-1, JTBD-2.

### RF-27 — Cláusulas según la urgencia

Si el encargo es urgente, las condiciones particulares del contrato deben incluir la
cláusula «Urgencias» y omitir el párrafo del plazo de cambios. Si no lo es, deben incluir
ese párrafo y no la cláusula. El resto del texto fijo es igual en los dos casos.

- **Aceptación:** en un encargo no urgente, las condiciones particulares no tienen la
  cláusula «Urgencias» y dicen el plazo de cambios. En uno urgente, tienen la cláusula y
  no el párrafo que empieza por «El tiempo para cambios es de». En los dos se mantienen el
  título «Tiempo del servicio y de cambios», la referencia a «tiempo del servicio y
  cambios» de la cláusula «Servicio contratado» y la cláusula «Urgencias» de las
  condiciones generales.
- **Traza:** Sirve a: JTBD-2.
- **Motivo:** el contrato 20240024 no era urgente y salió con la cláusula de urgencias.
  El título y la referencia nombran los cambios, pero no dan ningún plazo, y la cláusula
  «Urgencias» deja claro que no se aceptan. Las condiciones generales son genéricas:
  explican toda la prestación del servicio, y por eso su cláusula «Urgencias» sale
  siempre.

### RF-28 — Presupuesto simplificado en el contrato

El contrato debe incluir un presupuesto con una línea por entregable, el subtotal, el
recargo por urgencia si el encargo es urgente, el IVA, el total, el anticipo, el último
pago, el plazo de realización y, si el encargo no es urgente, el plazo de cambios. Cada
línea muestra el nombre corto del tipo de entregable seguido de su nota, separados por un
punto, y el importe sin IVA. Las líneas van bajo las cabeceras «Concepto» e «Importe», y
los importes que siguen se titulan «Subtotal», «IVA (21 %)» y «Total». Las filas de
pagos y plazos se titulan «Anticipo», «Último pago», «Plazo de realización» y «Plazo de
cambios». No debe mostrar códigos ni órdenes de trabajo, horas ni tarifas. La línea del
recargo se titula «Recargo por urgencia (50 %)».

- **Aceptación:** con 3 entregables, el presupuesto tiene 3 líneas, la suma de sus
  importes es el subtotal y no aparece ningún código de orden de trabajo. Un entregable
  «Perspectiva peatonal interior» con la nota «Vista de zona de baño» aparece como
  «Perspectiva peatonal interior. Vista de zona de baño». Las cabeceras, los importes y las
  filas de pagos y plazos llevan esos títulos. En un encargo urgente, el presupuesto no
  muestra la línea del plazo de cambios y muestra la del recargo; en uno no urgente, no
  muestra la del recargo.
- **Traza:** Sirve a: JTBD-1, JTBD-2.

### RF-29 — Fecha y validez del contrato

Cada vez que se genera el PDF, el sistema debe usar como fecha del contrato el día de la
generación, y como validez del presupuesto esa fecha más 30 días.

- **Aceptación:** un PDF generado el 01/02/2026 muestra validez hasta el 03/03/2026. Si
  se vuelve a generar el 10/02/2026, muestra fecha 10/02/2026 y validez hasta el
  12/03/2026.
- **Traza:** Sirve a: JTBD-4. Principio: Lo que se puede calcular, se calcula.

### RF-30 — Firma en el contrato

El contrato debe incluir la imagen de la firma del diseñador en el apartado de
conformidad. Si los datos del diseñador que se usan no tienen imagen de firma, el
sistema no debe generar el PDF y debe indicarlo.

- **Aceptación:** con la forma documentada de arrancar y sin configurar nada, el PDF
  muestra la firma de ejemplo (RF-33). Con unos datos propios sin firma, no se genera el
  PDF y aparece un aviso que lo explica.
- **Traza:** Sirve a: JTBD-1.

### RF-31 — Volver a generar después de editar

El sistema debe permitir generar el PDF de nuevo en cualquier momento mientras el
encargo está en preparación, y el resultado debe reflejar los datos del encargo en ese
momento.

- **Aceptación:** si se cambian las horas de un encargo con PDF ya generado y se genera
  de nuevo, el PDF nuevo muestra los importes nuevos.
- **Traza:** Sirve a: JTBD-4.

### Catálogos y configuración

### RF-32 — Catálogos cargados

El sistema debe incluir, cargados con el contenido actual de las plantillas:

- los 8 tipos de entregable, cada uno con su descripción completa, un nombre corto y su
  lista de órdenes habituales (hoy, de la 140-100 a la 140-111 en todos). El nombre
  corto es el principio de la descripción, hasta «a una resolución»;
- los 6 tipos de documentación;
- las 29 órdenes de trabajo, cada una con un código único, descripción y tarifa,
  agrupadas en sus 7 categorías.

- **Aceptación:** los tres catálogos se pueden usar desde el primer arranque, su
  contenido coincide con el de `docs/flujo actual/` y no hay dos órdenes con el mismo
  código. Hay dos excepciones: los nombres cortos, que las plantillas no tienen, y la
  descripción de la «Perspectiva peatonal interior con iluminación artificial
  nocturna», que en la plantilla dice «*JPG» y en el catálogo dice «*.JPG», como las
  demás. El nombre corto de la «Perspectiva peatonal exterior con iluminación diurna»
  es «Perspectiva peatonal exterior con iluminación diurna».
- **Traza:** Habilitador de RF-9, RF-12, RF-14, RF-41.
- **Motivo:** la plantilla de tipos de entregable no tiene nombres cortos, y la errata
  llegaría al contrato.

### RF-33 — Datos del diseñador y catálogos configurables por fichero

El sistema debe tomar de ficheros que se pueden editar fuera de la herramienta el
nombre, el email, el IBAN y la firma del diseñador, y los catálogos, incluidos la
descripción, el nombre corto y las órdenes habituales de cada tipo de entregable. El
repositorio incluye un fichero con datos del diseñador de ejemplo (nombre, email e IBAN
ficticios) y una imagen de firma de ejemplo, que la herramienta usa si no se le indican
otros, para que funcione a la primera. Los datos reales del diseñador se configuran en
ficheros propios, fuera del repositorio.

- **Aceptación:** al arrancar la herramienta de la forma documentada sin configurar
  nada, se puede generar un PDF completo con los datos y la firma de ejemplo. Si se
  cambian el nombre, el email y el IBAN en su fichero desde el equipo del diseñador,
  cualquier PDF generado después de reiniciar la herramienta muestra los tres nuevos. Si
  se cambia el nombre corto de un tipo de entregable, lo muestran los entregables de ese
  tipo que se añadan después; los ya añadidos conservan el anterior (RF-39).
- **Traza:** Habilitador de RF-24, RF-28, RF-30, RF-32, RF-41.

### RF-39 — Los encargos conservan los valores del catálogo

Al añadir un entregable o un tipo de documentación a un encargo, el sistema debe tomar
sus textos del catálogo en ese momento. Cuando una orden de trabajo entra por primera
vez en un encargo, debe tomar su descripción y su tarifa del catálogo en ese momento, y
quedan fijadas para ese encargo: si se añade la misma orden a otro entregable del
encargo, entra con la descripción y la tarifa fijadas, o con la negociada si se cambió
(RF-16). Si se quita esa orden de todos los entregables del encargo, lo fijado se
olvida, también la tarifa negociada, y si vuelve a entrar toma otra vez los valores del
catálogo. Cambiar o borrar
después algo del catálogo no cambia lo que ya se había añadido. El lugar de una orden en
el catálogo es la excepción: se pone al día en el encargo al añadir un entregable con esa
orden, o al añadir esa orden a un entregable, sin tocar sus horas, y no cambia ningún
importe. Los datos del diseñador
no se conservan: se toman siempre del fichero actual (RF-33).

- **Aceptación:** un encargo tiene la orden 140-100 a 22 €/h. Se cambia su tarifa a 25
  €/h en el fichero y se reinicia: esa orden sigue a 22 €/h en ese encargo, y si se
  añade la 140-100 a otro entregable del mismo encargo, entra también a 22 €/h. Si se
  quita de todos sus entregables y se vuelve a añadir, entra a 25 €/h. Si se borra del
  catálogo un tipo de entregable que usa un encargo, ese encargo conserva el
  entregable con su descripción y genera el PDF igual.
- **Traza:** Sirve a: JTBD-2. Habilitador de RF-40.
- **Motivo:** olvidar lo fijado es la opción más sencilla. Al volver a añadir la orden,
  su tarifa se ve en el desglose (RF-21), y quitar un entregable con horas ya pide
  confirmación.

### Requisitos negativos

### RF-34 — No editar las cláusulas

El sistema no debe permitir modificar el texto de ninguna cláusula del contrato para un
encargo.

- **Aceptación:** no hay forma, desde la herramienta, de cambiar el texto fijo de un
  contrato.
- **Traza:** Principio: Se elige, no se redacta.

### RF-35 — No escribir a mano lo calculado

El sistema no debe permitir escribir a mano los importes, el recargo por urgencia, el
IVA, los pagos, el plazo de realización de un encargo no urgente, el número de contrato,
la fecha del contrato ni la validez.

- **Aceptación:** ninguno de esos valores se puede editar directamente. Solo cambian a
  través de los datos de los que se calculan.
- **Traza:** Principio: Lo que se puede calcular, se calcula.

### RF-36 — No enviar la oferta

El sistema no debe enviar correos ni generar enlaces para compartir la oferta.

- **Aceptación:** la herramienta no ofrece ninguna forma de enviar o compartir el
  contrato.
- **Traza:** Principio: El envío es cosa del diseñador.

## 7. Requisitos no funcionales

### RNF-1 — Tiempo de preparación de una oferta

- **Atributo:** eficiencia.
- **Métrica:** minutos desde que se crea el encargo hasta tener el PDF guardado, con el
  cronómetro parado como en M-1: desde que se empiezan a poner las órdenes del primer
  entregable hasta que están puestas todas las horas, después de añadir todos los
  entregables.
- **Umbral:** 10 minutos o menos.
- **Condición:** el encargo 20240024 (3 entregables y unas 30 órdenes), con sus órdenes y
  horas, para que la prueba se pueda repetir.
- **Cómo se mide:** con cronómetro, rehaciendo el 20240024 en la herramienta.
- **Aplica a:** RF-1 a RF-31.
- **Motivo:** hoy cuesta 53 minutos, medidos con la misma pausa (sección 1, línea base
  de M-1).

### RNF-2 — Uso sin instrucciones

- **Atributo:** facilidad de aprendizaje.
- **Métrica:** número de veces que hay que consultar documentación para completar el
  recorrido.
- **Umbral:** 0.
- **Condición:** tras un mes sin preparar ofertas con ella, o la primera vez que se usa.
- **Cómo se mide:** el diseñador completa sin abrir ninguna documentación la oferta de
  M-1 que va tras un mes sin preparar ofertas con la herramienta. Si un evaluador la
  prueba en su papel, también cuenta su primera vez.
- **Aplica a:** todos.

### RNF-3 — Exactitud de los cálculos

- **Atributo:** exactitud.
- **Métrica:** diferencias en céntimos y en días respecto a los contratos de referencia.
- **Umbral:** 0.
- **Condición:** se rehacen los encargos 20230023 y 20240024 con sus mismas horas y
  tarifas. Las órdenes de maqueta y mobiliario se cargan a un entregable.
- **Cómo se mide:** se comparan los totales, el IVA, los pagos, el plazo de realización
  y el plazo de cambios con los PDF originales. El plazo de trabajo adicional del
  20230023 no se compara, porque ya no existe.
- **Aplica a:** RF-15 a RF-19.

### RNF-4 — Presentación del PDF

- **Atributo:** calidad de presentación.
- **Métrica:** número de defectos de maquetación: el presupuesto partido entre dos
  páginas, el apartado «Conformidad» (su título, su texto, la firma y los nombres del
  cliente y del diseñador) partido entre dos páginas, texto fuera de los márgenes, o un
  título de cláusula solo al final de una página.
- **Umbral:** 0.
- **Condición:** encargos de 1 a 10 entregables, con notas de hasta 140 caracteres.
- **Cómo se mide:** revisión visual de PDF generados con esas combinaciones.
- **Aplica a:** RF-23 a RF-30.
- **Motivo:** hoy hay que recolocar a mano el presupuesto incrustado.

### RNF-5 — Rapidez de respuesta

- **Atributo:** rapidez.
- **Métrica:** tiempo desde que se confirma un cambio (RNF-7) hasta que se ven los
  totales actualizados, y tiempo hasta tener el PDF.
- **Umbral:** 1 segundo o menos para recalcular y 10 segundos o menos para generar el
  PDF.
- **Condición:** un encargo con 10 entregables y 12 órdenes en cada uno.
- **Cómo se mide:** con cronómetro, en la máquina donde se ejecute.
- **Aplica a:** RF-17 a RF-21 y RF-23.

### RNF-6 — Capacidad de la lista

- **Atributo:** capacidad.
- **Métrica:** tiempo hasta ver la lista de encargos completa.
- **Umbral:** 2 segundos o menos.
- **Condición:** 500 encargos.
- **Cómo se mide:** con cronómetro y 500 encargos de prueba cargados.
- **Aplica a:** RF-5.
- **Motivo:** con el negocio en marcha el volumen sería mayor que el de los ejercicios
  (sección 1).

### RNF-7 — Conservación de los datos

- **Atributo:** durabilidad.
- **Métrica:** cambios confirmados perdidos. Un cambio queda confirmado al salir del
  campo donde se escribe, o al elegir una opción, añadir o quitar algo.
- **Umbral:** 0 cambios confirmados perdidos. Cada cambio se guarda automáticamente, sin
  acción del diseñador. Lo que se está escribiendo en un campo en el momento del cierre
  se puede perder. Un cambio confirmado solo sustituye el dato que cambia: con el encargo
  abierto en dos ventanas, no deshace lo que se confirmó en la otra en otros datos. Si
  las dos cambian el mismo dato, vale el último cambio confirmado.
- **Condición:** cierre inesperado de la herramienta o apagado del equipo, con la
  herramienta arrancada de la forma documentada, que siempre guarda los datos en un
  directorio del equipo. Arrancarla sin ese directorio es un modo de demostración en el
  que se acepta perder los datos.
- **Cómo se mide:** se hacen cambios, se fuerza el cierre y se comprueba al volver a
  abrir.
- **Aplica a:** RF-4.

### RNF-8 — Sin acceso desde internet

- **Atributo:** privacidad.
- **Métrica:** intentos de abrir la herramienta desde fuera de la red local del
  diseñador que lo consiguen.
- **Umbral:** 0.
- **Condición:** la herramienta arrancada de la forma documentada en el equipo del
  diseñador. No se exige impedir el acceso desde otros equipos de la misma red local.
- **Cómo se mide:** con la herramienta arrancada, intentar abrirla desde un dispositivo
  fuera de la red local, por ejemplo un móvil con datos móviles.
- **Aplica a:** todos.
- **Motivo:** lo que se evita es una web pública. En el MVP las ofertas son simuladas y
  hay un solo usuario. Antes de usarla con clientes reales hay que revisarlo (PA-6).

### RNF-9 — Pantalla de ordenador

- **Atributo:** adaptación al dispositivo.
- **Métrica:** si el recorrido completo se puede hacer sin desplazamiento horizontal.
- **Umbral:** sí.
- **Condición:** pantalla de ordenador de 1366 × 768 o mayor.
- **Cómo se mide:** recorrido completo a esa resolución.
- **Aplica a:** todos.

### RNF-10 — Idioma y formatos

- **Atributo:** localización.
- **Métrica:** textos y formatos que no están en castellano o en formato español.
- **Umbral:** 0. La interfaz y el contrato van en castellano, los importes como
  «1.234,56 €» y las fechas como «dd/mm/aaaa».
- **Condición:** toda la interfaz y todo el PDF.
- **Cómo se mide:** revisión visual.
- **Aplica a:** todos.

### RNF-11 — Puesta en marcha

- **Atributo:** facilidad de instalación.
- **Métrica:** minutos desde que se clona el repositorio hasta tener la herramienta
  funcionando, y servicios externos necesarios.
- **Umbral:** 15 minutos o menos, y 0 servicios externos.
- **Condición:** un ordenador limpio con Linux y Docker, siguiendo solo el README. La
  forma documentada de arrancar guarda los datos y los PDF generados en directorios del
  equipo.
- **Cómo se mide:** una persona distinta del diseñador lo pone en marcha con cronómetro.
- **Aplica a:** todos.
- **Motivo:** los evaluadores tienen que poder arrancarla en su propia máquina.

## 8. Métricas de éxito

**Límite de estas métricas.** M-1 y M-2 validan la herramienta con ofertas simuladas. La
apuesta en uso real, con clientes reales, queda sin validar hasta recuperar las entradas
del presupuesto que no son entregables (PA-6).

### M-1 — Preparar una oferta deja de costar casi una hora

- **Mide:** JTBD-1
- **Definición:** minutos desde que se crea el encargo hasta tener el PDF listo para
  enviar, contando las correcciones. El cronómetro se para al empezar a poner las
  órdenes en el primer entregable y se reanuda cuando están puestas todas las horas.
  Si al corregir se vuelven a tocar órdenes u horas, también se para mientras se hace.
  Cuenta duplicar el bloque de cada entregable en LibreOffice, que trae las órdenes
  habituales de su categoría, o añadir el entregable en la herramienta, que trae las
  de su tipo (RF-41). Escribir las horas, quitar las órdenes que sobran y añadir las
  que faltan queda dentro de la pausa en los dos flujos. Con la herramienta se añaden
  todos los entregables, con sus notas, antes de empezar a poner las órdenes del
  primero, igual que en LibreOffice se duplican todos los bloques antes de estimar; así,
  dentro de la pausa solo se ponen órdenes y horas, en los dos flujos. Termina cuando el
  PDF está listo para enviar: revisado y sin nada que cambiar. Si al revisarlo hay que
  corregir algo en la herramienta y volver a generarlo, ese tiempo cuenta. Los retoques
  fuera de la herramienta no cuentan aquí, porque los cuenta M-2. Si para atender la
  oferta que se mide hay que editar un fichero del catálogo, el tiempo de editarlo y
  reiniciar la herramienta cuenta, aunque se haga con el cronómetro parado por las
  órdenes y las horas.
- **Población:** el diseñador, preparando 4 ofertas nuevas `[SUPUESTO]`. Cada una sale
  de una petición escrita en texto libre antes de preparar la oferta, sin entregables,
  órdenes ni horas decididas de antemano. Las 4 peticiones las escriben otras personas,
  no el diseñador. Una es la petición de la línea base, que se repite con la
  herramienta; las otras 3 se preparan solo con la herramienta. Si no se consiguen
  peticiones de otras personas, las que falten las escribe el diseñador a partir de los
  contratos del registro que no tienen ejemplo completo (no del 20230023 ni del
  20240024), como las habría hecho aquel cliente. Cada medición apunta quién escribió la
  petición. Si el umbral objetivo solo se alcanza con las peticiones del diseñador, porque
  la media de las escritas por otras personas no lo alcanza, M-1 se trata como si cayera
  entre los umbrales.
- **Ventana temporal:** desde que el MVP esté terminado hasta abril de 2027, con al
  menos 2 semanas entre una oferta y la siguiente, y al menos una oferta tras un mes sin
  usar la herramienta `[SUPUESTO]`. «Sin usar la herramienta» es sin preparar ofertas
  con ella: construirla, corregirla o probarla no cuenta como uso, porque no ejercita el
  recorrido de preparar una oferta. En las mediciones se apunta la fecha de la oferta
  anterior.
- **Línea base:** antes de empezar a construir, el diseñador prepara con el proceso
  actual de LibreOffice una oferta a partir de una petición escrita por otra persona,
  documentada con detalle y versionada en el repositorio (PA-3). Se miden dos tiempos:
  con la pausa de la definición y total, sin pausas. Medida el 26/11/2026: **53
  minutos con pausa y 62 minutos en total** (`docs/prd/mediciones-metricas.md`).
- **Condición adicional:** en la oferta que repite la petición de la línea base, el
  tiempo total con la herramienta no supera el tiempo total en LibreOffice. Si lo
  supera, M-1 no se da por cumplida aunque la media con pausa lo esté. La repetición se
  hace meses después de la línea base y sin consultar su hoja ni su PDF, pero el
  diseñador ya conoce la petición: el sesgo favorece a la herramienta, y se tiene en
  cuenta si la condición se cumple por poco.
- **Umbral objetivo:** media con pausa de las 4 ofertas igual o menor que 1/3 de la línea
  base con pausa, es decir, 17,7 minutos o menos.
- **Umbral de abandono:** media con pausa igual o mayor que 2/3 de la línea base con
  pausa, es decir, ahorrar menos de un tercio del tiempo: 35,3 minutos o más.
- **Comparación por entregable:** si la media de entregables de las 4 ofertas no es
  la de la línea base, se comparan también los minutos con pausa por entregable, con
  los mismos umbrales. Si las dos comparaciones no dan el mismo resultado, M-1 se trata
  como si cayera entre los umbrales.
- **Fuente:** cronómetro manual.
- **Responsable y fecha de revisión:** el diseñador, abril de 2027.
- **Se podrá medir:** hay que tener escritas las 4 peticiones antes de empezar y
  cronometrar, parando durante la estimación; en la oferta repetida se mide además el
  tiempo total. Al dejar fuera ese tiempo, la medida depende menos de lo complejo que
  sea el encargo, pero no deja de depender: añadir los entregables, sus notas y la
  documentación crece con su número. Por eso cada medición apunta su número de
  entregables y de tipos de documentación, y cuántas veces hubo que editar el catálogo
  para atenderla, con su motivo.
- **Supuesto de los catálogos:** si hay que editar el catálogo en 2 o más de las 4
  ofertas, se revisa el supuesto de que los catálogos cubren las variantes (sección 9).
  No es un umbral de abandono.
- **Si cae entre los umbrales:** apuntar en qué paso se va el tiempo, corregirlo y
  repetir la medida con otra oferta.
- **Si llega al abandono:** la herramienta no ahorra tiempo suficiente para justificar
  seguir con ella. No se aborda PA-6, las ofertas se siguen preparando en LibreOffice y
  se documenta en qué pasos se va el tiempo.

### M-2 — Los contratos salen sin retoques

- **Mide:** JTBD-2
- **Definición:** contratos en los que hay que corregir algo fuera de la herramienta
  antes de enviarlos, por ejemplo una cláusula que no aplica, un dato que no coincide con
  el encargo, o un entregable o documento que falta o sobra. Un retoque es una corrección
  para que esa oferta diga lo acordado; no lo es un cambio que el diseñador quiere para
  todos los contratos a partir de entonces (otra redacción, una cláusula nueva, otra
  forma de prestar el servicio), aunque lo haga durante una oferta. Tampoco cuenta como
  retoque añadir lo que el MVP deja fuera a propósito (no-alcance), como separar en su
  propia línea la maqueta o el mobiliario cargados a un entregable: el contrato que
  cumple lo pactado para el MVP es válido tal como sale.
- **Población:** los 4 contratos de M-1.
- **Ventana temporal:** la misma que M-1.
- **Línea base:** 1 de 2 contratos de referencia con error: la cláusula de urgencias en
  el 20240024, que no era urgente. El 20230023 no tiene errores de este tipo. La oferta
  de la línea base de M-1 también necesitó retoques: 3 fechas que salían como un
  número.
- **Umbral objetivo:** 0 de 4.
- **Umbral de abandono:** 2 o más de 4.
- **Fuente:** se revisa cada PDF contra los datos de su encargo y contra la petición con
  sus aclaraciones (`docs/prd/mediciones-metricas.md`). Lo que se corrige dentro de la
  herramienta es una corrección y cuenta en el tiempo de M-1; lo que solo se puede
  corregir fuera es un retoque de M-2.
- **Responsable y fecha de revisión:** el diseñador, abril de 2027.
- **Se podrá medir:** basta una lista de comprobación. RF-24 a RF-28 dicen qué tiene que
  cuadrar, pero cuenta cualquier retoque, aunque su motivo no esté previsto en ningún
  requisito (una petición que los catálogos no cubren, una nota que no cabe, una
  cláusula que no encaja), salvo lo que deja fuera el no-alcance. También cuenta como
  retoque editar un fichero del catálogo o el texto del contrato solo para cubrir lo
  pedido en esa oferta. Si el cambio se queda para las siguientes, no cuenta. La
  pregunta es si la herramienta obligó a corregir algo que con LibreOffice no habría
  hecho falta.
- **Si cae entre los umbrales:** con 1 de 4, corregir la causa y repetir con otra
  oferta.
- **Si llega al abandono:** con 2 o más contratos retocados fuera, elegir no basta y
  hace falta redactar. Cae el principio «se elige, no se redacta» y no se aborda PA-6
  sin replantear antes cómo se editan las cláusulas.

## 9. Restricciones y supuestos

### Restricciones

- **Proyecto final del máster IA4Devs.** Se evaluarán la documentación, el código, la
  funcionalidad, los prompts, el arnés y los tests, así que todo eso tiene que estar en
  el repositorio. Origen: el diseñador.
- **Plazo.** Las métricas se revisan en abril de 2027, así que el MVP tiene que estar
  terminado y las 4 ofertas de M-1 hechas antes de esa fecha. Origen: el diseñador
  (sección 8).
- **Ejecución en local, sin servicios externos, con Docker.** Tiene que funcionar en un
  ordenador Linux limpio siguiendo el README (RNF-11), empaquetada en una imagen Docker
  que se construye desde el propio repositorio (PA-1). Origen: el diseñador, para que
  los evaluadores no dependan de servidores.
- **No hay código ni stack previos.** El stack se decide en el diseño técnico, no en
  este PRD. Origen: el repositorio.
- **Texto del contrato.** El texto fijo del contrato es el de la plantilla actual
  `Contrato renderización arquitectónica.odt`, y el PRD no revisa su contenido legal.
  Origen: `docs/flujo actual/`.
- **Contenido de los catálogos.** Los catálogos y las tarifas salen de las plantillas y
  documentos actuales de `docs/flujo actual/`. Origen: el repositorio.
- **Numeración.** La serie de contratos continúa desde el 20240024. Origen: el registro
  de contratos.
- **Los datos reales del diseñador no van al repositorio.** La firma, el IBAN y el email
  reales se configuran fuera de él; en el repositorio solo hay datos y firma de ejemplo
  (RF-33). Origen: el diseñador, por privacidad, porque el repositorio será público.
- **Una sola persona desarrolla**, con ayuda de Claude Code. Origen: el contexto del
  máster.

### Supuestos

- **Los catálogos, editados por fichero, cubren las variantes que hagan falta**, por
  ejemplo entregables a otra resolución: si es falso, caen el principio «se elige, no se
  redacta», RF-25 y RF-34, y habría que permitir datos variables por entregable.
- **Para validar la apuesta con ofertas simuladas, basta con cargar a un entregable las
  órdenes que no son entregables**, como la maqueta o el mobiliario, indicándolo en la
  nota del entregable cuando haga falta que el cliente lo vea: si es falso, M-1 y M-2
  miden ofertas que no se parecen a las reales. M-2 no lo comprueba, porque no cuenta
  como retoque lo que el MVP deja fuera a propósito. Para clientes reales no basta, y
  hay que recuperar antes esas entradas (no-alcance, PA-6).
- **El texto de las condiciones casi nunca cambia de un encargo a otro:** si es falso,
  caen el principio «se elige, no se redacta» y RF-34.
- **Valores fijos bastan para el MVP** (IVA del 21 %, anticipo del 50 %, recargo por
  urgencia del 50 %, 8 horas por día,
  30 días de validez y 3 cambios): si es falso, cae el no-alcance de los parámetros
  modificables.
- **Con el negocio en marcha, el volumen de encargos sería bastante mayor que el de los
  ejercicios:** si es falso, pierden peso el ahorro de tiempo en el problema (sección 1)
  y RNF-6, y cambia el motivo para dejar fuera el registro de clientes y las búsquedas.
- **Preparar una oferta lleva hoy 30–45 minutos:** **comprobado (26/11/2026): es falso,
  lleva más,** 53 minutos con la pausa de M-1 (PA-3). La línea base de M-1 pasa a ser la
  medida, y sus umbrales se ajustan con ella. El umbral de RNF-1 (10 minutos) se
  mantiene, porque sigue por debajo de un tercio de la línea base.
- **Poner órdenes y horas lleva lo mismo en la herramienta que en la hoja de cálculo:**
  si es falso, la pausa del cronómetro de M-1 y RNF-1 deja fuera una diferencia real
  entre los dos flujos, a favor o en contra de la herramienta. Se comprueba con la
  condición adicional de M-1: el tiempo total de la oferta repetida en los dos flujos.
- **Quien prepara las ofertas de M-1 es el propio constructor de la herramienta**, que
  conoce sus pantallas: si eso hace que tarde menos o se equivoque menos de lo que lo
  haría otra persona, M-1 y M-2 sobrevaloran el resultado. Lo compensan en parte el
  espaciado de las ofertas, que las peticiones las escriban otras personas y RNF-2.
- **4 ofertas espaciadas caben entre el fin del MVP y abril de 2027:** hacen falta unas
  8 semanas desde el fin del MVP. Si el MVP se retrasa, se baja a 3 (unas 6 semanas),
  manteniendo una tras un mes sin preparar ofertas. Si ni siquiera caben 3, la revisión
  de abril se hace con las que haya, siempre que una sea tras un mes sin preparar
  ofertas, y se decide con criterio además de con la cifra, diciendo con cuántas
  ofertas se ha medido. Si ninguna puede ser tras un mes sin preparar ofertas, la
  revisión de abril se hace igual, diciendo que RNF-2 solo se ha medido la primera vez
  que se usa; la oferta tras un mes sin uso se hace en cuanto se pueda, y si en ella
  hay alguna consulta a la documentación, se revisa la decisión de abril.
- **Una cláusula que no aplica puede llevar a malentendidos con el cliente:** si es
  falso, JTBD-2 pierde peso frente a JTBD-1, y M-2 pierde importancia.

## 10. Puntos abiertos

- **PA-1** — Dónde se ejecuta la herramienta. **Resuelto (19/11/2026):** en el ordenador
  personal Linux, empaquetada en una imagen Docker que se construye desde el propio
  repositorio. Construir la imagen y arrancarla basta para tenerla funcionando. Los datos
  persisten entre arranques si se monta un directorio del equipo, y puede haber un script
  que haga toda la secuencia. Nota para el diseño técnico: el directorio de salida de los
  PDF (RF-23) también se monta desde el equipo, para que los ficheros queden fuera del
  contenedor; cómo se indica, y cómo se indican los ficheros de configuración propios
  del diseñador (RF-33), se decide en el diseño técnico, de la forma más sencilla
  posible. Afecta a: RNF-8, RNF-11, RF-23, restricciones. Quién y cuándo: el
  diseñador.
- **PA-2** — Fecha de revisión de las métricas. **Resuelto (19/11/2026):** marzo de
  2027. **Cambiado (21/12/2026):** abril de 2027, para dar margen a la oferta tras un
  mes sin uso (H-51). Afecta a: M-1, M-2.
- **PA-3** — Obtener la línea base real de M-1: pedir a otra persona una petición de
  encargo, documentarla con detalle y versionarla en el repositorio, y preparar con ella
  una oferta en LibreOffice midiendo el tiempo con la pausa de M-1 y el total.
  **Resuelto (26/11/2026):** 53 minutos con pausa y 62 minutos en total, con la
  petición del Encargo 1 de `docs/prd/mediciones-metricas.md`; la hoja y el PDF
  resultantes están en `docs/prd/mediciones/encargo-1/`. Afecta a: M-1, RNF-1,
  supuestos.
- **PA-4** — Definir en un glosario los términos del dominio. **Resuelto (20/11/2026):**
  definidos en `docs/glossary.md`, que manda sobre el significado de los términos.
  Afecta a: todos los RF.
- **PA-5** — Copias de seguridad de los encargos. **Resuelto (19/11/2026):** en el MVP,
  el diseñador hace las copias de seguridad por su cuenta. La herramienta no las hace.
  Afecta a: RNF-7, RF-4.
- **PA-6** — Validar la apuesta con clientes reales. M-1 y M-2 solo usan ofertas
  simuladas, y el MVP no sirve para clientes reales hasta recuperar las entradas del
  presupuesto que no son entregables. Depende de: que M-1 y M-2 no lleguen al
  abandono, y de recuperar esas entradas. Afecta a: sección 8, no-alcance, RNF-8. Quién
  y cuándo: el diseñador, después del MVP, sin fecha.

## Apéndice: Diferencias con el borrador de alcance

- **Nuevo no-usuario, otros diseñadores o negocios:** la herramienta se hace a medida
  del proceso de 3DMagister (sección 2).
- **La estimación admite cualquier orden de trabajo de cualquier categoría:** es la
  forma de cargar a un entregable el trabajo que no es entregable (RF-14).
- **Cambiar la tarifa pasa a Should:** el MVP funciona con la tarifa del catálogo.
- **Nuevo, ajustar a mano el plazo de cambios (Should):** a veces se negocia un plazo
  concreto (JTBD-4, RF-20).
- **Borrar un encargo se queda fuera:** se propuso como Should (RF-3, RF-8), pero en la
  revisión de conjunto se eliminó porque no sirve a ningún job (H-1).
- **Nuevo, guardado automático:** no se pierde ningún cambio (RF-4, RNF-7).
- **Nuevo, la fecha del contrato es la de cada generación del PDF, y la validez avanza
  con ella:** decisión del diseñador (RF-29).
- **Nuevo, nombre corto en cada tipo de entregable, y presupuesto del contrato sin
  códigos de orden:** con órdenes de cualquier categoría, el código ya no significa nada
  (RF-28, RF-32).
- **Nuevo no-alcance, plazo de trabajo adicional:** se quitó del proceso por exceso de
  burocracia.
- **Nuevo no-alcance, cambiar a mano el plazo de realización de un encargo no
  urgente:** sale siempre de las horas; la carga de trabajo se absorbe moviendo la fecha
  de comienzo.
- **Nuevo no-alcance, editar cláusulas y enviar la oferta desde la herramienta:** salen
  de los principios «se elige, no se redacta» y «el envío es cosa del diseñador».
- **Cambia el motivo para dejar fuera el registro de clientes y las búsquedas:** ya no es
  el bajo volumen, que era el de los ejercicios de práctica, sino el recorte del MVP.
- **Supuestos del borrador convertidos en decisiones:** el número de contrato y la
  validez son automáticos, el plazo sale de horas ÷ 8, y los datos del diseñador son
  fijos y se cambian por fichero.
- **Se resuelve dónde se ejecuta:** en local con Docker (PA-1).
- **Nuevo, recargo por urgencia del 50 % y plazo de realización manual en los urgentes:**
  la cláusula de urgencias exige encarecer el servicio, y en un urgente el plazo depende
  de la carga del diseñador (RF-37, RF-38, H-9).
- **Nuevo, órdenes habituales por tipo de entregable:** reproduce el bloque que hoy se
  duplica en la hoja de presupuesto, para no añadir las órdenes una a una (RF-41,
  H-21).
- **Nuevo, estado «PDF generado» y valores del catálogo conservados en cada encargo:**
  generar el PDF bloquea el encargo, que coincide siempre con su último PDF, y un cambio
  en el catálogo no altera ofertas ya preparadas (RF-39, RF-40, H-10, H-30). El
  seguimiento después del envío sigue fuera.
