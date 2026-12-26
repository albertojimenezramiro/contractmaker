# Hallazgos del PRD

Hallazgos de las revisiones del PRD (`docs/prd/prd.md`) que quedan pendientes de
decidir. Se resuelven en una sesión con `/product-definition:write-prd`, que marca cada
uno como `[RESUELTO]` al aplicarlo.

Los hallazgos H-1 a H-7 son de la revisión de conjunto que se hizo al escribir el PRD. Ya
están aplicados y el PRD los cita, por eso este fichero empieza en H-8.

## Revisión adversarial 23/11/2026

Revisión hecha por el subagente `prd-reviewer`, sin el contexto de la conversación en
la que se escribió el PRD. Se verificaron todas las citas y no se descartó ningún
hallazgo. Van de más a menos severo.

### H-8 — Las métricas no pueden fallar [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta (el revisor la propuso crítica).
- **Qué ocurre:** las métricas repiten las pruebas de aceptación, así que no comprueban
  si la apuesta del MVP funciona.
- **Evidencia:**
  - M-1 usa el mismo caso que RNF-1 (rehacer el 20240024) y el mismo umbral (10 minutos).
  - M-2 comprueba lo mismo que las aceptaciones de RF-24 a RF-28.
  - Las 3 ofertas de M-1 las prepara quien construyó la herramienta, con datos que ya
    conoce.
  - RNF-2 (0 consultas de documentación) no se puede medir con el autor, que nunca usará
    la herramienta por primera vez.
  - La población de 3 ofertas se eligió a propósito, pero el PRD no la presenta como una
    limitación.
- **Escenario de fallo:** las métricas se cumplen y la herramienta sigue sin resolver
  «responder antes» ni «no tener que recordar el procedimiento tras meses sin usarla».
- **Propuesta:** añadir una métrica de uso sin guion. Por ejemplo, otra persona prepara
  una oferta a partir de una petición en texto libre, o el diseñador prepara la primera
  oferta tras un mes como mínimo sin usar la herramienta. Escribir en el PRD la
  limitación de la población.
- **Decisión (24/11/2026):** M-1 y M-2 se miden con 4 ofertas nuevas, cada una a partir
  de una petición en texto libre escrita antes de prepararla, sacada de los proyectos
  del registro sin ejemplo completo. Van separadas al menos 2 semanas, con al menos una
  tras un mes sin usar la herramienta. M-2 cuenta cualquier retoque, aunque su motivo no
  esté previsto en ningún requisito. RNF-1 se queda como prueba repetible con el
  20240024. RNF-2 se mide con la oferta de M-1 que va tras un mes. Dos supuestos nuevos
  en §9: el constructor como único medidor, y que 4 ofertas caben antes de marzo (si no,
  3). Se descarta que otra persona prepare una oferta: el único usuario es el diseñador
  (§2).

### H-9 — Un encargo urgente no puede reflejar el plazo acordado ni el recargo [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Qué ocurre:** marcar un encargo como urgente no cambia el plazo de realización ni
  el precio.
- **Evidencia:**
  - El glosario define «urgente» como un encargo que el cliente necesita «en menos
    tiempo del que propone el diseñador».
  - El plazo de realización solo sale de las horas y no se puede editar (no-alcance).
  - Las condiciones generales dicen que la urgencia implica un «encarecimiento notable
    de la tarifa».
  - Lo único que sube el precio es cambiar la tarifa de una orden (RF-16, que es Should).
- **Escenario de fallo:** para cobrar el recargo se inflan las horas, y entonces el plazo
  de realización se alarga, justo lo contrario de lo que pide la urgencia.
- **Propuesta:** decidir cómo se expresan el plazo reducido y el recargo. O dejar
  escrito que, en el MVP, «urgente» solo cubre el caso de empezar antes.
- **Decisión (25/11/2026):** urgente se queda en el MVP y se completa. Recargo por
  urgencia fijo del 50 % del subtotal, como línea calculada del presupuesto (igual que el
  IVA, no es una entrada estimada), con IVA y pagos calculados sobre subtotal más recargo
  (RF-37). En un encargo urgente el plazo de realización se puede sustituir por un valor
  manual en días laborables (RF-38); en uno no urgente sigue siendo siempre el calculado.
  Cambian el principio «lo que se puede calcular, se calcula», el alcance y el
  no-alcance, RF-17, RF-18, RF-21, RF-28, RF-35, el supuesto de valores fijos y el
  apéndice. Se descarta cambiar la tarifa de las órdenes para cobrar el recargo. Qué pasa
  con un plazo manual al desmarcar urgente se decide en H-17, para los dos plazos. Falta
  añadir «recargo por urgencia» al glosario.

### H-10 — No está definido qué pasa con los encargos existentes si cambia el catálogo [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Qué ocurre:** el PRD no dice si un encargo conserva las tarifas y los textos del
  catálogo de cuando se creó, o toma los nuevos al regenerar su PDF.
- **Evidencia:** RF-33 dice que, tras cambiar el fichero de configuración, «la
  herramienta muestra el valor nuevo». Tampoco se dice qué pasa si se borra del
  catálogo una orden o un tipo de entregable que ya usa algún encargo.
- **Escenario de fallo:** se sube una tarifa en el fichero, se corrige una errata de una
  oferta ya enviada y el PDF regenerado sale con otro precio, sin que nadie lo note.
- **Propuesta:** decidir si los encargos guardan una copia de los valores del catálogo o
  lo siguen referenciando, y qué ocurre con los elementos borrados.
- **Decisión (25/11/2026):** cada elemento de un encargo conserva los textos y la tarifa
  del catálogo del momento en que se añadió; cambiar o borrar algo del catálogo solo
  afecta a lo que se añada después. Una misma orden puede quedar con dos tarifas en un
  encargo (límite aceptado). Los datos del diseñador se toman siempre del fichero (RF-39).
  Nuevo estado «enviado al cliente», que se marca a mano solo si se ha generado el PDF,
  deja el encargo en solo lectura y sin generar PDF, y se deshace volviendo a «en
  preparación» (RF-40). Cambian el recorrido, el alcance, el no-alcance del seguimiento,
  RF-5 (muestra el estado), RF-7, RF-31, RF-33 y el apéndice. Queda fuera del MVP
  detectar cambios hechos después de generar el último PDF.

### H-11 — Nadie comprueba el supuesto de cargar a un entregable lo que no es entregable [RESUELTO]

- **Clasificación:** dudoso. Severidad: media.
- **Qué ocurre:** el MVP no tiene entradas del presupuesto que no sean entregables. El
  supuesto es que ese trabajo se puede cargar dentro de un entregable, pero no hay nada
  que lo compruebe.
- **Evidencia:**
  - El riesgo ya está reconocido: el no-alcance dice que hay que recuperar esas entradas
    «antes de usar la herramienta con clientes reales».
  - Lo nuevo: las condiciones generales del contrato dicen que el mobiliario a medida
    «deberá ser presupuestado de forma adicional».
- **Escenario de fallo:** el 20230023 rehecho con el MVP esconde el mobiliario dentro de
  una perspectiva, y el contrato contradice su propio texto.
- **Por qué es dudoso:** depende de si el diseñador enviaría o no ese PDF, y eso no está
  escrito.
- **Propuesta:** abrir un punto abierto para que el diseñador revise el 20230023 rehecho
  y decida si lo enviaría así.
- **Decisión (25/11/2026):** no se abre punto abierto. Cargar el mobiliario a medida a
  la perspectiva donde aparece sigue siendo presupuestarlo de forma adicional, y la nota
  del entregable permite que el cliente lo vea. El supuesto de §9 se amplía con la nota
  y con su comprobación: M-2, sobre ofertas no preparadas como prueba, cuenta como fallo
  un retoque fuera de la herramienta por este motivo.
- **Sustituida en parte (26/11/2026) por la decisión de H-33:** M-2 ya no comprueba este
  supuesto; no cuenta como retoque lo que el MVP deja fuera a propósito.

### H-12 — Los encargos de prueba gastan números de la serie real [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** como no se pueden borrar encargos (H-1), cada encargo creado consume
  un número de contrato para siempre.
- **Evidencia:** RF-2 (numeración continua desde 20240024, sin reiniciar cada año) y el
  no-alcance «borrar encargo».
- **Escenario de fallo:** las pruebas de M-1, RNF-1 y RNF-3, y cualquier clic sin querer
  en «crear», se comen números. El primer cliente real recibe, por ejemplo, el 20270031.
- **Propuesta:** fijar en un fichero el número con el que arranca la serie, vaciar los
  datos antes del uso real o no permitir crear encargos completamente vacíos.
- **Decisión (25/11/2026):** se acepta que las pruebas consuman números y que la serie
  tenga huecos. No se añade ningún mecanismo: se escribe como límite conocido en RF-2,
  indicando que con un directorio de datos sin encargos la serie vuelve a empezar en el
  25.

### H-13 — M-1 y RNF-1 no empiezan a cronometrar en el mismo momento [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** las dos mediciones de tiempo arrancan en momentos distintos.
- **Evidencia:**
  - M-1 cuenta «desde que la estimación está decidida hasta tener el PDF listo para
    enviar, contando las correcciones».
  - RNF-1 cuenta «desde que se crea el encargo hasta tener el PDF guardado».
- **Escenario de fallo:** en la oferta nueva simulada de M-1 no hay un momento previo en
  que la estimación esté decidida, porque se hace dentro de la herramienta, así que no se
  sabe cuándo empezar a contar. Tampoco se sabe qué cuenta como «corrección».
- **Propuesta:** fijar un mismo inicio para las dos, definir la oferta nueva simulada
  (quién la plantea y con qué datos) y qué es una corrección.
- **Decisión (24/11/2026):** M-1 y RNF-1 empiezan al crear el encargo y paran el
  cronómetro mientras se ponen órdenes y horas (H-19). La oferta nueva simulada se
  sustituye por las 4 peticiones del registro (H-8). M-1 termina con el PDF revisado y
  sin nada que cambiar; las correcciones dentro de la herramienta cuentan en M-1, y los
  retoques fuera de ella solo en M-2.

### H-14 — No está claro qué significa «el PDF nuevo sustituye al anterior» [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** al editar un encargo y volver a generar el PDF, no se sabe qué pasa con
  el fichero anterior.
- **Evidencia:** la fila «Editar un encargo en cualquier momento y volver a generar el
  PDF» del alcance dice «El PDF nuevo sustituye al anterior». RF-23 nombra el fichero
  «<número> - <cliente>.pdf».
- **Escenario de fallo:** la herramienta sobrescribe el fichero y se pierde la versión que
  se envió al cliente.
- **Propuesta:** decidir si se sobrescribe, si se conservan las versiones anteriores o
  si es el diseñador quien decide dónde guardar cada una.
- **Decisión (25/11/2026):** la herramienta genera el PDF y pregunta dónde guardarlo,
  como un «guardar como»: el diseñador elige directorio y nombre, con «<número> -
  <cliente>.pdf» como nombre propuesto. La herramienta no gestiona dónde se guardan los
  PDF ni los anteriores, y no borra ni sustituye ninguno sin que el diseñador lo elija.
  Cambian la fila del alcance y RF-23.
- **Sustituida (25/11/2026) por la decisión de H-25:** el PDF se guarda automáticamente
  en un directorio de salida y sobrescribe el anterior del mismo encargo. La versión
  enviada queda protegida por el estado «enviado al cliente» (hay que volver a ponerlo en
  preparación para regenerar) y por la copia que el diseñador envió.

### H-15 — RNF-8 sigue hablando de un servidor web con credenciales [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** RNF-8 no se actualizó al resolver PA-1 (Docker en local).
- **Evidencia:** RNF-8, condición: «En un servidor accesible por la web, cualquier
  intento sin las credenciales del diseñador»; cómo se mide: «intentar acceder desde
  otro equipo o sin credenciales».
- **Escenario de fallo:** se construye un sistema de credenciales que el producto no
  necesita, o el requisito no se puede comprobar.
- **Propuesta:** «solo accesible desde el propio equipo», medido intentando acceder
  desde otro equipo de la red.
- **Decisión (25/11/2026):** aplicada la propuesta. RNF-8 se evalúa con la herramienta
  arrancada en el equipo del diseñador, intentando abrirla desde otro equipo de la misma
  red. Sin credenciales ni referencia a PA-1.

### H-16 — RNF-7 no define qué es un «cambio» [RESUELTO]

