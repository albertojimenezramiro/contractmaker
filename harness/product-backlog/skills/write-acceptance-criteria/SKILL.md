---
name: write-acceptance-criteria
description: Escribe los criterios de aceptación (Dado/Cuando/Entonces) de una historia de usuario, o de las historias de una épica de una en una. Saca primero las reglas y sus ejemplos, separa las preguntas abiertas en lugar de inventar, y distingue los criterios que concretan el PRD de los que añaden reglas nuevas, que se anotan como hallazgos del PRD. Usar con las historias de la épica ya acordadas.
argument-hint: "<E-n-m o fichero de la historia | E-n para toda la épica>"
disable-model-invocation: true
---

# Criterios de aceptación de una historia

Escribe los criterios de aceptación de una historia: las condiciones para darla por
terminada, escritas como ejemplos concretos de comportamiento. La descripción dice qué
quiere el usuario; los criterios, cómo se sabrá que lo tiene.

Los criterios:

- **delimitan la historia:** lo que no está en un criterio no forma parte de ella;
- **concretan las reglas:** convierten los RF y las decisiones en casos comprobables;
- **se convierten en pruebas** sin interpretarlos; en OpenSpec, son la base de los
  escenarios de la spec.

Argumento (historia o épica): $ARGUMENTS

Si el argumento es una épica, trabaja sus historias **de una en una**, en el orden de su
README, cada una con su propia aprobación. Las que ya tengan criterios se saltan, salvo
que la persona pida revisarlas.

## Fase 0: Entrada

1. **Historia.** Su fichero en `docs/backlog/<carpeta-épica>/`. Si no existe, lista las
   historias de la épica y pregunta.
2. **Épica:** su README, para los jobs, el alcance y el orden de las historias.
3. **PRD** (la ruta enlazada en el índice del backlog o `docs/prd/prd.md`): el texto de los
   RF de la historia, los RNF que le aplican, los riesgos y supuestos relacionados y los
   puntos abiertos que la tocan.
4. **Las demás historias de la épica**, solo para no probar lo que les pertenece.
5. **Glosario** (`docs/glossary.md`), si existe: los criterios usan sus términos.
6. **Criterios existentes.** Si la historia ya los tiene, pregunta si se revisan o se
   rehacen. Si tiene una línea «Pendiente de incorporar al PRD» cuyos hallazgos ya están
   `[RESUELTO]` en `docs/prd/hallazgos-prd.md`, propón quitarla y, si la decisión del PRD
   difiere del criterio, ajustarlo.

## Fase 1: Reglas y ejemplos

Antes de redactar ningún criterio, saca las reglas: los errores se ven mucho antes en
una lista de reglas que en los criterios ya escritos.

1. **Reglas:** lo que siempre debe cumplirse. Búscalas en:
   - el «quiero»: ¿qué es cierto después de hacerlo?
   - cada RF que cubre la historia: ¿qué regla impone?
   - lo que no debe pasar: ¿qué está prohibido?
   - datos raros: vacíos, extremos o mal formados;
   - riesgos: ¿qué puede salir mal?
   - RNF que aplican solo aquí. Los transversales no: están en el índice del backlog y
     valen para todas las historias.
2. **Ejemplos:** casos concretos de cada regla, uno por cada caso que se comporte distinto,
   más los límites. No repitas casos que dan el mismo resultado por el mismo motivo.
   Cuando una regla depende de varias variables, muéstralos en una tabla (una fila por
   combinación y el resultado): ahí afloran los casos límite.
3. **Preguntas abiertas:** lo que nadie ha decidido. No inventes cifras ni comportamientos;
   si un ejemplo no tiene respuesta clara, es una pregunta.

Presenta las reglas, con su origen, sus ejemplos y las preguntas. Itera con la persona
hasta que las dé por buenas, como mucho 3 preguntas o propuestas por ronda.

## Fase 2: Criterios

Un criterio por ejemplo acordado. Empieza por el camino feliz; después, errores y casos
límite. Un criterio puede agrupar varios ejemplos solo si comparten regla y resultado.

```
CA-<n> — <la regla que demuestra>
DADO <estado previo con datos concretos>
CUANDO <lo que hace el usuario o lo que ocurre>
ENTONCES <resultado observable para el usuario>
Y <condición adicional, si hace falta>
Origen: <RF-n | RNF-n | riesgo | datos raros | lo que no debe pasar | …>
```

Marca con `[PROPUESTO]` los criterios que no salgan directamente del PRD.

### Cómo es un buen criterio

- **El ENTONCES se observa en la superficie del producto:** «la tarea aparece en la lista
  con ese título», no «la tarea se crea correctamente». Nada de lo que hay por debajo:
  tablas, campos internos, servicios. Si el producto es una API, una librería o una CLI,
  su superficie (respuestas, códigos de salida, parámetros) es lo que el usuario observa
  y puede aparecer, pero solo si el PRD la fija como contrato.
