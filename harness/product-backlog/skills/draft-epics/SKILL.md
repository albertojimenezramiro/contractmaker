---
name: draft-epics
description: Propone las épicas del MVP a partir del alcance y los requisitos del PRD, agrupando por el resultado que consigue el usuario. Las itera con la persona, verifica la cobertura y, tras su aprobación, las escribe en el backlog. Usar con el PRD terminado y sus hallazgos resueltos, antes de las historias de usuario.
argument-hint: "[ruta del PRD]"
disable-model-invocation: true
---

# Épicas del MVP

Propón las épicas del MVP: el primer eslabón de la planificación, que organiza cómo se
entregará el trabajo. Salen del alcance y los requisitos del PRD, se iteran en
conversación y solo se escriben en el backlog con aprobación explícita.

Las épicas son planificación, no producto: no añaden ni cambian nada de lo que el PRD
dice que hace el producto.

Argumento opcional (ruta del PRD): $ARGUMENTS

## Fase 0: Entrada

1. **PRD.** La ruta de `$ARGUMENTS` o, si no hay, `docs/prd/prd.md`. Léelo entero. Si no
   existe, pide la ruta y no sigas sin él.
2. **Hallazgos del PRD.** Si existe `docs/prd/hallazgos-prd.md` con hallazgos sin
   `[RESUELTO]`, avisa y enuméralos por id: sacar épicas de un PRD con defectos conocidos
   los traslada al backlog. Propón resolverlos antes con
   `/product-definition:write-prd`, y respeta lo que decida la persona.
3. **Glosario.** Si existe `docs/glossary.md`, usa sus términos en los nombres de las
   épicas.
4. **Backlog existente.** Si `docs/backlog/` ya tiene épicas, léelas y pregunta si se
   revisan o se empieza de nuevo. Nunca borres un directorio de épica: puede contener
   historias. Cualquier cambio sobre una épica existente se propone de forma explícita.

## Fase 1: Propuesta

Trabaja con el alcance (con sus prioridades), los requisitos funcionales y no
funcionales, los jobs y el recorrido de punta a punta del PRD. No tengas en cuenta el
no-alcance y no formes historias de usuario: eso va después.

### Cómo agrupar

- **Por el resultado que consigue el usuario:** un job o un paso del recorrido de punta
  a punta. Nunca por capa técnica ni por tipo de operación (crear, ver, editar, borrar).
- **El nombre dice ese resultado:** «ver al equipo» mejor que «listados».
- **Cada candidato del alcance y cada RF van exactamente a una épica.** Si alguno no
  encaja, no lo fuerces: lístalo aparte y razónalo.
- **Reglas del alcance** («tres estados fijos», «un solo espacio»): van a la épica donde
  se nota por primera vez.
- **Habilitadores** (acceso, cuentas, datos de partida): forman épica propia solo si el
  usuario reconoce su resultado («entrar en mi espacio»). Si no, van a la primera épica
  que los necesita.
- **RNF:** en una épica solo los que le imponen algo específico. Los transversales no
  van en ninguna épica: van al índice del backlog.

### Tamaño

Una épica tiene el tamaño adecuado cuando:

- tiene un final claro («gestión de tareas» nunca termina: es un área del producto);
- se puede aplazar entera sin dejar nada roto;
- si se quita, se pierde algo reconocible para el usuario;
- da para varias historias;
- está equilibrada con las demás. Como aún no hay historias, usa el número de RF como
  aproximación.

Si una épica no tiene un objetivo único o acumula muchos más RF que las demás, quizá
sea demasiado grande. Si se resuelve con muy poco o no aporta nada por sí sola, quizá
sea una historia. Señala las descompensadas.

### Prioridades

Usa las prioridades del alcance:

- una épica hecha solo de candidatos Should o Could es candidata a aplazarse entera;
- una épica que mezcla Must con Could quizá deba partirse.

### Final, orden y dependencias

- **Terminada cuando:** un escenario observable de punta a punta, que corresponde a uno
  o varios pasos del recorrido del PRD. Cita esos pasos. No vale «todas sus historias
  están hechas».
- **Orden:** sigue el recorrido de punta a punta. Las primeras épicas, juntas, deben dar
  una vertical fina que ya se pueda usar.
- **Depende de:** las épicas que tienen que existir antes. Sin ciclos.

### Fidelidad al PRD

Los jobs, los RF, los RNF y los nombres de los candidatos salen literalmente del PRD. No
aparecen elementos nuevos.

Si al agrupar descubres un hueco del PRD (un paso del recorrido sin RF, un RF que no
encaja con nada, una contradicción), es un defecto del PRD, no de las épicas: no lo
tapes inventando nada en la épica. Anótalo para la fase 3.

### Qué presentas

En la conversación, sin escribir ningún fichero:

1. Las épicas, en el formato de [template.md](template.md).
2. El razonamiento de la agrupación.
3. Una agrupación alternativa razonable, con su ventaja y su inconveniente.
4. Lo que no encaja, con su razonamiento.
5. Tus dudas.

## Fase 2: Iterar

Ajusta la propuesta con la persona, como mucho 3 preguntas o propuestas pendientes por
ronda, hasta que diga que está lista para verificar.

## Fase 3: Verificar

Antes de pedir la aprobación final, comprueba y presenta:

- **Cobertura:** una tabla que cruce cada candidato del alcance y cada RF con su épica.
  Cada uno aparece en una sola.
- **Criterio de agrupación:** las épicas siguen el resultado para el usuario y no copian
  la estructura del PRD (una épica por sección, por ejemplo).
- **Final comprobable:** cada «Terminada cuando» se puede observar y corresponde a pasos
  del recorrido.
- **Dependencias:** sin ciclos, y coherentes con el orden.
- **Fidelidad:** no ha aparecido nada que no esté en el PRD.

Corrige lo que falle, con la persona, antes de seguir.

Si hay huecos del PRD anotados, preséntalos y ofrece añadirlos a
`docs/prd/hallazgos-prd.md`, en una sección «Hallazgos al sacar las épicas <fecha de
hoy>», con ids `H-n` que continúen la numeración del fichero. **No edites el PRD**: se
resuelven con `/product-definition:write-prd`.

## Fase 4: Escribir

Solo con aprobación explícita:

1. **Una épica por directorio:** `docs/backlog/E<n>-<nombre-breve>/README.md`, con el
   formato de [template.md](template.md). El nombre breve, en minúsculas, sin tildes y
   con guiones. Si el README ya existe y tiene una sección «Historias», consérvala tal
   cual: la mantiene `/product-backlog:draft-stories`.
2. **El índice:** `docs/backlog/README.md`, con el formato de
   [index-template.md](index-template.md): el orden de entrega, las dependencias y los
   RNF transversales.

Los ids `E<n>` son estables: no indican orden (el orden está en el índice), no se
renumeran y, si una épica desaparece, su número no se reutiliza. Las épicas nuevas toman
el siguiente número libre.

Todo en castellano.