- **Clasificación:** confirmado en este punto. Severidad: media.
- **Qué ocurre:** el umbral es «0 cambios perdidos», pero no dice si un cambio es cada
  pulsación de tecla o cada dato confirmado.
- **Evidencia:** RNF-7, métrica «cambios perdidos» y umbral «0 cambios perdidos. Cada
  cambio se guarda automáticamente…».
- **Escenario de fallo:** un corte de luz a mitad de escribir una nota. Según la lectura,
  perder esas letras incumple el requisito o no.
- **Lo que no se acepta:** el revisor también señala como fuga técnica la mención al
  directorio del equipo y al modo de demostración. Se decidió en H-2 y se mantiene como
  condición de producto.
- **Propuesta:** definir «cambio» como dato confirmado (al salir de un campo, por
  ejemplo) o fijar el tiempo máximo de trabajo que se puede perder.
- **Decisión (25/11/2026):** un cambio queda confirmado al salir del campo donde se
  escribe, o al elegir una opción, añadir o quitar algo. El umbral es 0 cambios
  confirmados perdidos; lo que se está escribiendo en el momento del cierre se puede
  perder. Lo decidido en H-2 se mantiene.

### H-17 — No está definido qué pasa con un plazo de cambios manual al marcar y desmarcar urgente [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** RF-20 dice que un plazo de cambios manual se mantiene hasta volver a
  automático y que no está disponible en un encargo urgente, pero no dice qué pasa al
  desmarcar urgente.
- **Evidencia:** RF-20 y RF-27.
- **Escenario de fallo:** un plazo de cambios negociado de 7 días; se marca urgente y se
  desmarca. Puede volver a 7 o al valor calculado. Las dos lecturas encajan con el texto,
  y en la segunda se pierde sin aviso lo negociado.
- **Propuesta:** decidir cuál de las dos y añadir el caso a la aceptación de RF-20.
- **Decisión (25/11/2026):** cambiar la urgencia nunca borra un valor manual. El plazo de
  cambios manual se guarda mientras el encargo es urgente (se muestra 0) y vuelve al
  desmarcarlo (RF-20). El plazo de realización manual de un urgente (RF-38, nuevo por
  H-9) se guarda mientras no es urgente (se usa el calculado) y vuelve al marcarlo de
  nuevo. Casos añadidos a la aceptación de RF-20 y RF-38.

### H-18 — Falta la regla de redondeo para el medio céntimo [RESUELTO]

- **Clasificación:** confirmado. Severidad: baja.
- **Qué ocurre:** RF-17 dice «redondeado al céntimo» para el IVA y el anticipo, pero no
  qué se hace con el medio céntimo.
- **Evidencia:** RF-17: «el IVA, al 21 % redondeado al céntimo» y «el anticipo, al 50 %
  del total redondeado al céntimo».
- **Escenario de fallo:** con un total de 448,17 €, el anticipo sale 224,09 € o 224,08 €
  según la implementación.
- **Propuesta:** fijar «medio céntimo hacia arriba» y añadir a RF-17 un ejemplo con un
  total impar.
- **Decisión (25/11/2026):** el recargo, el IVA y el anticipo se redondean al céntimo,
  con el medio céntimo hacia arriba (RF-17, RF-37). Aceptación nueva: subtotal 102,50 €,
  IVA 21,53 €, total 124,03 €, anticipo 62,02 € y último pago 62,01 €.

### H-19 — La estimación ocurre dentro, usando la herramienta (mía) [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta. Este hallazgo lo escribo yo.
- **Qué ocurre:** el PRD dice en algunas partes (métricas, algunas aceptaciones, otros) 
  que la estimación viene dada de fuera y solo se transcribe.
- **Evidencia:**
  - El recorrido de punta a punta: creo un encargo con el cliente y el proyecto, elijo 
    los entregables (con su nota) y la documentación que debe aportar el cliente, marco 
    si es urgente, estimo cada entregable por órdenes de trabajo, reviso el desglose y 
    los totales, y genero el contrato en PDF, firmado y listo para enviar. Puedo volver al 
    encargo para corregirlo y generarlo de nuevo.
- **Uso real:** creo el encargo con la herramienta, elijo sus entregables con su nota, 
  decido para cada uno qué órdenes de trabajo necesitaré en base a mi criterio y experiencia,
  se las agrego y realizo la estimación asignando las horas que estimo para cada una, en la
  herramienta.
- **Qué quiero mejorar**: El tiempo de todo lo que rodea a la estimación. El tiempo de la 
  estimación depende del proyecto y de mi criterio y experiencia, es asignar horas a cada
  orden de trabajo necesaria y se tarda lo mismo asignarlas en una excel que en otra vista
  diferente.
- **Decisión (24/11/2026):** la estimación se hace dentro de la herramienta, desde que
  llega la petición del cliente. Cambian §1 (situación, coste y qué no resolvemos), §2
  (usuario primario y momento), JTBD-1 (título, cuándo, quiero y coste) y §4. M-1 y
  RNF-1 miden desde que se crea el encargo hasta el PDF, con el cronómetro parado
  mientras se ponen las órdenes y las horas; la línea base (PA-3) usa la misma regla en
  LibreOffice. Supuesto nuevo en §9: poner órdenes y horas lleva lo mismo en la
  herramienta que en la hoja de cálculo.

## Coherencia con el glosario 25/11/2026

Hallazgos de la comprobación de coherencia hecha con `/product-definition:update-glossary`
tras añadir las entradas de los conceptos nuevos.

### H-20 — M-1 llama «proyectos» a los contratos del registro [RESUELTO]

- **Qué ocurre:** la población de M-1 dice «Las peticiones salen de los proyectos del
  registro de contratos». Según el glosario, el proyecto es el nombre que el cliente da a
  su obra o espacio, un dato del encargo; aquí se refiere a los contratos registrados.
- **Evidencia:** M-1, campo «Población»; glosario, entrada «Encargo» («No usar:
  *proyecto* para referirse al encargo entero»).
- **Propuesta:** «Las peticiones salen de los contratos del registro que no tienen
  ejemplo completo».
- **Decisión (25/11/2026):** aplicada la propuesta en M-1, campo «Población».

## Revisión adversarial 25/11/2026

Segunda revisión del subagente `prd-reviewer`, sin el contexto de la conversación, sobre
el PRD tras resolver H-8 a H-20. Se verificaron todas las citas y no se descartó ningún
hallazgo. Van de más a menos severo.

### H-21 — La pausa del cronómetro puede ocultar que la herramienta sea más lenta poniendo órdenes [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta (el revisor la propuso crítica).
- **Qué ocurre:** M-1 y RNF-1 paran el cronómetro mientras se ponen órdenes y horas,
  justo el paso en el que la herramienta puede ser más lenta que la hoja de cálculo.
- **Evidencia:**
  - M-1: «El cronómetro se para al empezar a poner las órdenes en el primer entregable y
    se reanuda cuando están puestas todas las horas»; línea base: «duplicar los bloques
    de filas cuenta, y poner las órdenes y las horas no».
  - RF-14: las órdenes se añaden una a una a cada entregable. RNF-1: «3 entregables y
    unas 30 órdenes».
  - §9: el supuesto «Poner órdenes y horas lleva lo mismo en la herramienta que en la
    hoja de cálculo» no tiene nada que lo compruebe.
- **Escenario de fallo:** en LibreOffice, al duplicar el bloque de una perspectiva las
  filas de órdenes ya vienen puestas, y eso cuenta en la línea base. En la herramienta
  cada entregable empieza vacío y hay que añadir unas 10 órdenes eligiéndolas entre 29,
  dentro de la pausa. El alcance no incluye ninguna forma de reutilizarlas. M-1 puede dar
  8 minutos y el recorrido completo tardar más que hoy.
- **Propuesta:** medir también en M-1 el tiempo total de punta a punta, con una línea
  base tomada igual; o meter en el alcance una forma de no repetir órdenes (duplicar un
  entregable, órdenes por defecto según el tipo) y comprobar el supuesto antes de
  construir.
- **Decisión (25/11/2026):** la premisa no se cumple: en LibreOffice el bloque duplicado
  trae filas vacías y cada orden se elige en un desplegable, igual que se añadirá en la
  herramienta, así que la pausa cubre el mismo trabajo en los dos flujos. Se aclara la
  regla de la pausa en M-1. Para comprobar el supuesto, la línea base pasa a ser una
  oferta preparada en LibreOffice a partir de una petición escrita por otra persona,
  documentada y versionada en el repositorio, midiendo el tiempo con pausa y el total
  (PA-3). Esa petición se repite con la herramienta como una de las 4 ofertas de M-1, y
  una condición adicional exige que su tiempo total no supere el de LibreOffice. No se
  añade al alcance ninguna forma de reutilizar órdenes.
- **Corrección (25/11/2026):** al revisar la plantilla de presupuesto y los ejemplos se
  vio que el bloque de cada perspectiva sí trae ya las órdenes de la 140-100 a la
  140-111, y el diseñador lo confirmó: copia el bloque y quita las que no le interesan.
  La premisa del revisor era cierta. Se mantiene lo anterior (línea base con petición
  externa, tiempo total y condición adicional) y se añade al alcance que cada tipo de
  entregable traiga sus órdenes habituales sin horas (RF-41, Must, configurable en el
  catálogo, RF-32 y RF-33). La regla de la pausa de M-1 queda simétrica: cuenta duplicar
  el bloque o añadir el entregable; escribir horas, quitar y añadir órdenes queda dentro
  de la pausa.

### H-22 — No queda claro si la tarifa negociada es del encargo o de cada línea [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Qué ocurre:** RF-16 y RF-39 dan dos modelos distintos de la tarifa de una orden
  dentro de un encargo.
- **Evidencia:** alcance, «Cambiar la tarifa de una orden en un encargo | Solo para ese
  encargo»; RF-16, «con la tarifa de 140-100 a 30 €/h en un encargo, ese encargo
  recalcula sus importes»; RF-39, cada orden toma su tarifa al añadirse y «una misma
  orden puede tener dos tarifas distintas en un mismo encargo».
- **Escenario de fallo:** se negocian 30 €/h para la 140-100 y después se añade esa orden
  a otro entregable. Con una lectura entra a 30 €/h; con la otra, a la del catálogo.
  Tampoco se sabe si el cambio afecta a todas las líneas de esa orden o solo a una. En un
  caso el presupuesto cobra distinto de lo negociado.
- **Propuesta:** decidir si la tarifa negociada es del encargo (se aplica a todas sus
  líneas de esa orden y a las que se añadan) o de cada línea, y escribir la aceptación con
  este escenario.
- **Decisión (25/11/2026):** la tarifa es de la orden en todo el encargo. Cuando una orden
  entra por primera vez en un encargo, su descripción y su tarifa se fijan desde el
  catálogo para ese encargo; al añadirla a otros entregables entra con lo fijado. Cambiar
  la tarifa desde cualquier entregable la cambia en todos los del encargo y en los que se
  añadan después, sin tocar el catálogo (RF-16). Si se quita la última línea de esa orden,
  lo fijado se olvida (la opción más sencilla) y al volver a entrar toma el catálogo
  (RF-39). Desaparece el límite de las dos tarifas para una misma orden. Se parte de que
  una orden no se repite en un mismo entregable (H-27).

### H-23 — Los umbrales de M-1 son absolutos y se fijaron antes de tener la línea base [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** los umbrales de M-1 son minutos fijos, pero la línea base todavía no
  existe (PA-3) y se toma en condiciones distintas de la medida.
- **Evidencia:** M-1, «Umbral objetivo: 10 minutos o menos de media. Umbral de abandono:
  25 minutos o más»; la línea base rehace el 20240024, un caso conocido, mientras que la
  medida usa peticiones nuevas; §9, «si es falso, cambian la línea base y los umbrales»,
  sin decir cómo.
- **Escenario de fallo:** si PA-3 da 18 minutos, un resultado de 22 queda entre umbrales
  aunque sea peor que hoy, y el umbral de abandono queda por encima de la línea base.
- **Propuesta:** expresar los umbrales en relación con la línea base (por ejemplo,
  objetivo ≤ 1/3 y abandono ≥ 80 %) y tomar la línea base en las mismas condiciones que
  la medida.
