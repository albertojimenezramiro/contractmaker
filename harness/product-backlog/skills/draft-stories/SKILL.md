---
name: draft-stories
description: Descompone una épica del backlog en historias de usuario (Como/Quiero/Para), sin criterios de aceptación todavía. Recorre el «Terminada cuando» de la épica paso a paso, convierte en futuros criterios lo que solo limita, cruza con los RF y valida con INVEST. Las itera con la persona y, tras su aprobación, escribe un fichero por historia y su orden en el README de la épica. Usar con las épicas escritas, una épica cada vez, antes de los criterios de aceptación.
argument-hint: "<E-n o carpeta de la épica>"
disable-model-invocation: true
---

# Historias de una épica

Descompón una épica en historias de usuario: fragmentos de valor que una persona puede
usar y notar, lo bastante pequeños para entregarse por separado. Se acuerdan primero las
historias con su descripción; los criterios de aceptación van después, con
`/product-backlog:write-acceptance-criteria`.

Las historias hablan de lo que necesita el usuario; los RF, de lo que debe cumplir el
sistema. Por eso se parte de la épica, no de los requisitos: **no hagas una historia por
cada RF**.

Argumento (épica): $ARGUMENTS

## Fase 0: Entrada

1. **Épica.** Localiza `docs/backlog/E<n>-*/README.md` por el id o la carpeta de
   `$ARGUMENTS`. Si no hay argumento o no existe, lista las épicas del índice
   (`docs/backlog/README.md`) y pregunta cuál. Léela entera.
2. **PRD.** La ruta enlazada en el índice del backlog o, si no, `docs/prd/prd.md`. Úsalo
   solo para leer los jobs de la épica, el texto de sus RF, el detalle de sus candidatos
   del alcance, sus RNF y el recorrido de punta a punta. Lo que no está en la épica no
   entra en sus historias.
3. **Hallazgos del PRD.** Si `docs/prd/hallazgos-prd.md` tiene hallazgos sin `[RESUELTO]`
   que afecten a los jobs o RF de esta épica, avisa y enuméralos. Propón resolverlos antes
   con `/product-definition:write-prd`, y respeta lo que decida la persona.
4. **Glosario.** Si existe `docs/glossary.md`, usa sus términos en las historias.
5. **Historias de otras épicas.** Si hay, léelas solo para detectar dependencias. **No las
   tomes como modelo** para dividir esta: cada épica se divide por su propio recorrido.
6. **Historias de esta épica.** Si ya tiene, pregunta si se revisan o se empieza de nuevo.
   Nunca borres un fichero de historia sin aprobación explícita; los ids de las que se
   descarten no se reutilizan.

## Fase 1: Propuesta

### Método, en este orden

1. **Divide el «Terminada cuando» en pasos del recorrido del usuario.** Muéstralos.
2. **Una historia por cada paso en el que el usuario puede hacer algo que antes no
   podía.** La pregunta es: después de esto, ¿el usuario consigue algo nuevo?
3. **Lo que solo limita no es una historia.** Si no añade nada, sino que restringe algo
   que ya existe (obligatoriedad, valores por defecto, reglas fijas, límites), será un
   criterio de aceptación de otra historia. Una regla que se nota en varias historias va a
   la primera donde se nota; en las demás, solo si allí se comporta distinto.
4. **Cruza con los RF.** Cada RF de la épica acaba en al menos una historia: como historia
   propia o como futuro criterio de otra. Cada candidato del alcance de la épica queda
   cubierto.
5. **Valida con INVEST** y redimensiona.

### Cómo se redacta

```
<título corto>
Como <rol> que <situación>, quiero <qué quiere conseguir>, para <beneficio>.
Disparador: <momento concreto en que lo necesita>
Job: <JTBD-n del que sale el «para»>
RF: <lista explícita>
```

- **El rol es alguien que nota el valor.** «Como sistema de…» o «como API» es una señal:
  busca la persona que hay detrás (quien integra, quien opera, quien recibe el
  resultado). Si el producto tiene un solo rol, el rol aporta poco; la situación, mucho.
- **La situación sale del disparador**, que puede ser una acción del usuario, un momento
  del tiempo («al cerrar el mes») o algo externo («cuando llega un pedido»). No repite el
  «quiero».
- **El «quiero» dice qué quiere conseguir, sin solución:** ni interfaz ni tecnología,
  salvo que el PRD fije esa superficie como parte del contrato del producto (los comandos
  de una CLI, las operaciones de una API pública).
- **El «para» sale de un job** y no repite el «quiero».
- **Si no encuentras disparador o job, dilo; no lo inventes.**

### Historias sin disparador o sin job claros

