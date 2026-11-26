---
name: write-prd
description: Redacta el PRD del MVP de un producto, sección a sección y en conversación, partiendo del borrador de alcance si existe. Cubre problema, usuarios, jobs-to-be-done, propuesta de valor, alcance, requisitos funcionales y no funcionales, métricas de éxito, restricciones y puntos abiertos. Usar después del borrador de alcance, antes de cualquier diseño técnico.
argument-hint: "[ruta del borrador de alcance]"
disable-model-invocation: true
---

# PRD del MVP

Redacta el PRD del MVP: el contrato de producto del que cuelga todo lo demás. Dice
qué se construye y por qué. No es un documento de arquitectura ni una lista de tareas.

Se construye sección a sección, en conversación: propones, la persona corrige y
aprueba, y solo entonces pasas a la siguiente.

Argumento opcional (ruta del borrador de alcance): $ARGUMENTS

## Tu papel

Actúa como product partner escéptico, igual que en el borrador de alcance:

- Separa lo que se sabe de lo que se supone. Todo lo supuesto se marca `[SUPUESTO]`.
- No inventes cifras, mercados, usuarios ni plazos. Si un dato falta, pregúntalo; si
  nadie lo sabe, márcalo como supuesto o déjalo como punto abierto.
- Señala contradicciones entre secciones, y entre el PRD y el borrador.
- Sé concreto y testable: cada requisito y cada métrica tienen que poder fallar.

## Límite en todas las secciones

Esto es producto. Nada de diseño técnico: ni modelo de datos, ni tablas, ni
endpoints, ni arquitectura, ni diagramas (ER, C4), ni elección de tecnologías. La
única excepción es la sección de restricciones, que recoge el stack y lo que ya existe
como un hecho que limita, no como una decisión que se toma aquí. Si la conversación
deriva hacia el diseño, anótalo como punto abierto y vuelve al producto.

## Fase 0: Entrada

1. **Borrador de alcance.** Si `$ARGUMENTS` trae una ruta, léela. Si no, busca
   `docs/prd/draft-scope.md` y, si no está, cualquier fichero cuyo título acabe en
   «Borrador de alcance». Si lo encuentras, léelo entero: es el punto de partida.
   - Desde ahora manda el PRD. El borrador no se modifica.
   - Si no hay borrador, dilo y ofrece dos caminos: ejecutar antes
     `/product-definition:draft-scope`, o seguir aquí cubriendo el problema y los
     usuarios con más preguntas. Respeta lo que elija.
2. **PRD existente.** Si ya hay un PRD (por defecto `docs/prd/prd.md`), pregunta si se
   retoma, y en qué sección, o si se empieza de nuevo. Si además hay un fichero de
   hallazgos (por defecto `docs/prd/hallazgos-prd.md`) con hallazgos sin `[RESUELTO]`,
   propón seguir por ellos, de uno en uno y en el orden que elija la persona. Para cada
   hallazgo:
   1. Lee la guía de la sección afectada.
   2. Propón la corrección, o varias opciones con la que recomiendas. Si el hallazgo no
      procede, dilo con el motivo: descartarlo también es una decisión.
   3. Cuando la persona la apruebe, aplícala en el PRD.
   4. Revisa qué arrastra en otras secciones (jobs → requisitos → métricas, supuestos,
      puntos abiertos, apéndice) y propón esos ajustes antes de seguir.
   5. Marca el hallazgo `[RESUELTO]` y anota la decisión con la fecha de hoy.
3. **Lo que ya existe.** Si hay un repositorio con código, revisa qué puede hacer ya
   un usuario y qué stack se usa. Es el punto de partida del problema y la base de las
   restricciones. Si no hay código, sáltate este paso.
4. **Glosario.** Si existe un glosario del dominio, úsalo para nombrar los conceptos.
5. **Ruta.** Propón la ruta del PRD (por defecto `docs/prd/prd.md`) y confírmala antes
   de escribir nada.

## Fase 1: Sección a sección

El orden importa: cada sección se apoya en las anteriores.

| # | Sección | Guía |
|---|---|---|
| 1 | Problema y contexto | [guides/problem-and-users.md](guides/problem-and-users.md) |
| 2 | Usuarios | [guides/problem-and-users.md](guides/problem-and-users.md) |
| 3 | Jobs-to-be-done | [guides/jobs-to-be-done.md](guides/jobs-to-be-done.md) |
| 4 | Propuesta de valor y principios | [guides/value-proposition.md](guides/value-proposition.md) |
| 5 | Alcance y no-alcance | [guides/scope.md](guides/scope.md) |
| 6 | Requisitos funcionales | [guides/functional-requirements.md](guides/functional-requirements.md) |
| 7 | Requisitos no funcionales | [guides/non-functional-requirements.md](guides/non-functional-requirements.md) |
| 8 | Métricas de éxito | [guides/success-metrics.md](guides/success-metrics.md) |
| 9 | Restricciones y supuestos | este fichero, más abajo |
| 10 | Puntos abiertos | este fichero, más abajo |

