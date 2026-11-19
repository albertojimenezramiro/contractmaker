---
name: update-glossary
description: Crea o amplía el glosario de términos del dominio y comprueba que los documentos los usan con coherencia. Puede fijar también los identificadores en inglés con los que cada término aparece en el código. Usar al terminar el PRD, antes del diseño técnico o cuando aparece un concepto nuevo del dominio.
argument-hint: "[términos o ruta de un documento]"
disable-model-invocation: true
---

# Glosario del dominio

Mantén el glosario: el documento que fija qué significa cada término del dominio, para
que ninguna persona ni agente lo interprete de otra manera. No es una fase del proyecto:
se usa en varios momentos y siempre hace lo mismo, incorporar términos y mantener la
coherencia.

Entrada opcional (términos sueltos o ruta de un documento): $ARGUMENTS

## Qué manda en qué

- El glosario manda en **qué significa** un término.
- El PRD manda en **las reglas**. Una definición no lleva reglas ni requisitos: «una
  tarea está vencida si…» es una regla del PRD; el glosario dice qué es una tarea
  vencida en lenguaje de negocio.
- Si el glosario y otro documento discrepan sobre un significado, es un hallazgo que
  decide la persona. Ninguno gana por defecto.

## Fase 0: Entrada

1. **Localiza el glosario** (por defecto `docs/glossary.md`).
   - Si existe, léelo entero. Si su cabecera define un formato de entrada, ese manda
     sobre la plantilla de esta skill.
   - Si no existe, propón crearlo en esa ruta a partir de [template.md](template.md) y
     confirma la ruta.
2. **Localiza los documentos de producto:** borrador de alcance, PRD, fichero de
   hallazgos y, si los hay, historias o specs. Lee los que existan.

## Fase 1: Reunir candidatos

Según la entrada:

- **Términos sueltos en `$ARGUMENTS`:** esos son los candidatos.
- **Ruta de un documento:** busca los candidatos en ese documento.
- **Sin argumentos:** recorre los documentos de producto. Empieza por lo que ya está
  señalado: puntos abiertos o hallazgos que digan «definir en el glosario».

Filtra: solo entran términos del dominio que alguien pueda interpretar de dos maneras,
o que tengan sinónimos en circulación. No todo sustantivo merece entrada: «título» no
la necesita; «vencida», «responsable» o «libre» sí. Los conceptos técnicos (token,
endpoint, componente) no entran salvo que el negocio también los use.

Presenta la lista de candidatos, con una línea sobre por qué cada uno, y deja que la
persona quite o añada antes de seguir.

## Fase 2: Proponer las entradas

Como mucho 3 entradas por ronda. Para cada una:

- **Definición:** qué es en lenguaje de negocio, con un ejemplo si ayuda. Sácala de cómo
  se usa el término en los documentos. Si el uso no deja claro el significado, o hay
  usos que se contradicen, pregunta. No inventes una definición.
- **No usar:** los sinónimos que aparecen de verdad en los documentos o en la
  conversación. Es el campo que más malentendidos evita.
- **No confundir con:** términos cercanos con otro significado, sobre todo si pueden
  confundirse con un rol, un estado o una palabra corriente.
- **Relacionado:** enlaces a otras entradas, con su ancla.
- **En código:** vacío salvo que se pida o que haya código (ver más abajo).

Itera hasta la aprobación explícita de cada entrada.

## Fase 3: Comprobar la coherencia

Con las entradas aprobadas, recorre los documentos de producto y el propio glosario:

- términos que se usan con un sentido distinto del definido;
- sinónimos marcados «No usar» que siguen apareciendo, también dentro del glosario;
- términos con entrada que en los documentos se llaman de otra forma;
- conceptos que se mencionan en los requisitos y no tienen entrada.

Presenta lo que encuentres como hallazgos, cada uno con dónde está y una propuesta.
**No edites otros documentos:** el PRD se corrige en su propia sesión y el borrador de
alcance no se modifica nunca. Solo corriges el glosario.

## Fase 4: Escribir

Escribe en el glosario solo lo aprobado, en orden alfabético y con el formato del
fichero. Todo en castellano, salvo los identificadores de «En código».

## Identificadores en código

El código va en inglés; el glosario es el único sitio donde se fija la traducción, para
que nadie traduzca sobre la marcha. Rellena «En código» solo si la persona lo pide o si
el repositorio ya tiene código, y siempre antes de que el término se use en el código
nuevo.

- **Uno a uno:** cada término tiene un único identificador base, y cada identificador
  corresponde a un único término.
- **El término inglés habitual, no la traducción literal:** «responsable» es
  `assignee`, no `responsible`.
- **Todas sus formas:** clase, tabla, campo o método cuando sean distintas (`Task`,
  `tasks`, `isOverdueOn()`).
- **También los valores enumerados:** estados, roles y tipos («en curso» →
  `in_progress`).
- **Los términos que el negocio ya dice en inglés no se traducen.**
- Si ya hay código, comprueba qué identificador se usa hoy. Si no coincide con lo
  propuesto, preséntalo como hallazgo, no lo cambies.