- **Decisión (25/11/2026):** los umbrales de M-1 pasan a ser relativos a la línea base
  con pausa: objetivo, media igual o menor que 1/3; abandono, media igual o mayor que
  2/3. Las condiciones ya son las mismas desde H-21 (petición nueva en los dos flujos).
  RNF-1 mantiene sus 10 minutos absolutos. Se ajusta el supuesto de los 30–45 minutos en
  §9.

### H-24 — No se dice si el importe de cada orden se redondea [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** H-18 fijó el redondeo del recargo, el IVA y el anticipo, pero no el
  del importe de cada orden ni el de cada entregable, ni cuántos decimales admiten las
  horas.
- **Evidencia:** RF-15, «horas × tarifa»; RF-14, las horas «admiten decimales»; RF-17
  solo redondea recargo, IVA y anticipo; RF-28, «la suma de sus importes es el
  subtotal»; RNF-3, «diferencias en céntimos [...] Umbral: 0».
- **Escenario de fallo:** 0,333 h × 22 € = 7,326 €. Si se suma con decimales y solo se
  redondea lo que se muestra, las líneas del presupuesto que ve el cliente pueden no
  sumar el subtotal impreso.
- **Propuesta:** fijar en RF-15 y RF-17 en qué paso se redondea y cuántos decimales
  admiten las horas, con una aceptación que dé fracciones de céntimo.
- **Decisión (25/11/2026):** las horas admiten hasta 2 decimales, como hoy (el 20230023
  tiene horas de 0,25 y 0,75, y así RNF-3 se puede rehacer tal cual). La tarifa
  negociada admite hasta 2 decimales. El importe de cada orden se redondea al céntimo
  con la regla de RF-17, y el de cada entregable es la suma de los importes ya
  redondeados (RF-14, RF-15, RF-16, RF-17).

### H-25 — No se sabe qué cuenta como «PDF generado» si se cancela el «guardar como» [RESUELTO]

- **Clasificación:** confirmado en este punto. Severidad: media.
- **Qué ocurre:** RF-40 y RF-5 dependen de que el PDF se haya generado, pero con el
  «guardar como» de RF-23 no está definido qué pasa si el diseñador cancela.
- **Evidencia:** RF-23, «preguntar al diseñador dónde guardarlo, como un "guardar
  como"»; RF-40, «Solo se puede marcar como enviado si se ha generado su PDF al menos una
  vez»; RF-5, «la fecha del último PDF generado».
- **Escenario de fallo:** la herramienta produce el PDF, el diseñador cancela y no queda
  ningún fichero. Si eso cuenta como generado, se puede marcar como enviado un encargo
  cuyo PDF nunca existió y la fecha de RF-5 no es real.
- **Lo que no se acepta:** el revisor dice que un «guardar como» no se puede hacer desde
  un navegador servido desde Docker. Hay navegadores que permiten elegir directorio y
  nombre; cómo se hace es diseño técnico, no un defecto del PRD.
- **Propuesta:** definir «PDF generado» como un hecho que la herramienta pueda observar
  y decidir si cancelar el guardado cuenta.
- **Decisión (25/11/2026):** se retira el «guardar como», que solo era una idea y empujaba
  hacia una solución técnica. Generar el PDF lo guarda automáticamente en un directorio de
  salida del equipo del diseñador, con el nombre «<número> - <cliente>.pdf»; los
  caracteres no válidos en un nombre de fichero se sustituyen por «-», y si el fichero
  existe se sobrescribe. «PDF generado» es, por tanto, «PDF guardado en el directorio de
  salida». Cambian RF-23, la fila del alcance y RNF-11; en PA-1 queda como nota para el
  diseño técnico que, con Docker, el directorio de salida se monta desde el equipo.
  Sustituye a la decisión de H-14.

### H-26 — La firma obligatoria bloquea a los evaluadores y empuja a subir datos reales al repositorio [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** sin firma configurada no se genera el PDF, y nada prevé unos datos de
  diseñador para quien arranca la herramienta por primera vez.
- **Evidencia:** RF-30, «Si no hay imagen configurada, el sistema no debe generar el
  PDF»; RNF-11, «siguiendo solo el README [...] Una persona distinta del diseñador»;
  RNF-2, 0 consultas de documentación «la primera vez que se usa»; restricciones, «todo
  eso tiene que estar en el repositorio».
- **Escenario de fallo:** un evaluador prepara un encargo y no puede generar el PDF hasta
  leer cómo configurar la firma, con lo que incumple RNF-2. La alternativa es subir al
  repositorio la firma, el IBAN y el email reales del diseñador.
- **Propuesta:** prever datos de diseñador y una firma de ejemplo para la forma
  documentada de arrancar, y escribir que los datos reales no van en el repositorio.
- **Decisión (25/11/2026):** el repositorio incluye un fichero con datos del diseñador de
  ejemplo (nombre, email e IBAN ficticios) y una firma de ejemplo, que la herramienta usa
  si no se le indican otros, para que funcione a la primera (RF-33, RF-30). Los datos
  reales se configuran en ficheros propios fuera del repositorio; nueva restricción en
  §9. El formato y cómo se indican los ficheros propios se decide en el diseño técnico
  (nota en PA-1).

### H-27 — Falta poder quitar una orden de un entregable [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** hay requisitos para añadir órdenes, pero no para quitarlas, y no se
  dice si una orden puede repetirse en un mismo entregable.
- **Evidencia:** RF-14 solo trata de añadir órdenes; RF-11 permite quitar un entregable
  y RF-12 quitar documentación; RF-7 habla de «cambiar cualquiera de sus datos
  editables».
- **Escenario de fallo:** se añade la 130-102 por error en lugar de la 130-103. Una
  implementación deja quitarla; otra solo deja poner 0 horas, y la orden se queda en el
  desglose. Una orden repetida daría líneas duplicadas.
- **Propuesta:** un RF para quitar una orden y cambiar sus horas, y decidir si una orden
  puede repetirse en el mismo entregable.
- **Decisión (25/11/2026):** se puede quitar una orden de un entregable (RF-42, nuevo), y
  sus horas se pueden cambiar (RF-14). Una misma orden no puede estar dos veces en un
  mismo entregable (RF-14): no tiene sentido estimarla en dos líneas, y hoy no se hace
  nunca. Si se quita la última línea de una orden en el encargo, su tarifa fijada se
  olvida (RF-39, H-22).

### H-28 — Al volver a generar, la fecha de comienzo puede quedar antes que la del contrato [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** la fecha del contrato es la de cada generación, pero nada comprueba que
  la fecha de comienzo no haya quedado en el pasado.
- **Evidencia:** RF-29, «Cada vez que se genera el PDF, el sistema debe usar como fecha
  del contrato el día de la generación»; RF-22 solo comprueba que la fecha de comienzo
  exista.
- **Escenario de fallo:** se corrige una oferta tres semanas después y se vuelve a
  generar. El contrato sale con fecha de hoy y una fecha de comienzo ya pasada, sin
  aviso.
- **Propuesta:** en RF-22, avisar o impedir la generación si la fecha de comienzo es
  anterior a la fecha del contrato.
- **Decisión (25/11/2026):** RF-22 no genera el PDF si la fecha de comienzo es anterior a
  la fecha del contrato (el día de la generación) y lo indica; el mismo día se admite.

### H-29 — Las métricas no pueden validar el uso real [RESUELTO]

- **Clasificación:** dudoso; en parte repite H-8. Severidad: media.
- **Qué ocurre:** M-1 y M-2 prueban que la herramienta es capaz de preparar ofertas,
  pero no validan la apuesta en uso real, y el PRD no lo dice.
- **Evidencia:** M-1, población: las peticiones salen de los contratos del registro y las
  escribe el diseñador; §4, el presupuesto solo tiene entradas que son entregables «por
  eso todavía no sirve para clientes reales»; §9, el constructor es quien mide y el
  supuesto de las entradas que no son entregables «se comprueba con M-2».
- **Escenario de fallo:** el diseñador escribe las peticiones y las resuelve, con
  encargos que en su día se resolvieron con el mismo catálogo, así que «los catálogos
  cubren las variantes» se cumple por construcción y M-2 da 0 de 4. En marzo de 2027 la
  apuesta se da por validada y el uso real sigue bloqueado.
- **Por qué es dudoso:** que el constructor mida ya está escrito como supuesto (H-8). Lo
  nuevo depende de qué debe probar M-1 en marzo, y eso no está escrito.
- **Propuesta:** decir de forma explícita que M-1 y M-2 solo prueban la capacidad de la
  herramienta y abrir un PA para la validación con clientes reales; o que otra persona
  escriba peticiones que no salgan del registro.
- **Decisión (25/11/2026):** las 4 peticiones de M-1 las escriben otras personas, no el
  diseñador; las del registro quedan como plan B. Solo la de la línea base se prepara en
  los dos flujos; las otras 3, solo con la herramienta. Se añade al principio de §8 el
  límite de las métricas (validan la herramienta con ofertas simuladas, no la apuesta con
  clientes reales) y se abre PA-6, «Validar la apuesta con clientes reales». Se ajusta el
  supuesto del constructor en §9.

### H-30 — Se puede marcar «enviado» un encargo editado después del último PDF [RESUELTO]

- **Clasificación:** dudoso. Severidad: media.
- **Qué ocurre:** RF-40 promete que el encargo refleja lo enviado, pero permite marcarlo
  como enviado aunque se haya editado después de generar el PDF.
- **Evidencia:** alcance y motivo de RF-40, «El encargo refleja siempre lo que se envió
  al cliente»; RF-40, solo exige haber generado el PDF al menos una vez.
- **Escenario de fallo:** se vuelve a poner en preparación un encargo enviado, se cambian
  las horas y se marca otra vez como enviado sin generar el PDF. El encargo ya no refleja
  lo enviado.
- **Por qué es dudoso:** en H-10 se decidió dejar fuera del MVP detectar cambios
  posteriores al último PDF, pero solo consta en este fichero, no en el PRD. El revisor
  propone bajar RF-39 y RF-40 a Should, lo que contradice lo decidido.
- **Propuesta:** escribir el límite en RF-40 y matizar «refleja siempre», o exigir que no
  haya cambios desde la última generación para marcar como enviado.
- **Decisión (25/11/2026):** desaparece la acción manual de marcar como enviado. Generar
  el PDF bloquea el encargo automáticamente; para cambiarlo se vuelve a poner en
  preparación, y solo se bloquea otra vez generando el PDF. Así un encargo bloqueado
  coincide siempre con su último PDF. Como generar no es enviar, el estado pasa a
  llamarse «PDF generado» en lugar de «enviado al cliente» (RF-40, alcance, no-alcance,
  recorrido, RF-7 y apéndice). Falta actualizar la entrada «Estado del encargo» del
  glosario.

### H-31 — El PRD excluye ajustar a mano el plazo de realización de un no urgente sin dar motivo [RESUELTO]

- **Clasificación:** dudoso. Severidad: baja.
- **Qué ocurre:** el no-alcance excluye el ajuste manual del plazo de realización en un
  encargo no urgente, pero su motivo repite la regla, y JTBD-4 describe que hoy sí se
  ajusta un plazo a mano.
- **Evidencia:** JTBD-4, «Si un plazo no encaja con lo que da la fórmula, se cambia el
  número en la hoja de registro»; no-alcance, «Cambiar a mano el plazo de realización de
  un encargo no urgente | Sale siempre de las horas estimadas».
- **Escenario de fallo:** cuando la fórmula no encaja, solo quedan inflar horas (y el
  precio), marcar el encargo como urgente (recargo y cláusula) o retocar el PDF fuera de
  la herramienta.
- **Por qué es dudoso:** el diseñador decidió en la sesión del PRD que el plazo de
  realización nunca es manual salvo en urgentes; lo que falta es el porqué escrito.
- **Propuesta:** justificar la exclusión (por ejemplo, que la carga de trabajo se absorbe
  con la fecha de comienzo) y aclarar en JTBD-4 a qué plazo se refiere.
- **Decisión (25/11/2026):** JTBD-4 aclara que el plazo que hoy se ajusta en la hoja de
  registro es el de cambios (lo cubre RF-20). El no-alcance justifica la exclusión: el
  plazo de realización mide el trabajo estimado; la carga de trabajo se absorbe moviendo
  la fecha de comienzo, y solo un encargo urgente lo acorta (RF-38).

## Coherencia con el glosario 25/11/2026 (segunda)

Hallazgo de la comprobación de coherencia hecha con `/product-definition:update-glossary`
tras resolver H-21 a H-31.

