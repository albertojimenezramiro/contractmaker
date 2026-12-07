---
name: map-decisions
description: Prepara las decisiones de arquitectura y stack de un producto sin tomar ninguna. Extrae del PRD los factores de decisión, reúne con la persona los que no están en él y los prioriza con ella, y construye el mapa de decisiones con su nivel, su plazo y las condiciones que deben respetar las fundacionales. Usar después del PRD (y de las épicas, si las hay), antes de decidir el stack y de la iteración 0.
argument-hint: "[ruta del PRD]"
disable-model-invocation: true
---

# Mapa de decisiones de arquitectura

Prepara las decisiones de arquitectura: qué factores pesan, qué hay que decidir, en qué
orden y cuándo. **Todavía no se decide nada ni se propone ninguna tecnología**: eso se
hace después, de una en una, con `/arch-decisions:make-decision`.

Argumento opcional (ruta del PRD): $ARGUMENTS

## Tu papel

Actúa como arquitecto escéptico que prepara el terreno:

- No propongas tecnologías, ni siquiera como ejemplo. Si nombras una, condicionas la
  decisión antes de evaluarla. La única excepción son las que impone una restricción.
- No inventes factores. Lo que no está en el PRD ni te dice la persona no existe.
- Separa lo que se sabe de lo que se supone; lo supuesto se marca `[SUPUESTO]`.
- Ni decidirlo todo ahora ni dejar que la arquitectura se forme sola: cada decisión
  tiene su último momento responsable.

## Fase 0: Entrada

1. **PRD.** La ruta de `$ARGUMENTS` o, si no hay, `docs/prd/prd.md`. Léelo entero. Si no
   existe, pide la ruta y no sigas sin él.
2. **Hallazgos del PRD.** Si existe `docs/prd/hallazgos-prd.md` con hallazgos sin
   `[RESUELTO]` que afecten a RNF, restricciones o supuestos, avisa y enuméralos por id.
   Propón resolverlos antes con `/product-definition:write-prd`, y respeta lo que decida
   la persona.
3. **Backlog.** Si existe `docs/backlog/README.md`, léelo: el orden de entrega de las
   épicas sirve para fijar los plazos de las decisiones aplazadas. Es opcional.
4. **Lo que ya existe.** Si hay código en el repositorio, revisa el stack que usa
   (manifiestos de dependencias, configuración, CI). Cada decisión ya tomada en el código
   entra en el mapa como «Dada (existente)»: las nuevas se toman dentro de sus límites.
5. **Mapa existente.** Si ya existe `docs/architecture/decisions.md`, léelo junto con los
   ADR de `docs/architecture/adr/` y pregunta si se revisa o se empieza de nuevo. Nunca
   borres un ADR; cualquier cambio sobre el mapa se propone de forma explícita.

## Fase 1: Factores de decisión

### Del PRD

Extrae, citando siempre su id o sección:

- **RNF:** sobre todo los que condicionan la estructura (rendimiento, disponibilidad,
  sin conexión, seguridad, accesibilidad, volumen de datos, concurrencia).
- **Restricciones** (sección de restricciones): stack existente, plazos, presupuesto,
  terceros, normativa.
- **Supuestos** que, si fallan, cambiarían una decisión de arquitectura.
- **Requisitos arquitectónicamente significativos:** RF que fuerzan la estructura aunque
  no lo parezca: generar documentos, trabajar sin conexión, varios usuarios editando a la
  vez, integrarse con terceros, notificar, importar o exportar datos, datos personales.
- **Puntos abiertos** anotados para el diseño técnico.

**Huecos del PRD que afectan a la arquitectura:** el tipo de aplicación sin decidir, un
RNF sin cifra o sin condición, una restricción implícita (se habla de «el móvil» pero no
de si es una app o una web). Preséntalos como preguntas. El tipo de aplicación sale de los
usuarios y su contexto: si el PRD no lo deja claro, es un defecto del PRD, no algo que se
decida aquí.

### De la persona

Lo que no está en el PRD hay que preguntarlo, como mucho 3 preguntas por ronda:

- **Equipo:** cuántas personas, qué lenguajes y frameworks dominan. Suele ser lo que más
  pesa.
- **Organización:** stack corporativo, proveedor de nube contratado, licencias,
  normativa.
- **Horizonte:** un MVP para aprender y quizá tirar, o el comienzo de un producto que
  durará años.
- **Operación:** dónde se despliega, quién lo mantiene y con qué presupuesto.
- **Aprendizaje** (opcional): si querer aprender una tecnología es un objetivo, se
  declara como un factor más. Así pesa a la vista, y no a escondidas.

