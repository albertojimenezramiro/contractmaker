---
name: define-done
description: Define o audita la definición de terminado (DoD) de un proyecto a partir de lo que el proyecto ya obliga. Inventaría comandos, CI, hooks, agentes de revisión e instrucciones; propone capas, naturalezas de ticket y condiciones con id estable y forma de garantizarse; implementa, con aprobación, las automatizaciones que cierran huecos de garantía; y conecta el DoD con CLAUDE.md y OpenSpec. Usar después de la iteración 0, antes de los primeros tickets, y de nuevo al añadir una capa o cuando se escapa un fallo.
disable-model-invocation: true
---

# Definición de terminado del proyecto

Define la definición de terminado (DoD): las condiciones que debe cumplir un ticket para
darse por terminado y entregable. Dependen del proyecto y del tipo de ticket, nunca de lo
que hace el ticket: lo que hace lo dicen sus criterios de aceptación.

El DoD de un ticket se compone así:

**proyecto + su naturaleza + cada una de sus capas + sus condiciones propias**

- **Proyecto:** aplica a todos los tickets.
- **Naturaleza:** por qué se hace el ticket (funcionalidad, bug, refactorización…).
- **Capa:** qué parte del sistema toca (datos, API, interfaz…). Un ticket declara una
  naturaleza y una o varias capas.
- **Propias:** rara vez, una condición única de un ticket. Se escriben en el ticket, no
  aquí.

Un DoD escrito es una petición; uno automatizado, una garantía. Por eso cada condición dice
cómo se garantiza, y esta skill intenta que se garanticen cuantas más mejor.

## Fase 0: Inventario

Lee, sin proponer nada todavía:

1. **Comandos:** los scripts de los manifiestos (`package.json`, `pyproject.toml`,
   `Makefile`, `Cargo.toml`…), en cada parte del proyecto: lint, typecheck, tests, build,
   formato, migraciones.
2. **Lo que ya obliga:**
   - los workflows de CI: cada paso, sobre qué ramas o eventos corre y si bloquea la
     fusión (si no se puede saber desde el repositorio, pregúntalo);
   - los hooks de git (`.husky/`, `lefthook.yml`, `.pre-commit-config.yaml`…);
   - los hooks de Claude Code (`.claude/settings.json`);
   - los agentes de revisión (`.claude/agents/`).
3. **Reglas escritas:** `CLAUDE.md` y, si existe, `openspec/config.yaml`. Muchas reglas de
   proceso son ya condiciones de DoD sin llamarse así.
4. **Estructura:** las carpetas del código y la arquitectura decidida (los ADR o
   `docs/architecture/decisions.md`): de ahí salen las capas.
5. **DoD existente:** si existe `docs/definition-of-done.md`, léelo y pregunta si se
   **revisa** (cambiar capas, naturalezas o condiciones) o se **audita** (comprobar que cada
   marca sigue siendo verdad; por ejemplo, que el paso de CI de una condición `[CI]` sigue
   existiendo y bloqueando).

Si el proyecto aún no tiene lint, tests o CI, dilo: el DoD se define mejor después de la
iteración 0, sobre lo que funciona. Ofrece esperar o un DoD mínimo con todo `[manual]`.

Presenta el inventario: qué obliga hoy el proyecto, dónde y cómo.

## Fase 1: Capas y naturalezas

- **Capas:** salen de la estructura real y de la arquitectura decidida, no de una lista
  genérica. Cada una con una frase sobre qué incluye, para que un ticket sepa si la toca.
- **Naturalezas:** parte de estas cinco y pregunta si sobra o falta alguna:
  - **Funcionalidad:** entrega criterios de una o varias historias.
  - **Bug:** hace cumplir un criterio o requisito que se incumplía.
  - **Refactorización:** cambia el código sin cambiar el comportamiento.
  - **Habilitador:** permite que otros tickets se puedan hacer o cerrar.
  - **Cobertura:** añade pruebas a algo que ya existe.

Como mucho 3 preguntas por ronda. Para hasta que la persona apruebe capas y naturalezas: las
condiciones cuelgan de ellas.

## Fase 2: Condiciones

Para cada sección (proyecto, cada naturaleza, cada capa), propón sus condiciones, partiendo
de lo que el proyecto ya obliga en la práctica. Cada condición lleva:

- **Id:** `P-n` (proyecto), `N-<NAT>-n` (naturaleza: `N-FUN`, `N-BUG`, `N-REF`, `N-HAB`,
  `N-COB`…), `C-<CAPA>-n` (capa: `C-API`, `C-DAT`, `C-UI`…).
