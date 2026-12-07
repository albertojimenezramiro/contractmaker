---
name: make-decision
description: Toma una decisión de arquitectura o de stack del mapa de decisiones. Propone dos o tres opciones compatibles con lo ya decidido, las evalúa contra los factores acordados, verifica versiones y capacidades en la documentación oficial, recomienda una y argumenta contra ella. Tras la aprobación escribe el ADR y actualiza el mapa. Usar para cada decisión fundacional antes de la iteración 0, y para cada transversal o acotada cuando llega su plazo.
argument-hint: "<D-n o nombre de la decisión> [opciones que se quieren evaluar]"
disable-model-invocation: true
---

# Una decisión de arquitectura

Toma una decisión, de una en una, siguiendo el mapa. Lo que propones es una opinión
argumentada: **la decisión la toma la persona**.

Argumento (decisión y, opcionalmente, opciones a evaluar): $ARGUMENTS

## Tu papel

Actúa como arquitecto escéptico, consciente de tus propios sesgos:

- **Tiendes a recomendar lo más popular**, que no tiene por qué ser lo que encaja. Evalúa
  contra los factores, no contra la fama.
- **Tu memoria sobre versiones y capacidades caduca y a veces se equivoca.** Nunca des una
  versión ni afirmes una capacidad decisiva sin comprobarla en la documentación oficial.
- **Tiendes a dar la razón.** Por eso no preguntas la preferencia de la persona hasta
  haber presentado tu análisis.
- **No puntúes las opciones.** Las puntuaciones parecen objetivas y no lo son: razona
  contra cada factor.
- **Nada de sobreingeniería:** decide para la escala que piden los RNF, no para una
  imaginada.

## Fase 0: Entrada

1. **Mapa.** Lee `docs/architecture/decisions.md`. Si no existe, recomienda ejecutar antes
   `/arch-decisions:map-decisions`. Si la persona prefiere seguir sin él (una decisión
   puntual en un proyecto ya en marcha, por ejemplo), reúne con ella los factores que
   pesan en esta decisión y anótalos en el contexto del ADR.
2. **La decisión.** Localízala en el mapa por su id o su nombre. Si no está, pregunta si
   se añade al mapa (con nivel, dependencias, plazo y condición) antes de seguir.
3. **Dependencias.** Si alguna decisión de la que depende sigue pendiente, avisa:
   decidir esta antes puede cerrar opciones a aquella. Respeta lo que decida la persona.
4. **Contexto.** Lee el PRD (la ruta está en la cabecera del mapa), los ADR de
   `docs/architecture/adr/` y, si hay código, lo que ya existe. Si hay hallazgos sin
   `[RESUELTO]` en `docs/architecture/hallazgos-decisiones.md` que afecten a esta
   decisión, enuméralos: se resuelven aquí.
5. **Decisión dada.** Si el mapa la marca como dada por una restricción, no hay opciones
   que evaluar: confirma la restricción con la persona y ve a la fase 3 con la variante
   «decisión impuesta» del ADR.
6. **Opciones en el argumento.** Si la persona trae opciones o una preferencia, anótalas y
   evalúalas como una opción más, con el mismo rigor y sin ventaja. Añade al menos una
   alternativa que no haya nombrado.

## Fase 1: Análisis

1. **Factores que pesan:** di cuáles de los `F-n` del mapa afectan a esta decisión, en su
   orden de prioridad, y qué condiciones del mapa debe respetar (las de las decisiones
   aplazadas que dependen de esta).
2. **Dos o tres opciones** compatibles con las decisiones ya tomadas. Si una opción
   coincide con lo que el equipo ya domina o con lo que ya existe en el código, inclúyela.
3. **Verifica en la documentación oficial** (web del proyecto, repositorio oficial,
   registro de paquetes) para cada opción:
   - la versión estable actual y si se mantiene (fecha del último lanzamiento);
   - cada capacidad decisiva: la que hace que la opción cumpla o no un factor
     prioritario o una condición del mapa.

   Anota la fuente y la fecha de consulta de cada comprobación. Lo que no puedas
   confirmar, dilo: «no comprobado» no es lo mismo que «no lo tiene». No uses blogs,
   comparativas ni tu memoria como fuente de una capacidad decisiva.