### H-32 — «Línea» se usa con dos sentidos [RESUELTO]

- **Qué ocurre:** en el presupuesto simplificado, «línea» es la de cada entregable
  (RF-28). En la estimación se usa además para una orden dentro de un entregable, lo que
  puede confundir.
- **Evidencia:** alcance, fila «Cambiar la tarifa de una orden en un encargo» («para
  todas las líneas de esa orden en él»); RF-39 («Si se quita la última línea de esa orden
  en el encargo»; aceptación: «Si se quitan todas sus líneas»); RF-42, aceptación («Si
  era la última línea de esa orden en el encargo»).
- **Propuesta:** hablar de la orden y de sus entregables: «y para esa orden en todos sus
  entregables»; «Si se quita esa orden de todos los entregables del encargo»; «Si se
  quita de todos sus entregables y se vuelve a añadir»; «Si ningún otro entregable del
  encargo tenía esa orden».
- **Decisión (25/11/2026):** aplicadas las cuatro frases propuestas en la fila del
  alcance, RF-39 (texto y aceptación) y RF-42 (aceptación). «Línea» queda solo para las
  del presupuesto simplificado.

## Revisión adversarial 26/11/2026

Tercera revisión hecha por el subagente `prd-reviewer`, sin el contexto de la
conversación, tras resolver PA-3 con la línea base real. Se verificaron todas las
citas. Se descartó un hallazgo: que el número 20260025 ya esté usado por la oferta de la
línea base, porque esa oferta es simulada (§8) y RF-2 ya acepta, como límite conocido,
que con un directorio de datos vacío la serie vuelva a empezar en el 25. Van de más a
menos severo.

### H-33 — Lo que no es entregable puede llevar M-2 al abandono [RESUELTO]

- **Clasificación:** confirmado. Severidad: crítica. Amplía H-11.
- **Qué ocurre:** H-11 trató el mobiliario a medida como un caso ocasional, pero la
  maqueta va en todas las ofertas. Si el diseñador necesita esas partidas por separado,
  las 4 ofertas de M-1 cuentan como retocadas. El supuesto de §9 dice que eso significa
  meter en el MVP las entradas que no son entregables, mientras que M-2 dice que es
  abandono: el mismo hecho tiene dos consecuencias contradictorias.
- **Evidencia:**
  - El PDF de la línea base (`mediciones/encargo-1/`) tiene «130 Maqueta 3D 242,00 €» y
    «150 Modelado sofá 176,00 €» en líneas propias: 418 € de un subtotal de 576,80 €, el
    72 %.
  - §9, supuesto: «Basta con cargar a un entregable las órdenes que no son entregables
    […] Se comprueba con M-2: un retoque fuera de la herramienta por este motivo indica
    que falla.»
  - M-2: cuenta cualquier retoque; «Umbral de abandono: 2 o más de 4».
  - RF-25: la nota del entregable aparece también en la cláusula de entregables, así que
    aclarar ahí que incluye la maqueta la presenta como algo que se entrega.
  - Las condiciones generales (fijas, RF-34): «Cualquier petición específica de
    mobiliario u objetos implica su creación a medida, y deberá ser presupuestado de
    forma adicional.»
- **Escenario de fallo:** en marzo, o bien cargar la maqueta y el sofá a una perspectiva
  no se cuenta como retoque y M-2 sale 0 de 4 sin haber puesto a prueba el supuesto, o
  bien se cuenta y M-2 llega al abandono por un recorte decidido a propósito, no porque
  falle JTBD-2.
- **Propuesta:** decidir cómo cuentan estos retoques en las 4 ofertas. Una opción es
  apuntarlos aparte, como fallo del supuesto, sin que cuenten para M-2 y con su propio
  umbral. La otra, meter en el MVP una entrada mínima de presupuesto que no sea
  entregable, con su línea en el contrato.
- **Decisión (26/11/2026):** el contrato del MVP, con lo que no es entregable cargado a
  un entregable, es válido tal como sale, y nadie lo retocaría por eso. M-2 no cuenta
  como retoque añadir lo que el MVP deja fuera a propósito (no-alcance); sus retoques
  son fallos del contrato, como fechas que salen como un número o una cláusula de
  urgencias incoherente. El supuesto de §9 se acota a las ofertas simuladas y deja de
  comprobarse con M-2; para clientes reales siguen haciendo falta esas entradas
  (no-alcance, PA-6). Sustituye en parte la decisión de H-11.

### H-34 — M-2 revisa el PDF contra el encargo, no contra lo pedido [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Qué ocurre:** la fuente de M-2 compara el PDF con los datos metidos en la
  herramienta. Así solo detecta fallos del programa, que ya prueban las aceptaciones de
  RF-24 a RF-28, y no contratos que no dicen lo acordado con el cliente.
- **Evidencia:** M-2, «Fuente: se revisa cada PDF contra los datos de su encargo» y «RF-24
  a RF-28 dicen qué tiene que cuadrar»; JTBD-2, «estar seguro de que el contrato refleja
  este encargo […] y que no contiene nada que no aplique». H-8 cambió la población de
  M-2, pero no su fuente.
- **Escenario de fallo:** el diseñador olvida una vista que pedía el cliente o no marca
  urgente un encargo que lo era. El PDF coincide con el encargo y M-2 cuenta 0. La
  petición 1 pide «dos imágenes […] y uno de vista superior, pero en 3D», y el contrato
  de la línea base solo tiene dos perspectivas: con esta fuente, una diferencia así no se
  detecta.
- **Propuesta:** revisar cada PDF contra la petición y sus aclaraciones
  (`mediciones-metricas.md`), mejor si lo hace quien escribió la petición, y apuntar
  cada discrepancia con su motivo.
- **Decisión (26/11/2026):** la fuente de M-2 pasa a ser la revisión de cada PDF contra
  los datos de su encargo y contra la petición con sus aclaraciones. Lo que se corrige
  dentro de la herramienta (un dato mal metido, una vista olvidada) es una corrección y
  cuenta en el tiempo de M-1; lo que solo se puede corregir fuera es un retoque de M-2.
  Eso separa M-2 de las aceptaciones de RF-24 a RF-28: cuenta lo que la herramienta no
  genera bien, por cualquier motivo, en ofertas nuevas. Revisa el diseñador. En la
  línea base, la «vista superior en 3D» de la petición 1 es la maqueta 3D: no falta
  ningún entregable.

### H-35 — Repetir la petición de la línea base favorece a la herramienta [RESUELTO]

- **Clasificación:** dudoso. Severidad: alta.
- **Qué ocurre:** la condición adicional de M-1 compara el tiempo total de la misma
  petición en los dos flujos, y es la única comprobación del supuesto «poner órdenes y
  horas lleva lo mismo en la herramienta que en la hoja de cálculo». La segunda vez el
  diseñador ya conoce el encargo y decidió sus entregables, así que estima más rápido.
- **Evidencia:** M-1, población («sin entregables, órdenes ni horas decididas de
  antemano») y condición adicional; §9, «Se comprueba con la condición adicional de
  M-1». El Encargo 1 ya se estimó en LibreOffice el 26/11/2026, y las aclaraciones de
  los 4 encargos están escritas desde ahora. El tramo pausado en la línea base es de 9
  minutos (62 − 53).
- **Escenario de fallo:** el aprendizaje reduce el tiempo total de la repetición, la
  condición adicional se cumple y el supuesto se da por bueno aunque estimar en la
  herramienta sea más lento.
- **Por qué es dudoso:** hay defensas, pero no están en el PRD: pasan meses entre las dos
  ofertas, `mediciones-metricas.md` pide no abrir la hoja ni el PDF de la línea base
  antes de repetirla, y H-21 eligió la petición repetida a propósito.
- **Propuesta:** cronometrar también el tiempo total en las 4 ofertas con la herramienta,
  y escribir el sesgo como límite, o usar otra petición para la condición adicional.
- **Decisión (26/11/2026):** se escribe el sesgo como límite en la condición adicional
  de M-1, con sus defensas (meses entre las dos ofertas, sin consultar la hoja ni el PDF
  de la línea base), y se tiene en cuenta si la condición se cumple por poco. No se
  cronometra el tiempo total en las otras ofertas, porque no se puede comparar con la
  línea base, ni se usa otra petición, porque obligaría a prepararla también en
  LibreOffice (H-19, H-21).

### H-36 — El umbral de abandono de M-1 no dispara ninguna decisión [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** entre umbrales hay una acción, pero al llegar al abandono el PRD no
  dice qué se abandona.
- **Evidencia:** M-1, «Umbral de abandono: media con pausa igual o mayor que 2/3» y «Si
  cae entre los umbrales: apuntar en qué paso se va el tiempo, corregirlo y repetir la
  medida con otra oferta»; §8, «La apuesta en uso real […] queda sin validar hasta
  recuperar las entradas del presupuesto que no son entregables (PA-6)».
- **Escenario de fallo:** en marzo M-1 llega al abandono y no hay una decisión escrita:
  ni volver a LibreOffice ni dejar de invertir en PA-6.
- **Propuesta:** escribir qué decisión dispara el umbral de abandono (por ejemplo, no
  invertir en PA-6 y seguir con LibreOffice).
- **Decisión (26/11/2026):** M-1 y M-2 añaden «Si llega al abandono». En M-1, la
  herramienta no justifica seguir: no se aborda PA-6, las ofertas siguen en LibreOffice
  y se documenta en qué pasos se va el tiempo. En M-2, elegir no basta y hace falta
  redactar: cae el principio «se elige, no se redacta» y no se aborda PA-6 sin
  replantear cómo se editan las cláusulas. El caso entre umbrales se queda como estaba.

### H-37 — No queda claro qué PDF se sustituye si cambia el nombre del cliente [RESUELTO]

- **Clasificación:** confirmado. Severidad: media. Caso que H-14 y H-25 no cubrieron.
- **Qué ocurre:** el alcance habla de sustituir el PDF anterior del encargo, y RF-23 de
  sobrescribir el fichero con el mismo nombre. Si el nombre cambia, los dos textos dan
  resultados distintos.
- **Evidencia:** alcance, fila «Editar un encargo y volver a generar el PDF»: «Cada
  generación guarda el PDF en el directorio de salida y sustituye al anterior del mismo
  encargo»; RF-23: «Si ya existe un PDF con ese nombre, se sobrescribe», con nombre
  «<número> - <cliente>.pdf».
- **Escenario de fallo:** el diseñador corrige el nombre del cliente y vuelve a generar.
  Siguiendo RF-23, quedan en el directorio dos PDF con el mismo número, y es fácil
  enviar el desfasado, que es lo que RF-40 quiere evitar.
- **Propuesta:** decir en RF-23 si al generar se borra el PDF anterior del encargo aunque
  tenga otro nombre, y añadir el caso a la aceptación.
- **Decisión (26/11/2026):** al generar, si el PDF anterior del encargo tenía otro nombre
  porque cambió el cliente, se borra, y en el directorio de salida queda solo el último
  PDF de cada encargo. Se añade el caso a la aceptación de RF-23. Las copias que el
  diseñador haya hecho fuera no se tocan.

### H-38 — El apéndice no recoge que el plazo de realización es manual en los urgentes [RESUELTO]

- **Clasificación:** confirmado. Severidad: baja.
- **Qué ocurre:** una entrada del apéndice quedó desfasada tras RF-38 y H-31.
- **Evidencia:** apéndice, «Nuevo no-alcance, cambiar a mano el plazo de realización:
  sale siempre de las horas»; RF-38 permite el plazo manual en los urgentes, y el
  no-alcance habla solo de los no urgentes.
- **Escenario de fallo:** quien lea el apéndice entiende que el plazo de realización
  nunca es manual. El cuerpo del PRD lo deja claro, así que el efecto es pequeño.
- **Propuesta:** cambiar la entrada a «cambiar a mano el plazo de realización de un
  encargo no urgente: sale siempre de las horas; la carga se absorbe con la fecha de
  comienzo».
- **Decisión (26/11/2026):** aplicada la entrada propuesta en el apéndice.

## Revisión adversarial de la arquitectura 28/11/2026

Hallazgo de la revisión de las decisiones de arquitectura (subagente
`decisions-reviewer`) cuyo defecto está en el PRD. El resto están en
`docs/architecture/hallazgos-decisiones.md`.

### H-39 — RF-10 no limita la longitud de la nota [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** la nota de un entregable no tiene límite, pero RNF-4 solo garantiza la
  maquetación con notas de hasta 200 caracteres, y la nota se muestra en el presupuesto.
