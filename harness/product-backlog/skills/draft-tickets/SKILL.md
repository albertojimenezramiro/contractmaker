---
name: draft-tickets
description: Descompone una historia de usuario en tickets (unidades de trabajo de una sesión), con su naturaleza, capas, entrega, dependencias y definición de terminado compuesta. Tras acordar la lista, propone por sí sola talla, riesgo y orden de implementación. Con aprobación, escribe los tickets, la cobertura, el grafo de dependencias y el orden en el fichero de la historia. Usar justo antes de implementar una historia con criterios ya acordados.
argument-hint: "<E-n-m o fichero de la historia>"
disable-model-invocation: true
---

# Tickets de una historia

Descompón una historia en tickets: la unidad de trabajo que una persona (o una persona con
un agente) termina en una sesión. Se crean justo antes de implementar, nunca con mucha
antelación, para planificar esa implementación.

Un ticket que sale de una historia **hereda sus criterios de aceptación y nunca define
criterios nuevos**. Si la historia dice la regla, el ticket dice qué capa interviene para
cumplirla, no cómo.

Argumento (historia): $ARGUMENTS

## Fase 0: Entrada

1. **Historia.** Su fichero en `docs/backlog/<carpeta-épica>/`. Léela entera.
   - Si sus criterios siguen «_Pendientes._», o tiene preguntas abiertas que los afectan,
     **para** y recomienda `/product-backlog:write-acceptance-criteria`.
   - Si tiene «Pendiente de incorporar al PRD», avisa y sigue.
2. **Definición de terminado:** `docs/definition-of-done.md`. Si no existe, **para** y
   recomienda `/product-backlog:define-done`: sin él, el DoD de los tickets se inventaría.
3. **Épica:** su README, para el orden de las historias y sus dependencias.
4. **PRD** (ruta enlazada en el índice del backlog o `docs/prd/prd.md`): solo los RNF y los
   puntos abiertos que citan la historia o su épica.
5. **Decisiones de arquitectura:** si existe `docs/architecture/decisions.md`, las
   decisiones pendientes que afectan a esta historia son riesgo o bloqueo.
6. **Código:** qué capas ya están hechas, qué base de pruebas hay, qué patrones existen.
   Para saber qué existe, no para diseñar.
7. **Tickets de otras historias:** para las dependencias externas y, los ya implementados,
   como referencias de talla con su línea «Desviación» si la tienen.
8. **Tickets existentes de esta historia.** Si ya tiene sección «Tickets», pregunta si se
   revisa o se rehace. Los ids ya asignados no se renumeran ni se reutilizan.

## Fase 1: Descomposición

Método, en este orden:

1. **Capas de cada criterio:** para cada criterio de aceptación, qué capas del DoD
   intervienen.
2. **Tickets:** agrupa, normalmente uno por capa. Cada ticket declara una naturaleza y una o
   varias capas, con los nombres de `definition-of-done.md`. Si una capa ya está resuelta en
   el código, no hay ticket para ella.
3. **Cobertura:** tabla criterio · ticket que lo cierra · tickets que contribuyen. Lo cierra
   el ticket con el que el criterio se puede comprobar de punta a punta. Ningún criterio sin
   ticket que lo cierre. Un ticket que no cierra ningún criterio necesita un motivo.
4. **Dependencias:** solo las reales («no puede empezar sin…»), no las preferencias.
   Incluye las externas: otras historias, infraestructura, puntos abiertos del PRD,
   decisiones pendientes del mapa de arquitectura. Distingue las que impiden empezar de las
   que solo impiden cerrar.
5. **Definición de terminado:** `proyecto + <ids de su naturaleza> + <ids de sus capas>`,
   más las condiciones propias del ticket, si las hay.

Formato de cada ticket en la conversación:

```
<letra> · <título> · <naturaleza> · <capas>
Entrega: <una frase; cierra CA-n, CA-m>
Depende de: <tickets o dependencias externas; indica si solo impide cerrar>
Definición de terminado: proyecto + <ids>
Condiciones propias: <solo las que no salen del DoD, o «ninguna»>
```

Reglas:

- **No diseñes.** El ticket nombra la capa y qué parte del comportamiento entrega, no cómo:
  nada de columnas, tipos, nulos, índices, rutas ni códigos de estado. Eso queda para la
  implementación.
- **No inventes criterios.** Si falta un comportamiento, es una pregunta sobre la historia,
  no una condición del ticket. Esta skill no edita los criterios: se resuelven con
  `/product-backlog:write-acceptance-criteria`.
- **Las reglas de negocio no van en la definición de terminado.**
- **Las pruebas van en cada ticket.** Un ticket de cobertura solo recoge lo que ningún otro
  cubre.