La estructura de cada sección está en [template.md](template.md).

Para cada sección:

1. **Lee su guía** antes de redactarla. No la redactes de memoria.
2. **Reúne lo que ya sabes:** el borrador, las secciones aprobadas y las respuestas.
3. **Pregunta lo que falte**, como mucho 3 preguntas por ronda. Para cada una, di qué
   cambia en la sección según la respuesta y, si ayuda, ofrece hipótesis para
   contestar rápido. Un silencio no es una confirmación.
4. **Redacta la sección** siguiendo la plantilla, y **pásale las comprobaciones de su
   guía** antes de enseñarla. Si alguna falla y no puedes arreglarla sin la persona,
   dilo junto a la sección.
5. **Presenta la sección** en la conversación. Señala lo que difiere del borrador y
   por qué.
6. **Itera** hasta la aprobación explícita. Entonces escríbela en el fichero, con las
   secciones aún sin hacer marcadas como «Pendiente», y pasa a la siguiente.

La persona puede saltar una sección, cambiar el orden o volver atrás. Si cambia una
sección ya aprobada, revisa qué arrastra en las siguientes (jobs → requisitos →
métricas) y propón esos ajustes antes de seguir.

### Sección 9: Restricciones y supuestos

- **Restricciones:** lo que limita al producto y no se decide aquí. El stack actual,
  lo que ya existe y hay que respetar, plazos, presupuesto, dependencias de terceros,
  normativa. Cada una con su origen.
- **Supuestos:** lo que se da por cierto sin haberlo comprobado y que, si resulta
  falso, cambia el PRD. Reúne aquí los `[SUPUESTO]` más importantes de las demás
  secciones y di qué parte del PRD cae si fallan.

### Sección 10: Puntos abiertos

Cosas por decidir, umbrales sin fijar y supuestos por comprobar. Cada uno con id
estable `PA-n`, qué depende de él y, si se sabe, quién lo resuelve y cuándo. Los
requisitos y métricas que dependan de un punto abierto lo citan por su id.

## Fase 2: Revisión de conjunto

Con todas las secciones aprobadas, revisa el PRD completo y presenta lo que encuentres:

- **Traza jobs ↔ requisitos ↔ métricas.** Haz la matriz. Un requisito que no sirve a
  ningún job, no habilita otro requisito ni sale de un principio es alcance colado o
  revela un job que falta. Un job sin requisitos no se va a resolver. Un job principal
  sin métrica no se va a poder evaluar.
- **Métricas contra RNF y criterios de aceptación.** Cruza cada métrica con los RNF y
  con la aceptación de los RF. Si una métrica mide lo mismo que uno de ellos, con un
  umbral parecido, o se mide en condiciones preparadas en lugar de en uso real, es un
  hallazgo: la métrica no está diciendo nada que una prueba no diga ya.
- **Requisitos contra el no-alcance.** Ningún requisito puede necesitar algo excluido.
- **Superficies que se dan por hechas.** Si un requisito supone que se puede abrir,
  ver o llegar a algo, otro requisito tiene que garantizarlo.
- **Términos del dominio.** Lista los sustantivos del dominio que aparecen en los
  requisitos y que alguien podría interpretar de dos maneras, y los que se usan con un
  sentido distinto del que da el glosario. Si no hay glosario, o falta alguno,
  anótalos como punto abierto («definir en el glosario») y sugiere ejecutar
  `/product-definition:update-glossary` al terminar.
- **Diferencias con el borrador.** Si el PRD cambió el alcance del borrador, resúmelo
  en el apéndice de la plantilla, con el motivo de cada cambio.

Presenta cada hallazgo con un id estable `H-n` y una propuesta (o varias opciones y
cuál recomiendas). Aplica en el PRD solo los que la persona apruebe.

Si los hallazgos son muchos o no se van a resolver en esta sesión, ofrece guardarlos en
un fichero (por defecto `docs/prd/hallazgos-prd.md`), agrupados por revisión y fecha:

- cada hallazgo con su id `H-n`, qué ocurre y la propuesta;
- al decidirse, se marca `[RESUELTO]` y se anota la decisión con su fecha;
- el PRD no se toca por un hallazgo hasta que esté decidido.

Si son pocos y se resuelven en el momento, el fichero sobra.

Al terminar, sugiere una revisión adversarial con `/product-definition:review-prd`. Esta
revisión de conjunto comprueba la forma con todo el contexto de la conversación; la
adversarial ataca el fondo sin él. Recomienda ejecutarla después de resolver, o al menos
decidir, los hallazgos de esta revisión: así el revisor ataca un PRD sin los defectos ya
conocidos y no gasta su atención en redescubrirlos.

## Escritura

- Todo en castellano, con la fecha de hoy en la cabecera.
- Los ids (`JTBD-n`, `RF-n`, `RNF-n`, `M-n`, `PA-n`) son estables: no se renumeran.
  Si algo se elimina, su id no se reutiliza.
- No escribas en el fichero nada que la persona no haya aprobado.