- **Evidencia:** RF-10, «El sistema debe permitir escribir una nota opcional en cada
  entregable», sin límite; RNF-4, «Condición: encargos de 1 a 10 entregables, con notas
  de hasta 200 caracteres»; RF-28, cada línea del presupuesto muestra el nombre corto
  seguido de su nota. En la prueba de concepto de D-4, con 10 entregables y notas de 200
  caracteres, hizo falta bajar la tabla a 9 pt para que el presupuesto cupiera con su
  título en una página (nota de D-11 en `docs/architecture/decisions.md`).
- **Escenario de fallo:** una nota de más de 200 caracteres, que nada impide escribir,
  parte el presupuesto o lo saca de los márgenes. M-2 cuenta «una nota que no cabe» como
  retoque.
- **Propuesta:** que RF-10 limite la nota (por ejemplo, a 200 caracteres) y que el
  límite se aplique al escribirla, o que RNF-4 diga qué pasa por encima del límite.
- **Decisión (02/12/2026):** RF-10 limita la nota a 140 caracteres al escribirla, con el
  motivo en el requisito; la condición de RNF-4 baja a notas de hasta 140 caracteres. El
  límite lo elige el diseñador, con margen frente a los 200 de la prueba de concepto. Si
  se queda corto, M-2 lo detecta como retoque.

### H-40 — RNF-8 pide más de lo que necesita el MVP [RESUELTO]

- **Clasificación:** confirmado. Severidad: media. Surge al decidir D-7 (H-2 de
  `docs/architecture/hallazgos-decisiones.md`).
- **Qué ocurre:** RNF-8 exige que nadie pueda abrir la herramienta desde otro equipo de
  la misma red, cuando lo que el diseñador quería evitar es una web pública.
- **Evidencia:** RNF-8, «Métrica: intentos de acceso de otras personas que consiguen ver
  o cambiar encargos», «Umbral: 0» y «Cómo se mide: […] intentar abrirla desde otro
  equipo de la misma red»; §2, «Personas externas: no hay acceso público». El diseñador
  (02/12/2026): se refería a no tener una web pública. Comprobado en la documentación
  de Docker (01/12/2026 y 02/12/2026): antes de la 28.0.0, los equipos del mismo segmento
  de red pueden llegar a un puerto publicado en `127.0.0.1`, y un puerto publicado por
  Docker se salta el firewall del equipo (ufw), así que un firewall no sirve para
  cumplir el requisito actual.
- **Escenario de fallo:** cumplir RNF-8 tal como está obliga a comprobar la versión de
  Docker al arrancar, filtrar las cabeceras `Host` y `Origin` en la aplicación y probar
  desde otro equipo, para un MVP con ofertas simuladas, datos ficticios y un solo
  usuario.
- **Propuesta:** reformular RNF-8:
  - **Título:** «Sin acceso desde fuera del equipo».
  - **Atributo:** privacidad.
  - **Métrica:** accesos a la herramienta desde internet.
  - **Umbral:** 0.
  - **Condición:** la herramienta arrancada de la forma documentada, que publica el
    puerto solo en el propio equipo (`127.0.0.1`).
  - **Cómo se mide:** comprobar que el puerto publicado escucha solo en `127.0.0.1` (por
    ejemplo, con `docker port`).
  - **Se acepta:** con versiones de Docker anteriores a la 28, equipos de la misma red
    local podrían llegar a la herramienta.
  - **Motivo:** en el MVP las ofertas son simuladas y hay un solo usuario; lo que se
    evita es una web pública.
  - Opcional: atarlo a PA-6, de modo que RNF-8 se revise antes de usar la herramienta
    con clientes reales.

  Al aplicarlo, actualizar el título de RNF-8 en `docs/backlog/README.md`. Fuera del PRD,
  F-6 y la condición de D-7 del mapa se actualizan al decidir D-7.
- **Decisión (02/12/2026):** RNF-8 pasa a «Sin acceso desde internet»: 0 intentos de
  abrirla desde fuera de la red local que lo consigan; no se exige impedir el acceso
  desde la misma red local; se mide desde un dispositivo fuera de la red local, por
  ejemplo un móvil con datos; el motivo lo ata a PA-6, cuyo «Afecta a» incluye RNF-8.
  La redacción difiere de la propuesta: se quitaron `127.0.0.1`, `docker port` y la
  versión de Docker, que son diseño técnico y no van en un RNF; el riesgo de Docker
  anterior a la 28 se recoge como aceptado al decidir D-7. Título actualizado en
  `docs/backlog/README.md`.

## Reglas nuevas de las historias de E1 12/12/2026

### H-41 — Una fecha de comienzo no válida no se acepta [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E1-1.
- **Qué regla:** si la fecha de comienzo no es una fecha válida (por ejemplo,
  «31/02/2027» o «mañana»), el diseñador ve un aviso en castellano de que no es válida y
  el encargo no se crea hasta que la corrige o la deja vacía.
- **Dónde:** E1-1, CA-12. También afecta a E1-3, que permite cambiar la fecha de un
  encargo ya creado.
- **Propuesta:** añadir a RF-1 que una fecha de comienzo no válida no se acepta y se
  indica, y que dejarla vacía sí se acepta.
- **Decisión (12/12/2026):** se recoge en un RF nuevo, RF-43 «Aceptar solo fechas de
  comienzo válidas», y no en RF-1: validar la fecha es una capacidad distinta de crear
  el encargo, y tiene que valer también al cambiar la fecha después (RF-7). RF-43
  recoge también H-42. E1-1 y E1-3 citan RF-43, y entra en la tabla de E1.

### H-42 — Se acepta una fecha de comienzo anterior a hoy [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E1-1.
- **Qué regla:** una fecha de comienzo anterior al día de hoy se acepta sin ningún aviso.
  La fecha es una propuesta del diseñador; antes de generar el PDF, RF-22 comprueba lo
  que falta.
- **Dónde:** E1-1, CA-13. También afecta a E1-3.
- **Propuesta:** añadir a RF-1 que la fecha de comienzo puede ser anterior a hoy.
- **Decisión (12/12/2026):** se recoge en RF-43, junto con H-41, y no en RF-1: «Una fecha
  anterior a hoy es válida», con su ejemplo en la aceptación y el motivo que la enlaza
  con RF-22.

### H-43 — El ejemplo de RF-2 hace coincidir el correlativo con el año [RESUELTO]

- **Clasificación:** confirmado. Severidad: baja. Surge al escribir los criterios de E1-1.
- **Qué ocurre:** en la aceptación de RF-2, el correlativo coincide por casualidad con
  las dos últimas cifras del año (20260026, 20270027). Quien implemente o pruebe puede
  deducir una relación entre el año y el correlativo que no existe, y un test que solo
  use esos números no detectaría esa implementación errónea.
- **Evidencia:** RF-2, «el primer encargo creado en 2026 recibe el 20260025, y el
  siguiente el 20260026. Un encargo creado en 2027 después de esos dos recibe el
  20270027».
- **Propuesta:** mantener el 20260025 del primer encargo y cambiar el resto del ejemplo
  por números alejados del año, como en E1-1: después del 20260031 viene el 20260032, y
  un encargo creado en 2027 después de esos dos recibe el 20270033.
- **Decisión (12/12/2026):** aplicada la propuesta en la aceptación de RF-2: el primer
  encargo de 2026 recibe el 20260025; después del 20260031 viene el 20260032, y uno
  creado en 2027 después de esos dos recibe el 20270033. El enunciado, el motivo y el
  límite conocido de RF-2 no cambian.

## Reglas nuevas de las historias de E1 13/12/2026

### H-44 — Los entregables van en el orden en que se añaden [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E1-4.
- **Qué regla:** los entregables de un encargo se muestran en el orden en que se
  añadieron, y no se pueden reordenar.
- **Dónde:** E1-4, CA-8. Se nota también en E3, donde el contrato y el presupuesto
  simplificado listan los entregables (RF-25, RF-28).
- **Propuesta:** añadir a RF-9 que los entregables se muestran en el orden en que se
  añadieron, sin poder reordenarlos, y que el contrato y el presupuesto los listan en ese
  mismo orden.
- **Decisión (13/12/2026):** se recoge en una sola frase de RF-9, que vale para todos los
  sitios donde aparecen los entregables (el encargo, el desglose y el contrato), en lugar
  de repetirla en RF-21, RF-25 y RF-28: «Los entregables aparecen siempre en el orden en
  que se añadieron, en la herramienta y en el contrato, y no se pueden reordenar». La
  aceptación de RF-9 lleva el ejemplo de E1-4, CA-8, y el motivo va aparte.

### H-45 — El catálogo de entregables tiene contenido que no sale de la plantilla [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E1-4.
- **Qué ocurre:** la aceptación de RF-32 pide que el contenido de los catálogos coincida
  con el de `docs/flujo actual/`, pero la plantilla `tipos de entregables.odt` no tiene
  nombres cortos, y la descripción de la «Perspectiva peatonal interior con iluminación
  artificial nocturna» dice «*JPG», cuando las demás dicen «*.JPG».
- **Qué regla:** el nombre corto de cada tipo de entregable es el principio de su
  descripción, hasta «a una resolución» (por ejemplo, «Perspectiva peatonal exterior»), y
  la errata se corrige a «*.JPG».
- **Dónde:** E1-4, CA-7.
- **Propuesta:** ajustar la aceptación de RF-32: el contenido coincide con el de
  `docs/flujo actual/`, salvo los nombres cortos, que se toman del principio de cada
  descripción, hasta «a una resolución», y la errata «*JPG», que se corrige.
- **Decisión (13/12/2026):** aplicada en RF-32. La regla del nombre corto va en el
  enunciado («El nombre corto es el principio de la descripción, hasta “a una
  resolución”»); la aceptación recoge las dos excepciones a «coincide con el de
  `docs/flujo actual/`», con un ejemplo de nombre corto, y un motivo nuevo explica por
  qué existen.

### H-46 — La documentación va en el orden del catálogo [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E1-5.
- **Qué regla:** los tipos de documentación de un encargo aparecen en el orden del
  catálogo, sea cual sea el orden en que se añadieron. A diferencia de los entregables
  (H-44), cada tipo aparece una sola vez, y el catálogo ya sigue un orden lógico: planos,
  materiales y esquemas de elementos.
- **Dónde:** E1-5, CA-5. Se nota también en E3, en la cláusula de documentación del
  contrato (RF-26).
- **Propuesta:** añadir a RF-12 que los tipos de documentación aparecen siempre en el
  orden del catálogo, en la herramienta y en el contrato, sea cual sea el orden en que se
  añadieron.
- **Decisión (13/12/2026):** aplicada en RF-12, con un matiz que la propuesta no tenía:
  cuenta el orden que tenía cada tipo en el catálogo **al añadirse**, no el actual. Así,
  reordenar el catálogo o borrar un tipo no altera un encargo ya preparado, como pide
  RF-39, y un tipo borrado del catálogo conserva su sitio. RF-39 no cambia: su regla
  general ya lo cubre.

## Revisión adversarial 13/12/2026

### H-47 — La pausa del cronómetro se define de dos formas incompatibles [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta. Relacionado con H-21, pero distinto:
  aquel trataba si la pausa ocultaba lentitud al poner órdenes; este, que M-1 y RNF-1 no
  pausan lo mismo.
- **Qué ocurre:** M-1 pausa una sola ventana, de la primera orden a la última hora;
  RNF-1 pausa solo mientras se tocan órdenes y horas.
- **Evidencia:** M-1, «El cronómetro se para al empezar a poner las órdenes en el primer
  entregable y se reanuda cuando están puestas todas las horas» y «Cuenta […] añadir el
  entregable en la herramienta»; RNF-1, «con el cronómetro parado mientras se ponen las
  órdenes y las horas de los entregables» y «medidos con la misma pausa».
- **Escenario de fallo:** en la herramienta lo natural es añadir un entregable,
  estimarlo y pasar al siguiente. Con la definición de M-1, añadir los entregables 2 a
  n, escribir sus notas y elegir la documentación caen dentro de la pausa y no cuentan,
  en contra de «Cuenta […] añadir el entregable». En LibreOffice los bloques se duplican
  antes de estimar y sí cuentan. La cifra de la herramienta depende del orden de trabajo
  y sale a su favor, y dos personas que midan RNF-1 y M-1 sobre el mismo recorrido
  obtienen tiempos distintos.