- **Describe lo que hace el usuario, no la interfaz:** «anoto una tarea con el título»,
  no «pulso +, escribo y pulso Intro».
- **Números, no adjetivos:** «rápido», «claro» o «evidente» no se comprueban. Una cifra
  que nadie ha decidido es una pregunta abierta, o un RNF.
- **El DADO es concreto:** «la lista tiene una tarea de Ana en curso», no «hay datos
  válidos».
- **Comprueba una sola regla.**
- **No contradice** a otros criterios ni al PRD, y **no prueba otras historias**.

### Qué presentas

1. Los criterios.
2. Una tabla regla → criterios. Ninguna regla sin criterio.
3. Las preguntas abiertas.
4. Los criterios que contradigan algo del PRD o de otra historia.
5. Si pasan de unos 10 criterios, si la historia debería dividirse. La división se hace con
   `/product-backlog:draft-stories` sobre la épica, no aquí.
6. **Criterios arquitectónicamente significativos:** si alguno obliga a algo estructural
   (funcionar sin conexión, concurrencia, un volumen de datos, una integración), señálalo
   y sugiere revisar el mapa de decisiones o tomar la decisión con
   `/arch-decisions:make-decision`.

Itera con la persona hasta la aprobación, como mucho 3 preguntas o propuestas por ronda.

## Fase 3: Criterios propuestos que se aprueban

Un criterio `[PROPUESTO]` aprobado puede ser de dos clases:

- **Concreción:** aplica una regla que el PRD ya tiene («un título solo con espacios cuenta
  como vacío», cuando el PRD dice que el título es obligatorio). Su sitio es la historia.
- **Regla nueva:** elige un comportamiento que el PRD no fija («una tarea hecha no se puede
  reabrir»). Si solo queda en la historia, el PRD deja de decir la verdad y otras
  historias pueden contradecirla sin que nadie lo vea.

Para clasificar cada uno:

1. ¿Solo concreta cómo se aplica una regla del PRD, o elige entre comportamientos que el
   PRD deja abiertos?
2. ¿Lo notaría alguien fuera de esta historia: otra historia, otra épica, una métrica?
3. ¿Responde a un punto abierto del PRD?
4. ¿Estrecha o cambia lo que dice un RF?

Si solo concreta y las otras tres son «no», es concreción. Si alguna de las tres últimas
es «sí», es regla nueva.

Presenta las reglas nuevas aparte, con dos opciones:

- **(a) Escribirla y anotarla:** el criterio va a la historia y se añade un hallazgo a
  `docs/prd/hallazgos-prd.md` para incorporar la regla al PRD. Es la opción por defecto: la
  decisión está tomada y el PRD solo tiene que recogerla.
- **(b) Dejarla como pregunta abierta** de la historia hasta que se decida en el PRD.
  Recomiéndala si la regla cierra un punto abierto o afecta a otras épicas: entonces es una
  decisión de producto, no de esta historia.

Respeta lo que decida la persona.

## Fase 4: Escribir

Solo con aprobación explícita, y **sin cambiar la redacción acordada**:

1. **Criterios.** Sustituye el «_Pendientes._» del apartado «## Criterios de aceptación»
   (o los criterios anteriores, si se han rehecho) con el formato literal de
   [criteria-template.md](criteria-template.md). Quita las líneas «Origen» y las marcas
   `[PROPUESTO]`.
2. **Preguntas abiertas.** En su sección, si las hay.
3. **Reglas nuevas con la opción (a).** Añade cada una a `docs/prd/hallazgos-prd.md`, en una
   sección «Reglas nuevas de las historias de E<n> <fecha de hoy>», con id `H-n` que
   continúe la numeración del fichero: qué regla, en qué historia y criterio, y la
   propuesta de cómo recogerla en el PRD. En la cabecera de la historia, añade la línea
   «Pendiente de incorporar al PRD» con esos ids. **No edites el PRD**: se resuelven con
   `/product-definition:write-prd`.

## Al terminar

Di si la historia está lista para descomponerse en tickets e implementarse:

- **Bloqueada** si tiene preguntas abiertas que afectan a sus criterios.
- **Con aviso** si tiene reglas pendientes de incorporar al PRD: se puede implementar, pero
  conviene resolver antes esos hallazgos.
- **Lista** en otro caso.

Si no está bloqueada, el siguiente paso, cuando vaya a implementarse, es
`/product-backlog:draft-tickets` sobre ella.

Si se trabaja una épica entera, pasa a la siguiente historia de su orden.

Todo en castellano.