- **Más de cinco tickets:** di si la historia debería dividirse. La división se hace con
  `/product-backlog:draft-stories`.
- **Identifica los tickets con letras.** La numeración se asigna al escribir.

Presenta:

1. Las capas de cada criterio.
2. Los tickets.
3. La tabla de cobertura.
4. El grafo de dependencias en Mermaid, con los tickets y las dependencias externas; línea
   continua para lo que impide empezar, discontinua para lo que solo impide cerrar. Si hay
   ciclos, dilo: la división está mal, y quizá haga falta separar lo común en un ticket.
5. Tus dudas, separadas en **preguntas sobre la historia** y **dudas sobre la división**.

Itera con la persona, como mucho 3 preguntas o propuestas por ronda. Si cambia alguna
dependencia, vuelve a presentar el grafo. **Para hasta que la persona apruebe la lista.**

## Fase 2: Talla, riesgo y orden

En cuanto la lista esté aprobada, propón, sin esperar a que te lo pidan:

- **Talla:** XS, S, M o L. XL significa que hay que dividirlo. Es relativa: sirve para
  comparar tickets, y la sesión de trabajo marca el máximo. Justifícala con:
  - cuántas piezas toca;
  - cuántos casos tiene (criterios que le corresponden, límites);
  - si hay un patrón previo en el código (el primero siempre cuesta más);
  - cuánto se desconoce (algo nunca usado, una decisión sin tomar);
  - qué exige su definición de terminado (las pruebas también cuestan).

  Compara con los tickets ya implementados de otras historias, y usa sus desviaciones para
  no repetir el mismo error de estimación. Si no hay referencias, elige el ticket que mejor
  se entiende como ancla (M) y di cuál es. En la duda entre dos tallas, la mayor.
- **Riesgo:** alto, medio o bajo. Fuentes: errores silenciosos, incertidumbre técnica,
  decisiones pendientes (una decisión del mapa de arquitectura que sigue «Pendiente» y de la
  que depende el ticket es riesgo alto o un bloqueo), mucho trabajo dependiente, piezas
  compartidas del entorno, cambios difíciles de deshacer.
- **Nota de riesgo:** qué puede fallar, por qué, cómo se notaría (o por qué no se notaría) y
  qué hacer.
- **Orden de implementación:** dependencias primero; a igualdad, lo más arriesgado antes;
  después, el valor. Con el motivo de cada posición y qué puede hacerse en paralelo.
- **Qué información te falta** para estimar con más confianza, y cómo cambiaría la talla o
  el riesgo según la respuesta.

Marca la talla, el riesgo, la nota de riesgo y el orden con `[PROPUESTO]`.

**No cambies la lista de tickets.** Si crees que alguno debe dividirse, fusionarse o
necesita un ticket previo de investigación, propónlo como reapertura. Si la persona la
aprueba, vuelve a la fase 1 solo para ese cambio, presenta de nuevo el grafo y propón la
talla y el riesgo de los tickets nuevos o modificados.

Presenta la lista completa. **Para hasta que la persona confirme o corrija.** Lo que apruebe
pierde la marca; lo que no apruebe sigue `[PROPUESTO]` (por ejemplo, hasta que lo vea el
equipo). Si cambia un riesgo, recalcula el orden.

## Fase 3: Escribir

Solo con aprobación explícita, en el fichero de la historia, **sin cambiar nada más del
fichero**:

1. Añade al final una sección `## Tickets`, con el formato de
   [tickets-template.md](tickets-template.md):
   - los tickets, tal y como han quedado;
   - la cobertura;
   - el grafo de dependencias;
   - el orden de implementación.
2. **Ids:** `<id-historia>.T<n>` (E2-H1.T1, E2-H1.T2…), numerados según el orden de
   implementación actual. Son definitivos: si el orden cambia, cambia la tabla de orden, no
   los ids. Un ticket nuevo toma el siguiente número libre; el de uno descartado no se
   reutiliza.
3. `[PROPUESTO]` se mantiene detrás del valor de los campos no aprobados, y en la tabla de
   orden mientras quede algún riesgo propuesto.

Todo en castellano.

## Al terminar

Sugiere el siguiente paso:

- normalmente, un cambio de OpenSpec con la historia (`/opsx:propose` con su fichero): un
  cambio por historia, con un grupo de tareas por ticket;
- si quedan decisiones de arquitectura o puntos abiertos que bloquean algún ticket,
  `/opsx:explore` antes, o tomar la decisión con `/arch-decisions:make-decision`.

Recuerda que, al cerrar un ticket cuya talla resultó desviada, conviene añadir a mano la
línea «Desviación» (formato en [tickets-template.md](tickets-template.md)): es lo que
permite estimar mejor los siguientes.