- **Propuesta:** una sola definición en los dos sitios (pausar solo durante las acciones
  sobre órdenes y horas), o fijar el orden del recorrido al medir (primero todos los
  entregables y la documentación, después estimar), y anotar en las mediciones cómo se
  hizo.
- **Decisión (21/12/2026):** una sola ventana, la de M-1, con la que ya se midió la línea
  base. M-1 fija el orden al medir con la herramienta (primero todos los entregables, con
  sus notas, y después la estimación), RNF-1 remite a la pausa de M-1, y
  `mediciones-metricas.md` añade el orden a «Cómo se mide».

### H-48 — RF-4 exige conservar lo que RNF-7 permite perder [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** la aceptación de RF-4 no distingue entre un cambio confirmado y uno a
  medio escribir, ni entre arrancar de la forma documentada y el modo de demostración, y
  «cerrar la herramienta» admite dos lecturas.
- **Evidencia:** RF-4, «Tras cambiar un dato y cerrar la herramienta sin hacer nada más,
  el cambio sigue ahí»; RNF-7, «Lo que se está escribiendo en un campo en el momento del
  cierre se puede perder» y «Arrancarla sin ese directorio es un modo de demostración en
  el que se acepta perder los datos».
- **Escenario de fallo:** un test de RF-4 que escribe el proyecto y cierra sin salir del
  campo suspende con una implementación que cumple RNF-7; lo mismo en modo de
  demostración. Cerrar la pestaña y parar el proceso llevan a tests distintos. Los
  criterios de E1 ya lo evitan («ha pasado a otro dato», en E1-3 CA-9), pero el PRD sigue
  siendo ambiguo.
- **Propuesta:** en RF-4, decir «tras confirmar un cambio (RNF-7)», limitarlo a la forma
  documentada de arrancar y definir qué es cerrar la herramienta.
- **Decisión (21/12/2026):** la aceptación de RF-4 se limita a los cambios confirmados
  (RNF-7), con la herramienta arrancada de la forma documentada, y dice que cerrar es
  cerrar su ventana del navegador o pararla, también de forma inesperada. El enunciado,
  RNF-7 y los criterios de E1 y E2 no cambian.

### H-49 — Los valores manuales no tienen límites [RESUELTO]

- **Clasificación:** confirmado. Severidad: media. Afecta a E4 (RF-38) y E6 (RF-16,
  RF-20).
- **Qué ocurre:** ni la tarifa negociada ni los plazos manuales tienen un rango válido.
- **Evidencia:** RF-16, «La tarifa admite hasta 2 decimales», sin mínimo; RF-38,
  «sustituir el plazo de realización calculado por un valor manual en días laborables»;
  RF-20, «sustituir el plazo de cambios calculado por un valor manual»; no-alcance,
  «Solo un encargo urgente lo acorta».
- **Escenario de fallo:** no se puede escribir el escenario negativo: un agente acepta
  una tarifa de 0 o negativa, un plazo de realización de 0 días o uno manual mayor que el
  calculado, y otro los rechaza. El contrato podría salir con «Plazo de realización: 0
  días laborables», justo lo que JTBD-2 quiere evitar. Tampoco está claro si el plazo
  manual de un urgente puede ser mayor que el calculado.
- **Propuesta:** fijar en la aceptación de cada uno el rango válido y qué pasa fuera de
  él; por ejemplo, tarifa mayor o igual que 0, plazos enteros mayores o iguales que 1 y,
  en el urgente, un plazo no mayor que el calculado, si esa es la intención.
- **Decisión (21/12/2026):** la tarifa negociada (RF-16) es mayor o igual que 0, con
  hasta 2 decimales y sin máximo; 0 €/h se acepta, como en el catálogo. Los plazos
  manuales de realización (RF-38) y de cambios (RF-20) son enteros mayores o iguales que
  1, sin máximo; el de realización de un urgente puede ser mayor que el calculado. Un
  valor fuera de rango no se acepta y se conserva el anterior. RF-20 aclara que el mínimo
  solo se aplica al valor manual: en automático, sin horas, el plazo de cambios es 0.

### H-50 — M-1 dice que no depende de la complejidad del encargo, y sí depende [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** con la pausa sigue contando el trabajo que crece con el número de
  entregables y de documentos.
- **Evidencia:** M-1, «Al dejar fuera ese tiempo, la medida no depende de lo complejo
  que sea el encargo, y se puede comparar con la línea base»; sección 1, los pasos que
  más pesan son por entregable, como «insertar los textos de los entregables y de la
  especificación».
- **Escenario de fallo:** las peticiones nuevas las escriben otras personas sin control
  de su tamaño. Si salen de 1 entregable frente a los 3 de la línea base, la media baja
  de 17,7 minutos aunque la herramienta sea lenta por entregable, y la decisión de marzo
  se toma sobre una comparación sesgada.
- **Propuesta:** anotar en cada medición el número de entregables y de documentos, y
  comparar también los minutos por entregable, o pedir peticiones de tamaño parecido al
  de la línea base.
- **Decisión (21/12/2026):** cada medición apunta su número de entregables y de tipos de
  documentación. Si la media de entregables de las 4 ofertas no es la de la línea base,
  se comparan también los minutos con pausa por entregable, con los mismos umbrales, y si
  las dos comparaciones no coinciden, M-1 se trata como si cayera entre los umbrales. M-1
  corrige la frase de «Se podrá medir» y añade la comparación; `mediciones-metricas.md`
  añade las filas, y las de la línea base se rellenan al repetir el encargo 1.

### H-51 — No hay regla si ninguna oferta cumple el mes sin uso antes de marzo [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Qué ocurre:** el supuesto del calendario cubre tener 3 ofertas o menos, pero no que
  ninguna pueda hacerse tras un mes sin preparar ofertas.
- **Evidencia:** Supuestos, «Si ni siquiera caben 3, la revisión de marzo se hace con las
  que haya, siempre que una sea tras un mes sin preparar ofertas»; Restricciones, Plazo,
  «el MVP tiene que estar terminado y las 4 ofertas de M-1 hechas antes de esa fecha».
- **Escenario de fallo:** a 13/12/2026, la oferta tras un mes sin uso necesita el MVP
  terminado hacia principios de febrero de 2027. Si termina más tarde, ninguna oferta
  cumple la condición y el PRD no dice si se aplaza la revisión, se mide sin el mes de
  pausa o no se decide nada.
- **Propuesta:** añadir la regla para ese caso: aplazar la revisión a una fecha concreta,
  o aceptar ofertas sin el mes de pausa diciendo que la medida es más débil.
- **Decisión (21/12/2026):** la revisión de las métricas pasa a abril de 2027 (PA-2,
  restricción «Plazo», M-1, M-2, supuesto del calendario, `mediciones-metricas.md` y F-1
  de `decisions.md`; los ADR aceptados no se editan). Como abril tampoco garantiza la
  oferta tras un mes sin uso, el supuesto del calendario añade la regla para ese caso: la
  revisión se hace igual, diciendo que RNF-2 solo se midió la primera vez, y si la oferta
  tras un mes sin uso, hecha después, tiene alguna consulta a la documentación, se revisa
  la decisión.

### H-52 — No queda claro si la tarifa negociada se olvida al quitar la orden [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. El comportamiento se decidió en H-22 («lo
  fijado se olvida», la opción más sencilla), pero el texto del PRD no lo deja claro, y
  el revisor aporta un caso que H-22 no consideró. Afecta a E6.
- **Qué ocurre:** RF-39 no dice si «lo fijado» incluye la tarifa negociada de RF-16, y
  perderla no se avisa.
- **Evidencia:** RF-16, «El cambio se aplica a esa orden […] y a los entregables a los
  que se añada después»; RF-39, «Si se quita esa orden de todos los entregables del
  encargo, lo fijado se olvida, y si vuelve a entrar toma otra vez los valores del
  catálogo»; RF-42, «Si ningún otro entregable del encargo tenía esa orden, al volver a
  añadirla toma la tarifa del catálogo»; RF-9, los entregables no se pueden cambiar de
  tipo ni reordenar.
- **Escenario de fallo:** un encargo tiene un solo entregable, con la 140-100 negociada a
  30 €/h. El cliente pide otra resolución, que es otro tipo; como no se puede cambiar el
  tipo, el diseñador quita el entregable y añade otro, que trae la 140-100 a 22 €/h sin
  aviso. Si añade primero y quita después, la tarifa se conserva: el precio depende del
  orden de dos clics.
- **Propuesta:** decir en RF-39 si lo que se olvida incluye la tarifa negociada. Si la
  incluye, avisar al perder una tarifa negociada; si no, conservarla mientras dure el
  encargo.
- **Decisión (21/12/2026):** se mantiene lo decidido en H-22 y se escribe sin ambigüedad:
  al quitar una orden de todos los entregables del encargo se olvida también la tarifa
  negociada, sin aviso. RF-39 lo dice y lleva un motivo (el desglose muestra la tarifa al
  volver a añadirla, y quitar un entregable con horas ya pide confirmación), y la
  aceptación de RF-16 añade el caso. RF-42, la nota de E5 y el glosario no cambian.

### H-53 — No se dice dónde vive el texto fijo del contrato, y M-2 no contaría editarlo [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. Depende de D-11, aún abierta: ADR-0009 deja
  fuera el texto de la plantilla del contrato.
- **Qué ocurre:** la definición de retoque solo cubre editar un fichero del catálogo, no
  el texto del contrato.
- **Evidencia:** sección 1, «Cambiar el texto fijo del contrato […] sigue requiriendo
  intervención manual»; RF-34, «no hay forma, desde la herramienta, de cambiar el texto
  fijo»; M-2, «También cuenta como retoque tener que editar un fichero del catálogo
  durante una oferta»; glosario, Retoque.
- **Escenario de fallo:** si el diseño técnico pone el texto del contrato en un fichero
  editable, el diseñador puede ajustar una cláusula antes de generar. El PDF sale limpio
  y M-2 no lo cuenta, y puede dar 0 de 4 justo en el caso que debería llevar a su
  abandono («elegir no basta y hace falta redactar»).
- **Propuesta:** en M-2 y en el glosario, contar como retoque cualquier edición del texto
  del contrato durante una oferta, y decir en el PRD si ese texto es configurable por
  fichero.
- **Decisión (21/12/2026):** un retoque es una corrección para que una oferta concreta
  diga lo acordado, no un cambio que el diseñador quiere para todos los contratos a partir
  de entonces (otra redacción, una cláusula nueva, otra forma de prestar el servicio). M-2
  y el glosario lo dicen así: editar el catálogo o el texto del contrato solo para cubrir
  lo pedido en esa oferta es un retoque; si el cambio se queda para las siguientes, no lo
  es. Cambia la regla anterior del catálogo, que lo contaba siempre. Dónde vive el texto
  del contrato lo decide D-11; RF-34 y la sección 1 no cambian.

### H-54 — RF-24 no incluye los datos del diseñador [RESUELTO]

- **Clasificación:** confirmado. Severidad: media-baja. El enunciado de RF-33 obliga a
  tomar los tres datos del fichero; el hueco está en las aceptaciones. Afecta a E3.
- **Qué ocurre:** ningún RF dice que el contrato muestre el nombre y el email del
  diseñador, y la aceptación de RF-33 solo comprueba el IBAN.
- **Evidencia:** RF-24 lista «cliente, proyecto, número y fecha del contrato; importe
  total […]; validez del presupuesto», sin los datos del diseñador; RF-33, Aceptación,
  solo el IBAN; glosario, Diseñador, «En el contrato aparece con sus datos (nombre,
  email e IBAN)».
- **Escenario de fallo:** los tests de RF-24 no comprueban el nombre ni el email. Una
  implementación que los deje fijos en el texto de la plantilla pasa todos los tests, y
  con los datos reales configurados el PDF sigue mostrando los de ejemplo, o los reales
  acaban en el repositorio, en contra de la restricción de privacidad.
- **Propuesta:** añadir a RF-24 el nombre, el email y el IBAN del diseñador, y ampliar la
  aceptación de RF-33 a los tres datos.
- **Decisión (21/12/2026):** RF-24 pasa a llamarse «Datos del encargo y del diseñador
  en el contrato», añade el nombre, el email y el IBAN del diseñador a su lista, y su
  aceptación compara cada dato con el del encargo o con el del diseñador. La aceptación
  de RF-33 comprueba los tres datos. RF-30, RF-39 y el glosario no cambian.

