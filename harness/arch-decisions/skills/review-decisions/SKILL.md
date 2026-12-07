---
name: review-decisions
description: Revisión adversarial del conjunto de decisiones de arquitectura con un subagente de contexto limpio, cuyo objetivo es demostrar que no sirven al producto. Comprueba sobre todo que las decisiones fundacionales no cierran lo que se ha aplazado. Después filtra los hallazgos con la persona y ofrece guardarlos. Usar con las fundacionales decididas, antes de la iteración 0, y al cerrar una decisión aplazada importante.
argument-hint: "[ruta del mapa de decisiones]"
disable-model-invocation: true
---

# Revisión adversarial de las decisiones

Lanza una revisión adversarial de las decisiones de arquitectura con el subagente
`arch-decisions:decisions-reviewer`, que no conoce esta conversación, y trabaja después
sus hallazgos con la persona.

El valor de la revisión está en que el revisor llegue sin contexto. Tu trabajo es
prepararle las rutas, no contaminarlo, y filtrar después lo que traiga.

Argumento opcional (ruta del mapa): $ARGUMENTS

## Fase 0: Localizar los documentos

1. **Mapa:** la ruta de `$ARGUMENTS` o, si no hay, `docs/architecture/decisions.md`. Si no
   existe, recomienda `/arch-decisions:map-decisions` y no sigas.
2. **ADR:** la carpeta `docs/architecture/adr/`. Si no hay ningún ADR, no hay nada que
   revisar todavía: dilo y no sigas.
3. **PRD:** la ruta de la cabecera del mapa o, si no, `docs/prd/prd.md`. No sigas sin él.
4. **Backlog:** por defecto `docs/backlog/README.md`. Opcional.
5. **C4:** por defecto `docs/architecture/c4.md`. Opcional.
6. **Hallazgos:** `docs/architecture/hallazgos-decisiones.md` y
   `docs/prd/hallazgos-prd.md`. Opcionales. **No se pasan al revisor**: sirven después
   para no duplicar.

Usa rutas absolutas.

## Fase 1: Lanzar el revisor

Lanza el subagente `arch-decisions:decisions-reviewer` con este mensaje, y nada más:

```
Mapa de decisiones: <ruta>
ADR: <ruta de la carpeta>
PRD: <ruta>
Backlog: <ruta, o «no existe»>
C4: <ruta, o «no existe»>
```

**No añadas nada:** ni resúmenes, ni lo que se discutió al decidir, ni qué mirar con más
atención, ni hallazgos ya conocidos. Cualquier cosa que añadas le quita al revisor el
contexto limpio, que es lo que hace útil la revisión.

## Fase 2: Filtrar los hallazgos

El revisor puede equivocarse, y tú tienes un sesgo: conoces la conversación en la que se
tomaron las decisiones. Filtra con cuidado:

1. **Comprueba la evidencia** de cada hallazgo: que la cita existe y dice lo que el
   revisor afirma.
2. **Si el hallazgo depende de una capacidad de una tecnología** (que una librería no
   permite algo, que una versión no existe), compruébalo en la documentación oficial y
   di la fuente. El revisor no tiene acceso a la web.
3. **Clasifícalo:**
   - **Confirmado:** la evidencia es real y el escenario de fallo es plausible.
   - **Dudoso:** la evidencia es real, pero el escenario depende de algo que no está
     escrito. Lo decidido y no escrito no existe para quien lea los ADR.
   - **Descartado:** la cita no existe, no dice eso, u otro documento lo resuelve.
     Descartar exige citar lo que lo resuelve. Ante la duda, dudoso.
4. **Quita duplicados** con los ficheros de hallazgos.

Presenta los confirmados y dudosos, de más a menos severo, con tu clasificación y su
motivo; los descartados, en una lista breve al final con la cita que los resuelve; y lo
que el revisor dice que resistió.

## Fase 3: Guardar

Ofrece guardar los que la persona quiera conservar. Cada hallazgo va a un fichero según
dónde esté el defecto:

- **En las decisiones** → `docs/architecture/hallazgos-decisiones.md` (si no existe,
  créalo). Se resuelven con `/arch-decisions:make-decision` sobre la decisión afectada: si
  ya estaba decidida, con un ADR nuevo que reemplace al anterior.
- **En el PRD** (un RNF sin cifra que impide decidir, una restricción que falta) →
  `docs/prd/hallazgos-prd.md`. Se resuelven con `/product-definition:write-prd`.

En ambos casos:

- en una sección nueva, «Revisión adversarial de la arquitectura <fecha de hoy>»;
- cada uno con id `H-n`, continuando la numeración de su fichero; los `R-n` del revisor
  no se conservan;
- con qué ocurre, la evidencia, el escenario de fallo, la decisión afectada (`D-n`) y la
  propuesta;
- sin `[RESUELTO]`.

**No edites el mapa, los ADR ni el PRD.** Las correcciones se deciden en su skill.
