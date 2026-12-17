---
name: adversarial-review
description: Revisión adversarial del código de un cambio de ContractMaker con el subagente code-reviewer, sin el contexto de la conversación, incluido el mutation testing. Úsala después de /openspec-verify-change y antes de archivar, o cuando el usuario pida una revisión adversarial de una rama o un cambio.
argument-hint: "[nombre del cambio de OpenSpec | rama]"
---

# Revisión adversarial del código

Lanza el subagente `code-reviewer`, que no conoce esta conversación, y trabaja después sus
hallazgos con el usuario. El valor de la revisión está en que el revisor llegue sin
contexto. Tu trabajo es prepararle las rutas, no contaminarlo, y filtrar después lo que
traiga.

Argumento: $ARGUMENTS

## Fase 0: Alcance

1. **Rama.** La revisión es siempre sobre la rama actual, porque el revisor ejecuta los
   tests en local. Si el argumento nombra otra rama, pide al usuario que la cambie y para.
   Si la rama actual es `main`, para.
2. **Cambios sin commit.** Si `git status` muestra cambios en código o en tests, avisa:
   el revisor ejecuta los mutantes sobre `HEAD`, y lo que no está en un commit no se
   revisa bien. Que el usuario decida si sigue.
3. **Rango.** En una rama de historia, los commits del ticket: desde el padre del primer
   commit de la rama con su id como ámbito (`git log --reverse --grep`) hasta `HEAD`.
   Comprueba con `git log --oneline <inicio>..HEAD` que todos los commits del rango
   llevan ese ámbito; si alguno no lo lleva, o no hay ninguno, para y pregunta. En otra
   rama, `git merge-base main HEAD` hasta `HEAD`.
4. **Cambio de OpenSpec.** El del argumento o, si no hay, el de `openspec/changes/` (sin
   `archive/`) que corresponda a la rama. Si no hay ninguno, la revisión sigue sin specs.
5. **Ticket.** El que cite el cambio en su `proposal.md` o el que dé el nombre de la rama,
   en `docs/backlog/`.

Usa rutas absolutas.

## Fase 1: Lanzar el revisor

Lanza el subagente `code-reviewer` con este mensaje, y nada más:

```
Repositorio: <ruta>
Diff: <merge-base>..HEAD
Cambio de OpenSpec: <ruta de la carpeta, o «no existe»>
Ticket: <ruta, o «no existe»>
CLAUDE.md: <ruta>
PRD: <ruta>
Glosario: <ruta>
ADR: <ruta de la carpeta>
```

**No añadas nada:** ni resúmenes, ni qué mirar con más atención, ni decisiones de la
conversación, ni problemas ya conocidos. Su criterio está en su propia definición.

## Fase 2: Filtrar los hallazgos

Conoces la conversación en la que se implementó el cambio, y eso te sesga. Filtra con
cuidado:

1. **Comprueba la evidencia** de cada hallazgo: que el `fichero:línea` existe y dice lo
   que afirma el revisor. Si cita la salida de un comando, vuelve a ejecutarlo. Si es un
   superviviente ejecutado, basta con que el mutante y el test estén bien identificados.
2. **Clasifícalo:**
   - **Confirmado:** la evidencia es real y el escenario de fallo es plausible.
   - **Dudoso:** la evidencia es real, pero el escenario depende de algo que no está
     escrito en el cambio de OpenSpec, el PRD o un ADR. Eso también es información: lo
     decidido y no escrito no existe para quien mantenga el código.
   - **Descartado:** la evidencia no existe o no dice eso, u otra parte del código, de
     los tests o de las specs lo resuelve. Descartar exige citar esa parte. Ante la duda,
     dudoso, no descartado.
3. **Comprueba el veredicto** con los hallazgos que quedan. Si un Blocker resulta
   descartado, el veredicto puede cambiar: dilo.
4. **Comprueba que el worktree temporal se borró** (`git worktree list`). Si quedó alguno,
   bórralo.

Presenta al usuario el veredicto, los hallazgos confirmados y dudosos de más a menos
severo, con tu clasificación y su motivo, y la tabla de mutantes. Los descartados van en
una lista breve al final, con la cita que los resuelve. Añade lo que el revisor dice que
resistió y si recomiendas archivar:

- **FAIL:** no archivar.
- **PASS WITH GAPS:** archivar solo si el usuario acepta cada Major.
- **PASS:** se puede archivar.

## Fase 3: Guardar

Si hay un cambio de OpenSpec, ofrece guardar el informe en
`openspec/changes/<cambio>/reports/<AAAA-MM-DD>-adversarial-review-<ticket>.md`. Así se archiva con
el cambio. El informe lleva:

- el veredicto final y la fecha;
- el rango revisado y la evidencia ejecutada;
- los hallazgos confirmados y los dudosos que el usuario quiera conservar, con id `AR-n`
  y su clasificación; los `R-n` del revisor no se conservan;
- la tabla de mutantes;
- los descartados, con su motivo;
- lo que resistió.

Escribe solo lo que el usuario apruebe. Sin cambio de OpenSpec, el informe se queda en la
conversación.

**No corrijas nada en esta skill.** Cada hallazgo se decide con el usuario y se arregla
después, en el código, en los tests (`/openspec-apply-change`) o en los artefactos del
cambio (`/openspec-update-change`).