## Hallazgos al sacar las historias de E2 21/12/2026

### H-55 — No se dice qué plazo de realización tiene un encargo sin horas [RESUELTO]

- **Clasificación:** hueco. Severidad: baja. Surge al sacar las historias de E2 (E2-H4).
- **Qué ocurre:** RF-18 calcula el plazo de realización como el total de horas entre 8,
  redondeado hacia arriba, pero no dice qué se muestra cuando el encargo aún no tiene
  horas, que es lo habitual mientras se prepara (RF-41: las órdenes llegan sin horas).
- **Evidencia:** RF-18, «el total de horas del encargo dividido entre 8 y redondeado
  hacia arriba, expresado en días laborables»; su aceptación solo trae 33,2 h y 32 h.
- **Escenario de fallo:** un agente muestra 0 días, otro 1 día como mínimo y otro deja el
  plazo vacío; los criterios de E2-H4 no tienen una regla en la que apoyarse.
- **Propuesta:** con 0 horas, el plazo de realización es de 0 días laborables, y el de
  cambios, el doble, 0 días. Recogerlo en la aceptación de RF-18. Que el contrato no
  salga con un plazo de 0 días es cosa de RF-22 (comprobar que el encargo está completo).
- **Decisión (21/12/2026):** se añade a la aceptación de RF-18 que un encargo sin horas
  da 0 días, con un motivo que remite a RF-22. RF-19, RF-22 y el glosario no cambian.

## Reglas nuevas de las historias de E2 21/12/2026

### H-56 — Las órdenes de un entregable se ordenan por código [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E2-H2.
- **Qué regla:** las órdenes de un entregable se muestran siempre ordenadas por código,
  sea cual sea el orden en que se añadieron. Una orden quitada y vuelta a añadir recupera
  su sitio.
- **Dónde:** E2-H2, CA-3 y CA-8. Se nota en el desglose de la estimación (RF-21).
- **Propuesta:** añadir a RF-14, o a RF-21, que las órdenes de cada entregable aparecen
  ordenadas por código, como en la hoja de presupuesto.
- **Decisión (21/12/2026):** se recoge en RF-21, con una sola frase que vale para todo el
  desglose, como hace RF-9 con los entregables, y un ejemplo en su aceptación. RF-14,
  RF-41, el contrato y el glosario no cambian.
- **Reemplazada (22/12/2026):** por la decisión de H-71. Las órdenes van según su lugar en
  el catálogo, no por código.

### H-57 — La plantilla repite el código 110-100 [RESUELTO]

- **Clasificación:** errata de la plantilla. Surge al escribir los criterios de E2-H2.
- **Qué ocurre:** la hoja «órdenes de trabajo» de la plantilla de presupuesto da el
  código 110-100 a dos órdenes, «Presupuestos – misc» y «Presupuestos – presupuesto para
  futuro cliente». RF-32 exige códigos únicos y que el catálogo coincida con la plantilla,
  y solo recoge dos excepciones.
- **Dónde:** E2-H2, CA-4.
- **Propuesta:** añadir a la aceptación de RF-32 una tercera excepción: «Presupuestos –
  presupuesto para futuro cliente» tiene en el catálogo el código 110-101.
- **Decisión (21/12/2026):** no procede. La plantilla de presupuesto ya da el código
  110-101 a «Presupuestos – presupuesto para futuro cliente»; la repetición solo está en
  la copia de la hoja del ejemplo 20240024. El PRD no cambia, y E2-H2, CA-4, se refiere a
  la plantilla.

## Revisión adversarial 21/12/2026

### H-58 — M-2 excluye justo lo que debe detectar: editar una cláusula para una sola oferta [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta. Lo introduce la decisión de H-53.
- **Qué ocurre:** M-2 no cuenta como retoque lo que deja fuera el no-alcance, y el
  no-alcance incluye editar cláusulas; el glosario, en cambio, cuenta como retoque editar
  el texto del contrato para una sola oferta.
- **Evidencia:** M-2, Definición, «Tampoco cuenta como retoque añadir lo que el MVP deja
  fuera a propósito (no-alcance)»; M-2, Se podrá medir, «salvo lo que deja fuera el
  no-alcance»; no-alcance, «Editar cláusulas del contrato | Principio "se elige, no se
  redacta"»; glosario, Retoque, «o en el texto del contrato solo para esa oferta».
- **Escenario de fallo:** si en abril se lee que editar cláusulas está en el no-alcance y
  no cuenta, M-2 no puede llegar nunca al abandono por haber tenido que redactar, que es
  justo el que tumba el principio «se elige, no se redacta» («elegir no basta y hace
  falta redactar»).
- **Propuesta:** en M-2, limitar la excepción del no-alcance a lo que el contrato válido
  del MVP deja fuera (las entradas que no son entregables, por ejemplo) y decir de forma
  explícita que retocar el texto de una cláusula para una sola oferta sí es retoque,
  aunque «editar cláusulas» esté en el no-alcance.
- **Decisión (21/12/2026):** no procede. El no-alcance «Editar cláusulas del contrato»
  significa que la herramienta no tiene casos de uso para cambiar el texto fijo; editar
  una plantilla, un fichero o el código no es usar la herramienta. Un cambio que el
  diseñador quiere para todos los contratos a partir de entonces (otra forma de prestar
  el servicio, una condición nueva) no es un retoque ni incumple el MVP. Un retoque de
  M-2 es cualquier corrección que muestra que la herramienta no hizo bien su trabajo
  dentro de su alcance, sus specs y sus requisitos, y M-2 y el glosario ya lo dicen así
  desde H-53. Para quitar la lectura literal, la fila del no-alcance pasa a decir
  «Editar cláusulas del contrato desde la herramienta», como RF-34.

### H-59 — Un plazo de cambios manual puede quedar más corto que el de realización [RESUELTO]

- **Clasificación:** confirmado. Severidad: media. Afecta a E6.
- **Qué ocurre:** el valor manual del plazo de cambios se queda fijo aunque crezca el de
  realización, sin ninguna comprobación.
- **Evidencia:** RF-20, «un número entero de días laborables mayor o igual que 1 […] Si
  se pone un valor manual, se queda fijo» y «Con un valor manual de 7 días, al añadir
  horas el plazo sigue en 7»; glosario, Plazo de realización, el plazo de cambios
  «empieza a contar el mismo día pero dura más».
- **Escenario de fallo:** en un encargo no urgente con 7 días de cambios manuales, el
  diseñador añade horas hasta 10 días de realización. El contrato da 7 días para pedir
  cambios en un trabajo que termina el día 10, y RF-22 no lo detiene.
- **Propuesta:** decidir la regla y escribirla en RF-20 con su escenario: por ejemplo,
  que el valor manual no pueda ser menor que el de realización, o que RF-22 lo avise
  antes de generar.
- **Decisión (25/12/2026):** en un encargo no urgente, con un plazo de cambios menor que el
  de realización, no se genera el PDF y se avisa (RF-22). El valor manual se sigue pudiendo
  poner y queda fijo (RF-20), porque rechazarlo no bastaría: las horas pueden crecer
  después. Si los dos plazos son iguales, se genera. En un encargo urgente no se comprueba.
  El glosario deja de decir que el plazo de cambios siempre dura más que el de realización.

### H-60 — Ampliar un catálogo para atender una petición no lo registra ninguna métrica [RESUELTO]

- **Clasificación:** dudoso. Severidad: alta. Que un cambio permanente del catálogo no
  sea retoque se decidió en H-53; lo nuevo es que con eso nada pone a prueba el supuesto
  de los catálogos, y que no está claro si ese tiempo cuenta en M-1.
- **Qué ocurre:** editar el catálogo para una petición, si el cambio se queda, no cuenta
  en M-2, y su tiempo, hecho fuera de la herramienta, no se sabe si cuenta en M-1.
- **Evidencia:** M-2, Se podrá medir, «Si el cambio se queda para las siguientes, no
  cuenta»; M-1, Definición, «Los retoques fuera de la herramienta no cuentan aquí,
  porque los cuenta M-2»; §9, «Los catálogos, editados por fichero, cubren las variantes
  que hagan falta»; §4, «Cambiarlos supone editar ficheros (sección 2), y debería ser
  raro».
- **Escenario de fallo:** cada una de las 4 ofertas obliga a añadir un tipo de
  entregable al catálogo, editando el fichero y reiniciando. M-1 y M-2 salen limpias, y
  el supuesto de los catálogos y que editarlos sea raro nunca se comprueban.
- **Propuesta:** decir en M-1 que el tiempo de editar ficheros y reiniciar para atender
  la oferta que se mide cuenta en el cronómetro, y apuntar en cada medición cuántas
  ediciones del catálogo hicieron falta, con un umbral (por ejemplo, si se edita en 2 de
  4 ofertas, se revisa el supuesto).
- **Decisión (26/12/2026):** se aplica la propuesta. M-1 cuenta el tiempo de editar el
  catálogo y reiniciar para la oferta que se mide, cada medición apunta las ediciones y
  su motivo, y con ediciones en 2 o más de las 4 ofertas se revisa el supuesto de los
  catálogos, sin que sea un umbral de abandono. M-2 no cambia.

### H-61 — No está claro cuándo se recalculan los totales: mientras se escribe o al salir del campo [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. La guía de interfaz guarda al salir del
  campo, pero el PRD no dice cuándo cambian los totales.
- **Qué ocurre:** RF-17 pide recalcular sin ningún paso adicional, y RNF-7 da un cambio
  por confirmado al salir del campo.
- **Evidencia:** RF-17, «Todo se recalcula al cambiar cualquier dato, sin ningún paso
  adicional»; RNF-7, «Un cambio queda confirmado al salir del campo donde se escribe»;
  RNF-5, «tiempo hasta que se ven los totales actualizados tras un cambio».
- **Escenario de fallo:** una implementación recalcula con cada tecla y otra al salir del
  campo; el test de RNF-5 empieza a contar el segundo en momentos distintos, y en la
  segunda el diseñador revisa totales que no reflejan las horas que acaba de escribir.
- **Propuesta:** decir en RF-17 en qué momento cuenta como cambiado un dato que se está
  escribiendo, y alinearlo con el punto de partida de RNF-5.
- **Decisión (21/12/2026):** se recalcula cuando el cambio se confirma (RNF-7): al salir
  del campo, al elegir una opción o al añadir o quitar algo. «Sin ningún paso adicional»
  significa que no hay que pedir que se recalcule ni que se guarde. RF-17 lo dice así y
  RNF-5 mide desde que se confirma el cambio. Coincide con la guía de interfaz y con la
  prueba de concepto de ADR-0004; E2-H3, E2-H4 y RF-20 no cambian.

### H-62 — RF-39 da por hecha una confirmación al quitar un entregable que ningún requisito pide [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. La confirmación está en la guía de
  interfaz y en E2-H1 (CA-14), no en el PRD; el motivo de RF-39 se escribió en H-52.
- **Qué ocurre:** el motivo de RF-39 se apoya en una confirmación que RF-11 no pide.
- **Evidencia:** RF-39, Motivo, «quitar un entregable con horas ya pide confirmación»;
  RF-11, «El sistema debe permitir quitar un entregable […] Con él desaparecen su
  estimación y su entrada en el presupuesto», sin confirmación en su aceptación.
- **Escenario de fallo:** quien implementa RF-11 desde el PRD quita el entregable con un
  clic. Con el guardado automático y sin deshacer, un clic equivocado borra las horas y,
  si era el único con esa orden, la tarifa negociada (RF-39). La salvaguarda en la que se
  apoya la decisión de olvidar lo fijado no existe para el PRD.
- **Propuesta:** añadir a RF-11 la confirmación cuando el entregable tiene horas, con su
  escenario, o quitar de RF-39 el motivo que la da por hecha.
- **Decisión (21/12/2026):** RF-11 pide confirmación al quitar un entregable con horas,
  con su aceptación (si se cancela, sigue con sus horas; uno sin horas se quita sin
  preguntar) y un motivo. Así el PRD recoge lo que ya decían la guía de interfaz y E2-H1
  (CA-14), y el motivo de RF-39 queda fundado. RF-39 y E1-H4 no cambian.

### H-63 — No se define qué pasa si el mismo encargo está abierto en dos vistas [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. La guía de interfaz cubre que una pestaña
  con un dato antiguo no deshace lo cambiado en otra, pero no el encargo bloqueado.