Un «Como <rol>,» sin situación indica que no está claro cuándo ni por qué se necesita.
Antes de eliminarla o fusionarla:

1. **Busca el disparador** pensando en un caso concreto: ¿en qué momento necesita alguien
   hacer esto? Si aparece, va a la situación.
2. Si además el «para» sale de un job, la historia se sostiene sola: era un problema de
   redacción.
3. **Si su «para» coincide con el de otra historia,** pueden fusionarse si tienen el mismo
   disparador y juntas siguen siendo pequeñas. Si alguna tiene riesgos o reglas propias
   (una operación irreversible, por ejemplo), se mantienen separadas.
4. Si no aparecen ni disparador ni job, plantéalo como duda: quizá sobra, o quizá falta un
   job en el PRD.

### INVEST

- **Independent:** sin dependencias bloqueantes. Un agente puede trabajarla sin que le
  falte el contexto de una historia que aún no existe. El orden dentro de la épica es
  normal; un ciclo, no.
- **Negotiable:** dice qué, no cómo; se puede ajustar.
- **Valuable:** el valor está escrito. Si no se describe, quien la implemente se lo
  inventará.
- **Estimable:** hay contexto suficiente para estimar sin adivinar.
- **Small:** cabe en un sprint y en una sesión de trabajo con un agente sin que el
  contexto se rompa.
- **Testable:** se puede imaginar cómo se comprobaría.

Si una historia no aporta valor por sí misma, fusiónala. Si es demasiado grande, divídela:

- por pasos del recorrido (crear, y después cambiar de estado);
- por variaciones de una regla (con fecha y sin fecha);
- por camino feliz y errores, solo si el error deja algo que valga por sí mismo;
- por operaciones (editar y borrar), si tienen valor distinto.

### Qué presentas

En la conversación, sin escribir ningún fichero:

1. Los pasos del recorrido.
2. Las historias, en orden, con el formato de arriba.
3. Una tabla RF → historia, indicando si el RF **es** la historia o será **criterio** de
   ella.
4. Las historias que consideraste y fusionaste o convertiste en criterio, y por qué.
5. Los incumplimientos de INVEST que encuentres (sobre todo Independent, Valuable y
   Small), con su motivo, incluidas las dependencias con otras épicas.
6. Lo que se sale del alcance de la épica, marcado como fuera, sin incluirlo.
7. Tus dudas.

## Fase 2: Iterar

Ajusta con la persona, como mucho 3 preguntas o propuestas por ronda, hasta que diga que
están listas para verificar.

## Fase 3: Verificar

Antes de pedir la aprobación final, comprueba y presenta:

- **Cobertura:** cada RF y cada candidato del alcance de la épica están en alguna
  historia, como historia o como futuro criterio.
- **Recorrido:** juntas, las historias permiten observar el «Terminada cuando» de la
  épica.
- **Redacción:** ningún «quiero» describe interfaz o tecnología fuera del contrato del
  PRD; ningún «para» repite el «quiero»; ninguna situación repite el «quiero»; cada
  historia tiene disparador y job, o su ausencia está aceptada como duda.
- **Dependencias:** sin ciclos, y coherentes con el orden.
- **Fidelidad:** no aparece nada que no esté en el PRD.

Corrige lo que falle, con la persona, antes de seguir.

Si has encontrado huecos del PRD (un paso del recorrido sin RF, una historia sin job
posible, una contradicción), ofrece añadirlos a `docs/prd/hallazgos-prd.md`, en una
sección «Hallazgos al sacar las historias de E<n> <fecha de hoy>», con ids `H-n` que
continúen la numeración del fichero. **No edites el PRD.**

## Fase 4: Escribir

Solo con aprobación explícita, y **sin cambiar la redacción acordada**:

1. **Ids.** `E<n>-H<m>` (E1-H2), numerando en el orden de los pasos del recorrido. Las descartadas
   no reciben número. Los ids son estables: no indican orden, no se renumeran, no se
   reutilizan. Una historia nueva en una épica que ya tiene historias toma el siguiente
   número libre.
2. **Un fichero por historia:** `docs/backlog/<carpeta-épica>/E<n>-H<m>-<slug>.md`, donde
   el slug es el título corto en minúsculas, sin tildes y con guiones. Formato literal de
   [story-template.md](story-template.md). El disparador no va al fichero: ya está en la
   situación.
3. **El orden, en el README de la épica:** añade o actualiza la sección «Historias» con el
   formato de [epic-stories-template.md](epic-stories-template.md). Es lo único que cambia
   en el README de la épica.

Todo en castellano.

Al terminar, sugiere `/product-backlog:write-acceptance-criteria E<n>` para escribir los
criterios, historia a historia.
