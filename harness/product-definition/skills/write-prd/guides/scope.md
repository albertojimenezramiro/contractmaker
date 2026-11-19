# Guía: Alcance y no-alcance

Es la decisión más importante del PRD, porque es la que deja el MVP en algo
realizable. El no-alcance explícito es lo que más deuda evita.

Si hay borrador de alcance, sus tablas «Dentro» y «Fuera» son la lista inicial de
candidatos. Revísalos con esta guía; no los copies sin más.

## Qué es un candidato

La unidad mínima sobre la que se puede decidir por separado si entra en el MVP o no,
con un motivo propio. Habla de una capacidad del producto, no de cómo se comporta
exactamente (eso son los requisitos). Siempre en lenguaje de usuario: sin tecnología
ni pantallas.

- **Alcance:** qué se incluye, hasta dónde y por qué.
- **No-alcance:** qué se excluye y por qué.

## Cómo nombrarlos

- **Acción de la persona:** verbo y objeto («cambiar el estado de una tarea»). Obliga
  a describir algo que hace alguien, no una pieza del producto.
- **Regla:** si no es algo que alguien hace sino algo que siempre es así, una
  afirmación breve con el límite decidido:
  - sustantivo con su límite: «tres estados fijos», «roles planos»;
  - cantidad: «un solo espacio»;
  - afirmación corta: «una reserva activa por socio».

Una regla merece estar en el alcance solo si:

- tiene una alternativa razonable y hay que fijar la decisión («tres estados fijos»
  frente a estados configurables; «las tareas tienen título» no se opone a nada), o
- no mencionarla cambia lo que el producto es (quitar «un solo espacio» trae equipos e
  invitaciones).

Si no cumple ninguna, se deja para los requisitos.

## Tamaño del candidato

- Si tiene dos partes que se pueden aceptar o rechazar por separado, son dos.
- Si sus partes tienen motivos o riesgos distintos, son dos.
- Si cada parte carece de sentido sin la otra, en ambas direcciones, es uno.
- Una «y» en el nombre es sospechosa: revisa los puntos anteriores.

Se puede empezar separándolo todo y agrupar después lo que comparta decisión y motivo.
Ejemplo: «editar y borrar cualquier tarea» se dejó junto porque ambas partes
comparten la decisión y el motivo (los roles son planos).

## De dónde sacar candidatos

- **Los jobs:** recorre cada uno y pregunta qué necesita la persona en cada paso.
- **Las alternativas actuales:** qué hace la gente hoy y qué echaría de menos.
- **El problema y su coste:** qué tendría que cambiar para que el coste desaparezca.
- **Las hipótesis más arriesgadas:** qué hace falta para ponerlas a prueba.
- **Las peticiones de terceros** (clientes, negocio): no entran directamente; pasan
  por las mismas preguntas.
- **El mercado:** para generar ideas, no para copiar.
- **Las necesidades de habilitación:** cuentas, permisos, datos o accesos que otros
  candidatos dan por hechos.

## Cómo decidir

Primero, escribe en una frase el recorrido de punta a punta del MVP («entro, veo en
qué anda el equipo, cambio el estado de lo mío en un gesto, y otra persona lo ve sin
preguntarme»). Después, para cada candidato:

- **¿Se rompe el recorrido sin él?** Si se rompe, entra.
- **¿Hace falta para comprobar la hipótesis principal?** Si no, puede esperar.
- **¿Hay una versión más simple?** Quizá basta con una parte.
- **¿Qué cuesta y qué arrastra?** Incluye lo que implica: estados, permisos, casos
  límite.
- **¿Es difícil cambiarlo después?** Si lo es, piénsalo ahora aunque no se construya.

Si el alcance crece, prioriza con MoSCoW: **Must** (sin esto no hay MVP), **Should**
(importante, pero el MVP sobrevive sin ello), **Could** (si sobra tiempo; sospechoso
de alcance colado) y **Won't** (el no-alcance, a propósito).

## Comprobaciones

- Cada candidato, dentro o fuera, tiene su motivo.
- Ninguno menciona tecnología, pantallas ni componentes.
- Cada candidato del alcance dice hasta dónde llega.
- Los Could son pocos y cada uno está justificado.
- Lo que cambie respecto al borrador queda anotado para el apéndice.