- **Qué ocurre:** ningún requisito dice qué hace una vista desactualizada de un encargo
  que otra vista ha bloqueado o cambiado.
- **Evidencia:** RF-40, «En ese estado no se puede editar ni añadir nada, ni volver a
  generar el PDF»; RNF-7, «0 cambios confirmados perdidos»; RF-4, «Cerrar la herramienta
  es cerrar su ventana del navegador».
- **Escenario de fallo:** con el encargo abierto en dos pestañas, en una se genera el PDF
  y el encargo pasa a «PDF generado»; la otra sigue en «en preparación», y un cambio
  hecho en ella se guarda sobre un encargo bloqueado, rompiendo que el encargo coincide
  siempre con su último PDF.
- **Propuesta:** un escenario de aceptación en RF-40 (y en RNF-7): una vista
  desactualizada no puede editar un encargo bloqueado ni pisar un cambio confirmado desde
  otra vista.
- **Decisión (21/12/2026):** la aceptación de RF-40 añade que, con el encargo abierto en
  dos ventanas, si en una se genera el PDF, desde la otra no se puede cambiar nada ni
  generar: el intento no cambia nada y avisa. El umbral de RNF-7 añade que un cambio
  confirmado solo sustituye el dato que cambia y que, si las dos ventanas cambian el
  mismo dato, vale el último confirmado. Coincide con la guía de interfaz; RF-4, el
  glosario y las métricas no cambian.

### H-64 — El plan B de M-1 rompe su condición de que nada esté decidido de antemano [RESUELTO]

- **Clasificación:** dudoso. Severidad: media. El plan B se decidió en H-29; lo nuevo es
  que no se registra ni se limita su efecto.
- **Qué ocurre:** si el diseñador escribe una petición, ya ha decidido sus entregables,
  notas y documentación, que es la parte que M-1 cronometra.
- **Evidencia:** M-1, Población, «sin entregables, órdenes ni horas decididas de
  antemano. Las 4 peticiones las escriben otras personas […] Si no se consiguen
  peticiones de otras personas, las que falten las escribe el diseñador a partir de los
  contratos del registro».
- **Escenario de fallo:** las ofertas del plan B salen más rápidas y la media se inclina
  a favor de la herramienta, sin que quede registrado cuáles salieron de él.
- **Propuesta:** apuntar en cada medición quién escribió la petición y no dar M-1 por
  cumplida si el umbral solo se alcanza gracias a las peticiones del diseñador, o limitar
  el plan B a una sola oferta.
- **Decisión (21/12/2026):** las 4 peticiones ya están escritas por otra persona, así que
  hoy el plan B no se usa. Para el caso de que haya que sustituir alguna, M-1 dice que
  cada medición apunta quién escribió la petición y que, si el umbral objetivo solo se
  alcanza con las peticiones del diseñador, M-1 se trata como si cayera entre los
  umbrales. `mediciones-metricas.md` ya apunta el autor y no cambia.

## Reglas nuevas de las historias de E3 22/12/2026

### H-65 — Con un dato no válido en pantalla no se genera el PDF [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E3-H1.
- **Qué regla:** si en la página del encargo hay un dato no válido sin corregir, como una
  fecha de comienzo «31/02/2027» o unas horas «1,234», el PDF no se genera y se indica qué
  dato hay que corregir. Sin esta regla, el contrato saldría con el valor anterior, que es
  el que conserva el encargo, y no con lo que el diseñador ve en pantalla.
- **Dónde:** E3-H1, CA-15. Vale también al volver a generar (E5) y para los datos que se
  escriben a mano en E4 y E6.
- **Propuesta:** añadir a RF-22 que no se genera el PDF mientras haya en pantalla un dato
  no válido, y que se indica cuál es.
- **Decisión (22/12/2026):** se recoge en RF-22, con un ejemplo en su aceptación y el
  motivo aparte. Vale para cualquier dato que se escriba en la página del encargo, también
  los que añadan E4 y E6. RF-43 no cambia: sigue diciendo qué fecha es válida.

### H-66 — Qué caracteres se sustituyen en el nombre del PDF y qué pasa si no cabe [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E3-H1.
- **Qué regla:** en el nombre del fichero se sustituyen por «-» los caracteres
  `/ \ : * ? " < > |`, que no valen en Linux o en Windows, porque el PDF se envía a clientes
  que pueden usar cualquiera de los dos. Si el nombre no cabe en los 255 bytes que admite
  el sistema, se recorta el cliente. En el contrato, el cliente sale entero.
- **Dónde:** E3-H1, CA-11. Se nota también en E5, que sustituye o borra el PDF anterior
  por su nombre.
- **Propuesta:** decir en RF-23 cuáles son esos caracteres y que el cliente se recorta en
  el nombre del fichero si no cabe.
- **Decisión (22/12/2026):** se recoge en RF-23, con la lista de caracteres y tres
  ejemplos en su aceptación. El límite de 255 bytes no va al PRD, porque es del sistema de
  ficheros: allí se dice que el cliente se recorta si el nombre es demasiado largo.

### H-67 — Un plazo de un solo día se escribe en singular [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E3-H1.
- **Qué regla:** con un plazo de un día, el contrato dice «1 día laborable, que empezará a
  contar», en lugar de «1 días laborables, que empezarán a contar», que es lo que daría la
  plantilla.
- **Dónde:** E3-H1, CA-8. Se nota también en E4, donde el plazo de realización de un
  encargo urgente se escribe a mano.
- **Propuesta:** añadir a RF-24 que el texto fijo concuerda con el número de días de cada
  plazo.
- **Decisión (22/12/2026):** se recoge en RF-24, con los dos ejemplos en su aceptación. Es
  la única variación del texto de la plantilla, y no la elige el diseñador, así que RF-34
  no cambia.

### H-68 — Cabeceras, títulos y separación de la nota en el presupuesto del contrato [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E3-H2.
- **Qué regla:** la tabla del presupuesto lleva las cabeceras «Concepto» e «Importe», y
  sus tres importes se titulan «Subtotal», «IVA (21 %)» y «Total», como en la página del
  encargo. En cada línea, un punto separa el nombre corto de la nota: «Perspectiva peatonal
  interior. Vista de zona de baño».
- **Dónde:** E3-H2, CA-1 y CA-2. Se nota también en E4, que añade a la misma tabla la línea
  «Recargo por urgencia (50 %)».
- **Propuesta:** añadir a RF-28 esas cabeceras, esos títulos y esa separación, junto a los
  títulos que ya fija.
- **Decisión (22/12/2026):** se recoge en RF-28, junto a los títulos que ya fijaba, con un
  ejemplo de la separación en su aceptación. El título del recargo y el glosario no
  cambian.

### H-69 — El apartado «Conformidad» no se parte entre dos páginas [RESUELTO]

- **Clasificación:** regla nueva. Surge al escribir los criterios de E3-H3.
- **Qué regla:** el título «Conformidad», su texto, la firma del diseñador y los nombres del
  cliente y del diseñador van siempre en la misma página. RNF-4 enumera los defectos de
  maquetación que se cuentan, y este no está: la revisión visual no lo contaría.
- **Dónde:** E3-H3, CA-7. Se nota también en los contratos de E4, E5 y E6.
- **Propuesta:** añadir a la métrica de RNF-4 el apartado «Conformidad» partido entre dos
  páginas.
- **Decisión (22/12/2026):** se recoge en la métrica de RNF-4, que dice qué partes forman
  el apartado. El umbral, la condición y la forma de medirlo no cambian, y RNF-4 ya se
  aplica a RF-30.

### H-70 — El contrato lleva el logotipo de 3DMagister [RESUELTO]

- **Clasificación:** regla nueva. Surge al dividir E3-H1 en tickets.
- **Qué regla:** la plantilla actual del contrato lleva en la cabecera el logotipo de
  3DMagister, pero el PRD solo habla de su texto. Sin esta regla, el contrato podría salir
  sin él y cumplir todos los requisitos.
- **Dónde:** E3-H1, CA-19.
- **Propuesta:** añadir a RF-24 que el contrato lleva el logotipo de la plantilla.
- **Decisión (22/12/2026):** se recoge en RF-24. El logotipo es fijo, como el texto de la
  plantilla.

## Hallazgos al sacar las historias de E5 22/12/2026

### H-71 — RF-21 ordena las órdenes por código, y RF-39 y lo entregado, por el catálogo [RESUELTO]

- **Clasificación:** contradicción. Hay que resolverla antes de escribir los criterios de
  E5-H1.
- **Qué ocurre:** RF-21 dice que las órdenes de un entregable van por código. RF-39, el
  glosario y las specs de E2 dicen que siguen su lugar en el catálogo. H-56 decidió el
  orden por código, y E2 se entregó con el del catálogo sin cambiar RF-21.
- **Evidencia:** RF-21, «Las órdenes de cada entregable aparecen siempre ordenadas por
  código»; RF-39, «El lugar de una orden en el catálogo es la excepción: se pone al día en
  el encargo»; glosario, Lugar en el catálogo, «Es el que da el orden en que se ven las
  órdenes de un entregable»; E2-H2, CA-3, «Las órdenes de un entregable van en el orden del
  catálogo»; `openspec/specs/estimates/spec.md`, «Las órdenes siguen el orden del catálogo,
  aunque no sea el de los códigos».
- **Escenario de fallo:** el diseñador pone en su catálogo la 140-102 antes que la 140-101.
  La herramienta las muestra en ese orden, y RF-21 dice que debe salir antes la 140-101. Con
  el catálogo que trae la herramienta no se nota.
- **Propuesta:** cambiar RF-21, su aceptación y su motivo para que digan que las órdenes
  van en el orden del catálogo, que es lo que ya está entregado y en el glosario, y anotar
  en H-56 que esa decisión se reemplaza.
- **Decisión (22/12/2026):** vale el orden del catálogo, como ya se decidió el 21/12/2026 al
  revisar E2-H1.T1. RF-21 lo dice en su enunciado, con un ejemplo en su aceptación y el
  motivo al día. RF-39 y el glosario añaden que el lugar de una orden también se pone al día
  al añadirla a un entregable. El código, las specs y los criterios de E2 no cambian.

## Hallazgos al sacar las historias de E4 24/12/2026

### H-72 — RF-27 pide no mencionar el plazo de cambios, y el texto fijo lo nombra en dos sitios [RESUELTO]

- **Qué ocurre:** en un encargo urgente se quita el párrafo del plazo de cambios, pero en
  las condiciones particulares siguen el título «Tiempo del servicio y de cambios» y la
  cláusula del objeto, que cita «tiempo del servicio y cambios». Una implementación podría
  cambiar esos textos y otra dejarlos.
- **Evidencia:** RF-27, «no menciona el plazo de cambios en las condiciones particulares».
- **Decisión (24/12/2026):** solo se quita el párrafo; el título y la cita son texto fijo y
  no cambian. RF-27 lo dice así y aclara, además, que la cláusula «Urgencias» que depende
  del encargo es la de las condiciones particulares. La de las generales sale siempre,
  porque esas condiciones son genéricas y explican toda la prestación del servicio. RF-24
  pide el plazo de cambios solo si el encargo no es urgente. Lo entregado en E3 no cambia.

## Reglas nuevas de las historias de E4 24/12/2026

### H-73 — El plazo de realización acordado no cambia al cambiar las horas [RESUELTO]

- **Regla:** en un encargo urgente, el plazo de realización puesto a mano se queda fijo
  aunque cambien las horas, hasta que el diseñador vuelva al calculado. En ese momento sale
  de las horas que haya. Está en E4-H3, CA-4 y CA-5.
- **Por qué es nueva:** RF-38 permite sustituir el plazo calculado y volver a él, pero no
  dice qué pasa si entre medias cambian las horas. RF-20 sí lo dice para el plazo de
  cambios.
- **Propuesta:** añadir a RF-38 que el valor manual se queda fijo hasta volver al calculado,
  como en RF-20, y a su aceptación, el caso: con un valor manual de 3 días, al bajar de
  33,2 a 32 horas el plazo sigue en 3, y al volver al calculado muestra 4.
- **Decisión (24/12/2026):** se aplica la propuesta. RF-38 lo dice en su enunciado y en su
  aceptación. Su motivo añade que el valor manual es el plazo acordado con el cliente, y
  aclara que es la urgencia la que no cambia las horas. Los criterios de E4-H3 no cambian.
