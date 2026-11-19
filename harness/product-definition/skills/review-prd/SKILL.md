---
name: review-prd
description: Revisión adversarial del PRD del MVP con un subagente de contexto limpio, cuyo objetivo es demostrar que el PRD no sirve como contrato del producto. Después filtra los hallazgos con la persona y ofrece guardarlos en el fichero de hallazgos. Usar con el PRD terminado, después de su revisión de conjunto.
argument-hint: "[ruta del PRD]"
disable-model-invocation: true
---

# Revisión adversarial del PRD

Lanza una revisión adversarial del PRD con el subagente `product-definition:prd-reviewer`,
que no conoce esta conversación, y trabaja después sus hallazgos con la persona.

El valor de la revisión está en que el revisor llegue sin contexto. Tu trabajo es
prepararle las rutas, no contaminarlo, y filtrar después lo que traiga.

Argumento opcional (ruta del PRD): $ARGUMENTS

## Fase 0: Localizar los documentos

1. **PRD:** la ruta de `$ARGUMENTS` o, si no hay, `docs/prd/prd.md`. Si no existe, pide la
   ruta. No sigas sin PRD.
2. **Borrador de alcance:** por defecto `docs/prd/draft-scope.md`. Opcional.
3. **Glosario:** por defecto `docs/glossary.md`. Opcional.
4. **Guías del PRD:** `${CLAUDE_SKILL_DIR}/../write-prd/`. Comprueba que existen
   `template.md` y la carpeta `guides/`.
5. **Hallazgos:** por defecto `docs/prd/hallazgos-prd.md`. Opcional. **No se pasa al
   revisor**: sirve después para no duplicar.

Usa rutas absolutas.

## Fase 1: Lanzar el revisor

Lanza el subagente `product-definition:prd-reviewer` con este mensaje, y nada más:

```
PRD: <ruta>
Borrador de alcance: <ruta, o «no existe»>
Glosario: <ruta, o «no existe»>
Guías: <ruta de la carpeta de write-prd>
```

**No añadas nada:** ni resúmenes del PRD, ni opiniones sobre su calidad, ni qué mirar con
más atención, ni decisiones de la conversación, ni hallazgos ya conocidos. Cualquier cosa
que añadas le quita al revisor el contexto limpio, que es lo que hace útil la revisión. Su
criterio está en su propia definición.

## Fase 2: Filtrar los hallazgos

El revisor puede equivocarse, y tú tienes un sesgo: conoces la conversación en la que se
escribió el PRD. Filtra con cuidado:

1. **Comprueba la evidencia** de cada hallazgo: que la cita existe y dice lo que el
   revisor afirma.
2. **Clasifícalo:**
   - **Confirmado:** la evidencia es real y el escenario de fallo es plausible.
   - **Dudoso:** la evidencia es real, pero el escenario depende de algo que no está
     escrito en el PRD (una decisión tomada en conversación, por ejemplo). Si es así, eso
     también es información: lo decidido y no escrito no existe para quien lea el PRD.
   - **Descartado:** la cita no existe, no dice eso, u otra parte del PRD lo resuelve.
     Descartar exige citar la parte del PRD que lo resuelve. Ante la duda, dudoso, no
     descartado.
3. **Quita duplicados** con el fichero de hallazgos, si existe: si un hallazgo ya está
   allí, resuelto o pendiente, indícalo y no lo cuentes como nuevo.

Presenta a la persona los hallazgos confirmados y dudosos, de más a menos severo, con tu
clasificación y su motivo. Los descartados, en una lista breve al final, con la cita que
los resuelve. Añade lo que el revisor dice que resistió.

## Fase 3: Guardar

Ofrece guardar los confirmados y los dudosos que la persona quiera conservar en el fichero
de hallazgos (por defecto `docs/prd/hallazgos-prd.md`; si no existe, créalo):

- en una sección nueva, «Revisión adversarial <fecha de hoy>»;
- cada uno con id `H-n`, continuando la numeración del fichero; los `R-n` del revisor no
  se conservan;
- con qué ocurre, la evidencia, el escenario de fallo y la propuesta;
- sin `[RESUELTO]`: se resuelven en la sesión del PRD.

Este es el mismo fichero que `/product-definition:write-prd` propone retomar al empezar.

**No edites el PRD.** Las correcciones se deciden y se aplican en la sesión del PRD.