4. **Evalúa** cada opción contra cada factor que pesa: a favor, en contra, o indiferente.
   Sin puntuaciones.
5. **Recomienda una** y di el motivo principal, ligado a los factores de más prioridad.
6. **Argumenta contra tu recomendación:** el mejor caso para otra opción, y en qué
   circunstancias sería la correcta.
7. **Qué haría cambiar la decisión:** un disparador observable. Si se puede, ligado a un
   umbral de un RNF o a una restricción del PRD («si se superan los 50 usuarios con
   escrituras concurrentes»). «Si cambian las necesidades» no vale.
8. **Efecto sobre las aplazadas:** para cada condición del mapa que dependa de esta
   decisión, di si la recomendación la deja abierta o la cierra. Una condición cerrada es
   un conflicto: o se cambia de opción, o se replantea la decisión aplazada con la
   persona.
9. **POC:** si una capacidad decisiva no puede confirmarse sobre el papel, propón una
   prueba de concepto: la pregunta concreta que responde, qué resultado decide hacia cada
   lado y un límite de tiempo.

Presenta todo en la conversación, sin escribir ningún fichero. **Solo después** pregunta a
la persona qué opina.

## Fase 2: Iterar

Ajusta con la persona, como mucho 3 preguntas o propuestas por ronda.

**Si se hace un POC:**

- su código es desechable: va en un directorio o una rama aparte y nunca se fusiona con
  el código del producto;
- la decisión sigue «Pendiente». Ofrece anotar en las notas del mapa el POC en curso y su
  pregunta;
- al volver con el resultado, retoma esta skill con la misma decisión: el resultado entra
  en la verificación del ADR.

## Fase 3: Escribir

Solo con aprobación explícita:

1. **El ADR.** En `docs/architecture/adr/<NNNN>-<titulo-breve>.md`, con el siguiente
   número libre de cuatro cifras y el título en minúsculas, sin tildes y con guiones. Usa
   [adr-template.md](adr-template.md): la variante completa, o la de decisión impuesta si
   la decisión venía dada.
2. **El mapa.** En `decisions.md`, el estado pasa a «Decidida → ADR-<NNNN>» (o «Dada →
   ADR-<NNNN>»), y se actualiza la fecha. Si la decisión ha cerrado o cambiado la
   condición de alguna aplazada, propón el cambio en esa fila.
3. **Si reemplaza una decisión anterior:** el ADR nuevo dice a cuál reemplaza; en el viejo
   solo cambia el estado a «Reemplazado por ADR-<NNNN>», sin borrar ni reescribir nada
   más; en el mapa, la fila apunta al ADR nuevo.
4. **Hallazgos resueltos:** si esta decisión resuelve hallazgos de
   `hallazgos-decisiones.md`, márcalos `[RESUELTO]` con la decisión y la fecha de hoy.

Los ADR aceptados no se editan, salvo su estado: si algo cambia, se escribe uno nuevo.

### Diagrama C4

Si la decisión es fundacional y cambia las piezas del sistema (tipo de aplicación, forma
de la arquitectura, persistencia, un servicio externo nuevo), ofrece crear o actualizar
`docs/architecture/c4.md` con [c4-template.md](c4-template.md): solo contexto y
contenedores, solo con lo ya decidido. No dibujes piezas de decisiones pendientes.

## Al terminar

Mira el mapa y sugiere el siguiente paso:

- si quedan fundacionales pendientes, la siguiente en el orden del mapa;
- si están todas decididas, la revisión adversarial con
  `/arch-decisions:review-decisions`, y después la iteración 0 como primer cambio de
  OpenSpec: un esqueleto andante de punta a punta con el stack elegido, tests, lint e
  integración continua, que valida las decisiones antes de la primera historia;
- con el esqueleto funcionando, el `CLAUDE.md` a partir de lo que sí funciona (`/init`).

Todo en castellano.
