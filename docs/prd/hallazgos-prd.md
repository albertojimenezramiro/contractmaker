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

### H-21 — La pausa del cronómetro puede ocultar que la herramienta sea más lenta poniendo órdenes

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

### H-22 — No queda claro si la tarifa negociada es del encargo o de cada línea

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

### H-23 — Los umbrales de M-1 son absolutos y se fijaron antes de tener la línea base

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

### H-24 — No se dice si el importe de cada orden se redondea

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

### H-25 — No se sabe qué cuenta como «PDF generado» si se cancela el «guardar como»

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

### H-26 — La firma obligatoria bloquea a los evaluadores y empuja a subir datos reales al repositorio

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

### H-27 — Falta poder quitar una orden de un entregable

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

### H-28 — Al volver a generar, la fecha de comienzo puede quedar antes que la del contrato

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

### H-29 — Las métricas no pueden validar el uso real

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

### H-30 — Se puede marcar «enviado» un encargo editado después del último PDF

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

### H-31 — El PRD excluye ajustar a mano el plazo de realización de un no urgente sin dar motivo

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