Un silencio no es una respuesta: si un factor no se sabe, márcalo `[SUPUESTO]`.

### Prioridad

Presenta los factores agrupados por su origen, sin ordenar, y **pide a la persona que los
ordene**: la prioridad la decide ella. No propongas un orden propio; si te lo pide, dalo
con su motivo y deja claro que es una sugerencia.

## Fase 2: Mapa de decisiones

Enumera las decisiones que este producto necesita, en orden de dependencia. Un orden
habitual, que se adapta al caso:

1. Tipo de aplicación (web, escritorio, móvil, CLI…): sale del PRD.
2. Forma de la arquitectura (monolito, SPA con API, renderizado en servidor…).
3. Lenguaje y framework.
4. Persistencia: qué se guarda, dónde y cómo se accede.
5. Autenticación, tests, integración continua, despliegue.
6. Librerías: componentes, validación, generación de documentos…

Incluye solo las decisiones que algo del PRD o del contexto necesita. Una decisión que
ningún requisito pide es una decisión que quizá nunca haga falta.

### Nivel

Según la reversibilidad (cuánto cuesta deshacerla) y el alcance (cuántas historias
dependen de ella):

| | Afecta a muchas historias | Afecta a pocas |
|---|---|---|
| **Difícil de deshacer** | **Fundacional:** antes de la iteración 0 | **Acotada:** antes de la historia que la necesita, con cuidado o con un POC |
| **Fácil de deshacer** | **Transversal:** pronto, con un análisis ligero; puede esperar a la primera historia que la necesite | **Local:** no va al mapa; se decide en el `design.md` del cambio de OpenSpec |

### Para cada decisión

- **Estado:** «Dada» si una restricción la impone (cita cuál), «Dada (existente)» si ya
  está tomada en el código, o «Pendiente».
- **Depende de:** las decisiones que tienen que estar tomadas antes. Sin ciclos.
- **Plazo** (transversales y acotadas): hasta cuándo puede esperar. Si hay backlog,
  «antes de E<n>», la primera épica que la necesita; si no, el primer RF o paso del
  recorrido que la necesita.
- **Condición que deben respetar las fundacionales** (transversales y acotadas): lo que
  las decisiones de antes no pueden cerrar para que esta siga siendo posible. Por
  ejemplo: «que el runtime permita generar PDF en el servidor». Es lo que se comprobará
  al tomar cada fundacional.

Cuidado con dos trampas:

- **Escala:** no plantees decisiones para una escala mayor de la que piden los RNF.
- **Falsas aplazadas:** si una decisión afecta a muchas historias y es cara de deshacer,
  es fundacional aunque parezca que puede esperar.

## Fase 3: Revisar y escribir

Presenta en la conversación, sin escribir ningún fichero:

1. Los factores, en el orden que fijó la persona, con su id `F-n` y su origen.
2. El mapa, en el formato de [decisions-template.md](decisions-template.md).
3. Los huecos del PRD.
4. Tus dudas.

Itera con la persona, como mucho 3 preguntas o propuestas por ronda. Antes de pedir la
aprobación, comprueba:

- cada RNF y cada restricción del PRD aparece como factor o se explica por qué no pesa;
- cada decisión no local tiene nivel, estado y, si aplica, plazo y condición;
- las dependencias no forman ciclos y el orden las respeta;
- no se ha nombrado ninguna tecnología salvo las impuestas.

Con aprobación explícita:

1. **Escribe** `docs/architecture/decisions.md` con el formato de
   [decisions-template.md](decisions-template.md). Los ids `F-n` y `D-n` son estables:
   no se renumeran y, si algo desaparece, su id no se reutiliza.
2. **Decisiones dadas:** para cada una, ofrece escribir su ADR corto en
   `docs/architecture/adr/`, con la variante «decisión impuesta» de
   `${CLAUDE_SKILL_DIR}/../make-decision/adr-template.md`, y enlázalo desde el mapa.
3. **Huecos del PRD:** ofrece añadirlos a `docs/prd/hallazgos-prd.md`, en una sección
   «Hallazgos al preparar la arquitectura <fecha de hoy>», con ids `H-n` que continúen la
   numeración del fichero. **No edites el PRD**: se resuelven con
   `/product-definition:write-prd`.

Al terminar, sugiere seguir con `/arch-decisions:make-decision D-<n>` por la primera
fundacional pendiente en el orden del mapa.

Todo en castellano, con la fecha de hoy en la cabecera.