- **Origen:** de dónde sale («paso `lint` del workflow `ci.yml`», «regla de proceso de
  `CLAUDE.md`», «nueva»). Solo en la conversación; no se escribe en el fichero.
- **Marca**, según cómo se garantiza **hoy**:
  - `[hook]`: un hook de Claude Code bloquea al agente si no se cumple;
  - `[CI]`: un paso del pipeline lo comprueba y bloquea la fusión. Solo si el paso existe y
    bloquea de verdad;
  - `[revisión]`: lo comprueba la revisión adversarial del PR;
  - `[manual]`: lo comprueba una persona antes de cerrar.

  Una condición puede llevar varias marcas.

Antes de presentarlas, pásales estas comprobaciones:

- **¿Se responde con sí o no?** Dos personas distintas tienen que responder lo mismo y
  saber cómo comprobarlo. Desconfía de «bien», «correcto», «adecuado», «suficiente»,
  «limpio», «documentado»: di qué mirar o qué comando ejecutar.
- **¿Tiene adjetivos de calidad?** «Rendimiento aceptable» no es DoD: es un RNF.
- **¿Es una regla de negocio?** Entonces es un criterio de aceptación y va en la historia.
- **¿Vale para cualquier ticket de su sección?** Si solo vale para uno, es una condición
  propia de ese ticket.
- **¿Es corta la lista?** Unas cinco de proyecto y dos o tres por naturaleza o capa. Un DoD
  largo no se lee, tampoco por un agente.

Presenta las condiciones con su origen y su marca. Para hasta que la persona las apruebe o
corrija.

## Fase 3: Huecos de garantía

Lista las condiciones `[revisión]` o `[manual]` que podrían automatizarse, y las `[CI]` o
`[hook]` cuyo mecanismo no bloquea de verdad, de más a menos útil (lo que más falla o más
cuesta revisar, primero). Para cada una, una propuesta concreta:

- **Paso de CI:** qué comando, en qué workflow, y que bloquee la fusión.
- **Hook de Claude Code:** qué evento (`Stop` para impedir que el agente termine con
  comprobaciones en rojo, `PreToolUse` sobre `git commit`, `PostToolUse` para formatear un
  fichero editado), qué script y qué coste tiene (un `Stop` corre al final de cada turno:
  debe ser rápido y no correr si no hay cambios).
- **Hook de git:** cuando la condición debe valer también para las personas.

**Antes de escribir un hook de Claude Code, comprueba su formato y su comportamiento en la
documentación oficial de Claude Code** (estructura de `settings.json`, la entrada que recibe
el script, el significado de sus códigos de salida, cómo evitar bucles en `Stop`). No lo
escribas de memoria.

Implementa solo las que la persona apruebe, **de una en una**:

1. Escribe el cambio.
2. Compruébalo: ejecuta el script o el comando, y, si se puede, provoca el fallo para ver
   que bloquea.
3. Actualiza la marca de la condición.

Al terminar, recuerda que estos cambios son código del proyecto y siguen su proceso (rama,
commit, PR, si las instrucciones del proyecto lo piden).

## Fase 4: Escribir y conectar

Con aprobación explícita:

1. **`docs/definition-of-done.md`**, con el formato de [dod-template.md](dod-template.md).
2. **`CLAUDE.md`:** propón como cambio concreto el enlace al DoD y, si hay reglas de proceso
   que ahora son condiciones del DoD, que remitan a él en lugar de repetirlas.
3. **`openspec/config.yaml`**, si el proyecto usa OpenSpec. Propón como cambio concreto:
   - en `context`, la referencia al DoD por su ruta;
   - en `rules.tasks`:
     - si la historia tiene tickets, un grupo por ticket con su id en el título, en el
       orden acordado;
     - cada grupo termina con las tareas de verificación del DoD de su ticket, citando las
       condiciones por id, sin copiarlas;
     - lo que un ticket dice que no se hace no genera tareas.

   Si ya hay reglas equivalentes, respétalas y propone solo lo que falte.

No toques nada de esto sin aprobación.

## Ids estables

Los tickets citan las condiciones por id:

- un id no se reutiliza nunca;
- una condición que se retira se queda tachada con la fecha
  (`~~C-UI-2~~ retirada <fecha>`), para que los tickets antiguos se sigan entendiendo;
- si cambia la redacción sin cambiar lo que se comprueba, se mantiene el id; si cambia lo
  que se comprueba, es otra condición con id nuevo.

Todo en castellano.

Al terminar, si hay historias con criterios listos, sugiere
`/product-backlog:draft-tickets` sobre la siguiente que vaya a implementarse.
