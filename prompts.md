# Prompts

Los prompts principales de cada sección, como máximo tres, cada uno enlazado a su
entrada del [registro completo](docs/prompts.md) de todas las sesiones. Antes de las
secciones de la plantilla, la sección 0 explica el arnés de IA con el que trabajo, con las
herramientas, los modelos, el contexto y los prompts clave que pide el máster y para los
que la plantilla no tiene sección; al final, «Criterio humano», que el máster también
pide, recoge los momentos en que mi decisión cambió lo que proponía la IA.

## Índice

0. [El arnés: cómo trabajo con la IA](#0-el-arnés-cómo-trabajo-con-la-ia)
1. [Descripción general del producto](#1-descripción-general-del-producto)
2. [Arquitectura del sistema](#2-arquitectura-del-sistema)
3. [Modelo de datos](#3-modelo-de-datos)
4. [Especificación de la API](#4-especificación-de-la-api)
5. [Historias de usuario](#5-historias-de-usuario)
6. [Tickets de trabajo](#6-tickets-de-trabajo)
7. [Pull requests](#7-pull-requests)

- [Criterio humano](#criterio-humano)

---

## 0. El arnés: cómo trabajo con la IA

### 0.1. Por qué un arnés

Antes del arnés repetía prompts más o menos largos en cada proyecto en el que quería
hacer lo mismo: un borrador de alcance, un PRD, unas épicas. El arnés convierte esos
prompts en skills reutilizables, agrupadas en plugins, y aporta tres cosas:

- **Conocimiento que yo no podría aportar a mano cada vez.** Las skills, sus guías y sus
  plantillas guardan cómo comprobar que lo generado es correcto: que un JTBD, el
  usuario objetivo o la propuesta de valor están bien planteados, que un requisito es
  funcional o no funcional, que el PRD no se mete en decisiones técnicas, que el
  glosario solo contiene lo que debe, que una historia de usuario tiene el tamaño
  adecuado. Son comprobaciones que un experto en producto domina y yo no. El arnés las
  sistematiza y le da al agente una batería de preguntas de examen a las que someter
  lo que él mismo ha producido.
- **Una salida homogénea sin tener que pedirla.** Cada artefacto tiene la misma forma
  en cualquier proyecto, sin importar quién escriba el prompt ni cómo lo escriba. Así
  me familiarizo con ella, reviso más rápido y me muevo entre artefactos como en casa.
  En un equipo de desarrollo, esto es todavía más importante.
- **Guías que acotan al agente.** Cada skill dice qué hace, qué no hace, qué pregunta y
  cuándo para a esperar mi aprobación, para que no se desvíe de lo que quiero.

En ContractMaker, el resultado fue algo muy útil enseguida: tuve que iterar poco, lo
generado estuvo muy alineado con lo que quería y las preguntas del agente iban bien
encaminadas desde el principio. Por eso muchos de mis prompts son respuestas cortas
(«apruebo las tres, opción a»): la skill ya plantea las preguntas en un formato fijo.

### 0.2. Cómo nació y dónde vive

El arnés nació de mis notas de teoría y de mis recetas de prompts, que escribí durante
el máster y fui ampliando discutiéndolas con Claude. En una sesión aparte (prompts A1 a
A34 del [registro completo](docs/prompts.md#creación-del-arnés)) las convertí en
skills, las probé en otro proyecto y las corregí con lo que fallaba. Por ejemplo, la
skill `write-prd` se corrigió a raíz de un hallazgo real de este PRD (A24–A28).

Los plugins viven en mi directorio personal (`~/.claude/skills/`) porque están pensados
para cualquier proyecto de software, sea cual sea su dominio, y así se aplican sin
tener que acordarme de instalarlos. La copia de consulta está en
[`harness/`](harness/README.md). Sé que tenerlos en el proyecto ayuda a que se
versionen y a que todo el equipo use los mismos; es algo que tengo pendiente de
pensar, quizá con una fuente central desde la que un comando los instale en cada
proyecto, como hace OpenSpec.

Además de los plugins, el arnés de ContractMaker tiene piezas propias del proyecto:
`CLAUDE.md` (convenciones, flujo de ramas y commits, reglas de documentación), OpenSpec
2.3 con sus skills instaladas en el repositorio, la revisión adversarial del código (la
skill `adversarial-review` y el subagente `code-reviewer`, que corre siempre en Opus), la
skill `spec-deltas`, que presenta qué cambian las specs de un cambio, y la
[guía de interfaz](docs/interfaz.md), que el agente sigue al escribir la interfaz.

### 0.3. El recorrido

```mermaid
flowchart TD
  idea["Idea difusa (+ visión opcional)"] --> scope["/product-definition:draft-scope"]
  scope --> prd["/product-definition:write-prd"]
  prd <--> rprd["/product-definition:review-prd<br/><i>subagente prd-reviewer</i>"]
  prd --> map["/arch-decisions:map-decisions"]
  map --> dec["/arch-decisions:make-decision"]
  dec <--> rdec["/arch-decisions:review-decisions<br/><i>subagente decisions-reviewer</i>"]
  dec --> epics["/product-backlog:draft-epics"]
  epics --> stories["/product-backlog:draft-stories"]
  stories --> ca["/product-backlog:write-acceptance-criteria"]
  ca --> tickets["/product-backlog:draft-tickets"]
  dod["/product-backlog:define-done<br/><i>una vez, tras la iteración 0</i>"] --> tickets
  tickets --> os["OpenSpec: propose<br/><i>un cambio por historia</i>"]
  os --> sd["/spec-deltas<br/><i>qué cambian las specs</i>"]
  sd --> tk["Por ticket: apply → verify"]
  tk --> adv["/adversarial-review<br/><i>subagente code-reviewer + mutation testing</i>"]
  adv -->|siguiente ticket| tk
  adv --> arch["Pull request de la historia<br/><i>el último ticket archiva el cambio</i>"]
  upd["/openspec-update-change<br/><i>si cambia lo que debe hacer</i>"] -.- os

  glo["/product-definition:update-glossary<br/><i>transversal</i>"]
  glo -.- prd
  glo -.- dec
  glo -.- ca
```

`update-glossary` es transversal: se usa al terminar el PRD y cada vez que aparece o
cambia un término, en cualquier punto del recorrido.

Desde E1-H2, cada historia va en una rama y un pull request. El agente encadena, por
ticket, la aplicación, la verificación y la revisión adversarial sin pedir permiso. Para
una sola vez, para que yo decida los hallazgos de la revisión, y después hace el push.
Salió de revisar los parones de E1-1 (Prompts 558, 559 y 561).

### 0.4. Las piezas

| Pieza | Qué recibe | Qué produce | Formato | Resultado en este repo |
|---|---|---|---|---|
| `draft-scope` | Idea difusa | Borrador de alcance: qué entra y qué no en el MVP | [plantilla](harness/product-definition/skills/draft-scope/template.md) | [draft-scope.md](docs/prd/draft-scope.md) |
| `write-prd` | Borrador de alcance | PRD sección a sección, con guías por sección | [plantilla](harness/product-definition/skills/write-prd/template.md) y [guías](harness/product-definition/skills/write-prd/guides/) | [prd.md](docs/prd/prd.md) |
| `review-prd` + `prd-reviewer` | PRD | Hallazgos H-n, filtrados conmigo | — | [hallazgos-prd.md](docs/prd/hallazgos-prd.md) |
| `update-glossary` | PRD y documentos | Glosario y su traducción en código | [plantilla](harness/product-definition/skills/update-glossary/template.md) | [glossary.md](docs/glossary.md) |
| `map-decisions` | PRD | Factores y mapa de decisiones | [plantilla](harness/arch-decisions/skills/map-decisions/decisions-template.md) | [decisions.md](docs/architecture/decisions.md) |
| `make-decision` | Una decisión del mapa | ADR y diagrama C4 | [ADR](harness/arch-decisions/skills/make-decision/adr-template.md), [C4](harness/arch-decisions/skills/make-decision/c4-template.md) | [adr/](docs/architecture/adr/), [c4.md](docs/architecture/c4.md) |
| `review-decisions` + `decisions-reviewer` | Mapa y ADR | Hallazgos | — | [hallazgos-decisiones.md](docs/architecture/hallazgos-decisiones.md) |
| `draft-epics` | PRD | Épicas y orden de entrega | [plantilla](harness/product-backlog/skills/draft-epics/template.md) | [backlog/](docs/backlog/README.md) |
| `draft-stories` | Una épica | Historias de la épica | [plantilla](harness/product-backlog/skills/draft-stories/story-template.md) | [E1](docs/backlog/E1-crear-encargo/README.md) |
| `write-acceptance-criteria` | Una historia | Criterios DADO/CUANDO/ENTONCES | [plantilla](harness/product-backlog/skills/write-acceptance-criteria/criteria-template.md) | [E1-1](docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md) |
| `define-done` | Lo que el proyecto ya obliga (CI, revisión, reglas escritas) | Definición de terminado: condiciones por proyecto, naturaleza y capa, y tests que las garantizan | [plantilla](harness/product-backlog/skills/define-done/dod-template.md) | [definition-of-done.md](docs/definition-of-done.md) |
| `draft-tickets` | Una historia con sus criterios | Tickets con naturaleza, capas, talla, riesgo, cobertura, dependencias y orden | [plantilla](harness/product-backlog/skills/draft-tickets/tickets-template.md) | [tickets de E3-H1](docs/backlog/E3-generar-contrato-pdf/E3-H1-generar-el-contrato-de-un-encargo.md#tickets) |
| OpenSpec | Una historia con sus tickets (en I0 e I1, un ticket) | Propuesta, diseño, specs y tareas; código | [config.yaml](openspec/config.yaml) | [cambios archivados](openspec/changes/archive/) |
| `spec-deltas` | Un cambio de OpenSpec | Qué cambian sus specs respecto a las consolidadas, requisito a requisito | [skill](.claude/skills/spec-deltas/SKILL.md) | se presenta en la conversación tras cada propuesta |
| `adversarial-review` + `code-reviewer` | Rama del cambio | Informe con veredicto y mutation testing | [skill](.claude/skills/adversarial-review/SKILL.md) | [informe de I0-T2](openspec/changes/archive/2026-12-11-i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md), [informes de E3-H1](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/) |

### 0.5. Principios comunes

- **El revisor no es el autor.** Las revisiones adversariales las hace un subagente con
  el contexto limpio, cuyo objetivo es demostrar que lo revisado está mal.
- **Los hallazgos se guardan y se tratan de uno en uno.** Quedan en un fichero con un
  id estable (H-n, AR-n), y cada uno se resuelve con una recomendación y mi decisión.
- **Nada se escribe sin aprobación.** El agente propone el texto y yo lo apruebo antes
  de que entre en un documento.
- **Ids estables y fuentes con jerarquía.** El PRD manda sobre lo que hace el producto
  y el glosario sobre lo que significa cada término; los ADR aceptados no se editan,
  se reemplazan.
- **Plan con un modelo razonador, aplicación con uno menor.** El cambio de OpenSpec es
  un plan escrito. Antes de aplicarlo compruebo que no queda nada solo en la
  conversación (Prompt 265), y así lo puede aplicar otra sesión con Sonnet (Prompt 268).
  Desde E1-H2 es la forma de trabajar: Opus propone el cambio y resuelve las dudas, y
  cada ticket se implementa en una sesión nueva de Sonnet (Prompt 568). La revisión
  adversarial corre siempre en Opus, sea cual sea el modelo de la sesión.
- **Trabajo en paralelo.** Mientras una sesión implementa una historia, otras sacan los
  tickets o preparan la propuesta de las siguientes, cada una en su *worktree* y su rama
  (Prompts 787 y 797). Cada *worktree* tiene sus propias imágenes de Docker, para que
  varios puedan pasar los tests a la vez (Prompts 1054–1058).

### 0.6. La IA en el ciclo de vida

| Fase | Qué hace la IA | Dónde verlo |
|---|---|---|
| Análisis | Borrador de alcance, PRD y sus revisiones adversariales, glosario, épicas, historias y criterios de aceptación | §1, §5 |
| Diseño | Mapa de decisiones y ADR con revisión adversarial, diagrama C4, modelo de datos, definición de terminado y tickets | §2, §3, §4, §6 |
| Implementación | OpenSpec: un cambio por historia, escrito como plan (propuesta, diseño, specs y tareas). El agente lo aplica ticket a ticket, con un commit por tarea, y encadena la verificación y la revisión adversarial | §2.3, §6, §7 |
| Pruebas | Tests escritos con el código en cada tarea, verificación del cambio contra sus specs, revisión adversarial con *mutation testing*, una capa pequeña con navegador real (ADR-0021) y un test de recorrido por épica (N-FUN-3) | §2.6 |
| Despliegue | El script de arranque, la imagen Docker y la integración continua: decididos en ADR y escritos por el agente; la CI ejecuta el mismo `tests.sh` que en local | §2.4 |
| Mantenimiento | Los hallazgos aplazados vuelven al backlog o al ticket siguiente (AR-5 de I0 → E1-1.3; AR-3 de E3-H1.T4 → T5); los ADR se reemplazan en lugar de editarse (ADR-0005 → 0006 → 0014 → 0016); las correcciones sueltas van en ramas `fix/` (PR #35, #40 y #52), y la refactorización de `ContractNumber` (PR #33) siguió la condición de refactorización del DoD | §2.1, §6 |

### 0.7. Herramientas, modelos y prompts clave

| Para qué | Herramienta | Modelo |
|---|---|---|
| Producto, arquitectura, planes de OpenSpec, revisiones y documentación | Claude Code (CLI), con el arnés de skills | Claude Opus 5.5 y, desde el 22/12, Opus 5.6, con esfuerzo `medium` (470 de los 571 prompts del registro): un modelo razonador para escribir, planificar y revisar |
| Implementar los cambios de OpenSpec, ticket a ticket | Claude Code con las skills de OpenSpec | Claude Sonnet 5.5, con esfuerzo `high`, y Sonnet 5.6, con `medium` (101 prompts): el plan ya está escrito. Lo probé en I0-T2 (P268–P274) y desde E1-H2 es lo habitual |
| Revisiones adversariales | Subagentes `prd-reviewer`, `decisions-reviewer` y `code-reviewer` | Con el contexto limpio. `code-reviewer`, siempre en Opus; los otros dos, con el de la sesión |
| Plan y seguimiento de cada cambio | OpenSpec 2.3 (CLI y skills) | — |
| Integración continua y pull requests | GitHub, GitHub Actions y `gh` | — |
| Tests con navegador real | Playwright con Chromium, en Docker | — |
| Sesiones en paralelo | `git worktree` | — |
| Diagramas | Mermaid, validados con mermaid-cli | — |
| Editor | VS Code con Pylance y Ruff | — |

**Prompts clave.** De todos los prompts, estos cuatro flujos son el núcleo del método:

1. **Del borrador al PRD revisado:** `draft-scope` → `write-prd` → revisión adversarial y
   hallazgos de uno en uno ([§1](#1-descripción-general-del-producto)).
2. **Decisiones de arquitectura:** `map-decisions` saca del PRD los factores y el mapa de
   decisiones → `make-decision` por cada decisión, con su ADR → revisión adversarial del
   conjunto ([§2](#2-arquitectura-del-sistema)).
3. **Del backlog al código:** épicas → historias → criterios → tickets → un cambio de
   OpenSpec por historia; por ticket, apply → verify → revisión adversarial, encadenados
   ([§5](#5-historias-de-usuario), [§6](#6-tickets-de-trabajo)).
4. **Revisión adversarial del código con *mutation testing*** al terminar cada ticket,
   antes de su push ([§7](#7-pull-requests)).

---

## 1. Descripción general del producto

**Prompt 1:** **de la idea al borrador de alcance** (skill `draft-scope`,
[P4](docs/prompts.md#prompt-4)–[P10](docs/prompts.md#prompt-10))

Lancé `/product-definition:draft-scope` y le describí lo que quería
([P5](docs/prompts.md#prompt-5)):

> Quiero que ContractMaker me permita registrar los datos del cliente, estimar los
> trabajos a realizar, las horas que me llevarán, crear el presupuesto y el contrato de
> forma profesional, en un flujo unificado de trabajo, de forma mucho más bonita, limpia
> y simple, que me ahorre tiempo y sin tener que andar enredando con documentos de
> texto, copiando trozos de un sitio a otro; y sin necesitar un documento adicional de
> instrucciones con el paso a paso del proceso.

La skill me propuso recortes en tandas, y yo los acepté o los corregí en respuestas
cortas ([P6](docs/prompts.md#prompt-6)–[P9](docs/prompts.md#prompt-9)): estimar solo
por horas y órdenes, catálogos fijos en ficheros, y el PDF sale firmado con una imagen
de mi firma.

- Plantilla: [draft-scope/template.md](harness/product-definition/skills/draft-scope/template.md)
- Resultado: [draft-scope.md](docs/prd/draft-scope.md)

**Prompt 2:** **el PRD y la línea base** (skill `write-prd`,
[P17](docs/prompts.md#prompt-17)–[P19](docs/prompts.md#prompt-19))

`/product-definition:write-prd` escribe el PRD sección a sección y, en cada una, me hace
como mucho tres preguntas. En la del problema me preguntó cuánto tardaba en preparar
una oferta, por qué ahora y si había mirado herramientas existentes. Respondí
([P18](docs/prompts.md#prompt-18)):

> Sin contar la estimación, solo en el flujo, solucionar errores de la combinación de
> correspondencia, copiar, pegar... tardaba fácilmente 30-45 minutos; sin la estimación.

Ese «30-45 minutos» era una estimación de memoria. Más tarde lo cronometré con el
proceso actual: 53 minutos sin poner órdenes y 62 en total. Esa medición es la línea
base de la métrica M-1 ([P114](docs/prompts.md#prompt-114)–[P122](docs/prompts.md#prompt-122)).

- Plantilla y guías: [write-prd](harness/product-definition/skills/write-prd/)
- Resultado: [prd.md](docs/prd/prd.md) y [mediciones-metricas.md](docs/prd/mediciones-metricas.md)

**Prompt 3:** **revisión adversarial del PRD** (skill `review-prd` + agente `prd-reviewer`,
[P55](docs/prompts.md#prompt-55))

> /product-definition:review-prd

El agente revisor no ve la conversación: solo lee el PRD e intenta demostrar que no
sirve como contrato del producto. La primera revisión encontró 11 hallazgos (H-8 a
H-18). Les añadí uno mío (H-19) y los resolví uno a uno.

Hubo cuatro revisiones adversariales más. La última, el 21/12/2026, se hizo al terminar
las historias de E2 ([P757](docs/prompts.md#prompt-757)) y dio siete hallazgos, de H-58
a H-64. Uno, H-58, no procedía: el revisor leía «editar cláusulas» del no-alcance como
algo que M-2 no podría detectar. Lo descarté y dejé la fila del no-alcance más precisa,
«desde la herramienta» ([P760](docs/prompts.md#prompt-760)–[P761](docs/prompts.md#prompt-761)).
Dos se quedaron abiertos.

El PRD siguió creciendo con el backlog: al sacar las historias de E2 a E5 y escribir sus
criterios salieron reglas que el PRD no fijaba o que contradecía (H-55 a H-57 y H-65 a
H-73). Cada una volvió al PRD con
`write-prd` ([P740](docs/prompts.md#prompt-740), [P895](docs/prompts.md#prompt-895),
[P929](docs/prompts.md#prompt-929), [P1016](docs/prompts.md#prompt-1016),
[P1031](docs/prompts.md#prompt-1031)).

- Resultado: [hallazgos-prd.md](docs/prd/hallazgos-prd.md)

---

## 2. Arquitectura del Sistema

### **2.1. Diagrama de arquitectura:**

**Prompt 1:** **el mapa de decisiones** (skill `map-decisions`,
[P140](docs/prompts.md#prompt-140)–[P141](docs/prompts.md#prompt-141))

`/arch-decisions:map-decisions` sacó del PRD los factores que condicionan la
arquitectura y las decisiones que había que tomar, ordenadas por dependencia. Antes me
preguntó tres cosas: cómo me imaginaba usando la aplicación (detectó que el PRD no
decía qué tipo de aplicación era), qué lenguajes domino y si el MVP es para tirar o la
semilla de algo real. Respondí ([P141](docs/prompts.md#prompt-141)):

> 1: Me da igual, no tengo una preferencia sólida.
> 2: C++ con Qt y Qml, también python. Últimamente he estado maś con python. He hecho
> algunas cosas con streamlit y quizá podría ser buena opción. He oido hablar de
> nicegui, que es mejor que streamlit. Qué opinas?
> 3: me gustaría que fuera la semilla de un producto real

El mapa siguió vivo durante la implementación: le salieron D-13 a D-18, cada una con su
ADR (del 0017 al 0022), cuando una historia fijaba una regla que seguirían las siguientes.

- Plantilla: [decisions-template.md](harness/arch-decisions/skills/map-decisions/decisions-template.md)
- Resultado: [decisions.md](docs/architecture/decisions.md)

**Prompt 2:** **web local frente a ventana propia** (skill `make-decision`, D-2,
[P145](docs/prompts.md#prompt-145)–[P146](docs/prompts.md#prompt-146))

`make-decision` comparó las opciones frente a los factores, con el mejor argumento para
la opción no recomendada y con lo que haría cambiar la decisión. Recomendó la web local
porque, con Docker, la ventana propia obliga a conectar el contenedor con el escritorio
de cada evaluador. Coincidí, por mi experiencia ([P146](docs/prompts.md#prompt-146)):

> siempre he pensado que es mejor la web local porque me quito todo lo relacionado con
> levantar la ventana, opciones gráficas, que la gente que lo usa necesite tener x
> librerías gráficas para que pueda ver la ventana, errores de linkado dinámico
> derivados de que yo tenga el sdk en mi pc... Prefiero la web local también

- Resultado: [ADR-0002](docs/architecture/adr/0002-web-local.md)

**Prompt 3:** **un solo proceso con capas separadas** (skill `make-decision`, D-3,
[P148](docs/prompts.md#prompt-148)–[P149](docs/prompts.md#prompt-149))

La skill recomendó un solo proceso, con la interfaz dirigida desde el servidor y el
dominio aislado. Acepté y añadí lo que había aprendido con Streamlit
([P149](docs/prompts.md#prompt-149), recortado):

> estoy de acuerdo con A, pero quiero hacer algunos comentarios por si aplican: Quiero
> intentar aplicar una buena separación de responsabilidades en el código. […] Sobre la
> vista, mi experiencia anterior con streamlit me llevó a cosas que no quiero repetir,
> como scripts que codificaban pantallas enteras, difíciles de mantener y de reutilizar;
> ahora sé que mucho de ese código podría haberlo hecho dividiendo en clases que
> correspondan a componentes gráficos aislados […]

Eso entró en el ADR como un factor nuevo (F-16) y como condición para elegir el
framework (D-4). Los diagramas C4 de contexto y de contenedores salen de la plantilla
de `make-decision`, y cada pieza cita el ADR que la decide.

- Plantilla: [adr-template.md](harness/arch-decisions/skills/make-decision/adr-template.md), [c4-template.md](harness/arch-decisions/skills/make-decision/c4-template.md)
- Resultado: [ADR-0003](docs/architecture/adr/0003-proceso-unico-capas.md), [c4.md](docs/architecture/c4.md)

### **2.2. Descripción de componentes principales:**

**Prompt 1:** **el framework y su prueba de concepto** (skill `make-decision`, D-4,
[P151](docs/prompts.md#prompt-151)–[P154](docs/prompts.md#prompt-154))

`make-decision` recomendó NiceGUI frente a Streamlit, porque cumple las condiciones que
había dejado D-3: dirigir la interfaz desde el servidor, actualizar solo lo que cambia
y construir la interfaz con clases de componentes. Acepté
([P152](docs/prompts.md#prompt-152)):

> estoy de acuerdo. nicegui tiene buena pinta.

La skill pide una prueba de concepto cuando una decisión depende de algo que no está
verificado. La construyó en la rama `poc/d4-nicegui`, que no se fusiona, y yo la probé a
mano ([P154](docs/prompts.md#prompt-154)):

> al cambiar las horas y pulsar tab, se actualizó la zona de arriba de forma
> instantánea. Al forzar el cierre con kill y volver a arrancar, los cambios estaban
> aplicados. Incluso los de sin salir del campo, porque pulsar en la ventana de terminal
> ya transfiere la info. 28 tests pasados y sí que me vale el estilo de test_interfaz.py.
> El tiempo en generar el pdf fue de apenas 4 décimas. Las variantes tenían buena pinta.
> El estilo de las clases de ui_components y vista me vale.

- Resultado: [ADR-0004](docs/architecture/adr/0004-python-nicegui.md)

**Prompt 2:** **SQLite detrás de un repositorio** (skill `make-decision`, D-5,
[P157](docs/prompts.md#prompt-157)–[P158](docs/prompts.md#prompt-158))

En D-3 yo había preguntado por un ORM. La skill recomendó `sqlite3` detrás de un
repositorio, y antes de aceptar le pedí que me lo explicara
([P158](docs/prompts.md#prompt-158)):

> explícame lo del sqlite+repositorio. Te refieres al patrón repositorio para el manejo
> de base de datos?

Después, esta decisión se rehízo tres veces sin editar el ADR aceptado: cada cambio es
un ADR nuevo que reemplaza al anterior. Las dos primeras, por las revisiones adversariales
de la arquitectura del 28/11
([ADR-0006](docs/architecture/adr/0006-sqlite-instancia-unica-esquema-versionado.md)) y
del 07/12 ([ADR-0014](docs/architecture/adr/0014-sqlite-repositorio-totales-en-el-dominio.md)).
La tercera, por un hallazgo de la revisión del código de I0-T2 sobre los apagones
([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).

Al implementar, la persistencia sumó tres ADR que la completan sin reemplazarla: un fallo
al guardar llega a la interfaz como un error del dominio
([ADR-0018](docs/architecture/adr/0018-fallo-al-guardar-error-del-dominio.md),
[P626](docs/prompts.md#prompt-626)), las fechas se guardan como texto ISO
([ADR-0019](docs/architecture/adr/0019-fechas-como-texto-iso.md)) y SQLite comprueba las
claves foráneas ([ADR-0022](docs/architecture/adr/0022-claves-foraneas-comprobadas.md),
[P782](docs/prompts.md#prompt-782)–[P784](docs/prompts.md#prompt-784)).

- Resultado: [ADR-0005](docs/architecture/adr/0005-sqlite-repositorio.md) → ADR-0006 → ADR-0014 → ADR-0016

**Prompt 3:** **el contrato en PDF** (skill `make-decision`, D-11,
[P877](docs/prompts.md#prompt-877)–[P879](docs/prompts.md#prompt-879))

D-11 era la última decisión pendiente del mapa, y la tomé justo antes de E3
([P877](docs/prompts.md#prompt-877), recortado):

> esta épica trata de generar el PDF y hay decisiones técnicas que tomar en este sentido
> […] En una sesión pasada, antes de empezar con el proyecto, me recomendaste jinja2 +
> weasyprint. Quizá ahora tengas otras recomendaciones, esto no pretende cerrar la puerta
> a la discusión.

La skill probó tres opciones: Jinja2 con WeasyPrint, Typst y Chromium. Recomendó
WeasyPrint por tres motivos. Jinja2 ya venía con NiceGUI. El texto del contrato se
comprueba sobre el HTML, sin abrir el PDF. Y en la prueba no partió el presupuesto ni
dejó títulos sueltos, en 0,22 s. También fijó el orden al generar: primero el PDF en el
directorio de salida y al final el bloqueo en la base de datos, para que un encargo con
el contrato generado tenga siempre su PDF completo. No quise ver antes la misma página en
Typst ([P879](docs/prompts.md#prompt-879)):

> no hace falta probar, me fío. Adelante con la decisión con weasyprint y jinja2

- Resultado: [ADR-0023](docs/architecture/adr/0023-pdf-con-jinja2-y-weasyprint.md)

### **2.3. Descripción de alto nivel del proyecto y estructura de ficheros**

**Prompt 1:** **del backlog al código** ([P204](docs/prompts.md#prompt-204)–[P205](docs/prompts.md#prompt-205))

Antes de escribir código pregunté cómo encajaba la iteración 0 en mi flujo
([P205](docs/prompts.md#prompt-205)):

> mi flujo de trabajo para algún momento del futuro iba a ser utilizar las épicas (de
> momento solo con E1) para extraer a partir de la épica las historias de usuario,
> convertir las historias en tickets y ya pasar a implementar con openspec. Esto de la
> iteración 0 encaja en este flujo de trabajo? me queda claro que no sería una épica
> normal.

De ahí salió I0 como habilitador: no tiene historias, se divide directamente en
tickets, y cada ticket es un cambio de OpenSpec.

- Resultado: [backlog/README.md](docs/backlog/README.md), [I0](docs/backlog/I0-esqueleto-andante/README.md)

**Prompt 2:** **el esqueleto** (skill `openspec-apply-change`, I0-T1,
[P235](docs/prompts.md#prompt-235)–[P242](docs/prompts.md#prompt-242))

El esqueleto crea la estructura que fija ADR-0003: `contractmaker/ui`, `domain`,
`persistence` y `configuration`, con los tests en `tests/domain`, `tests/integration`
y `tests/ui`. Mientras se definía el cambio, ajusté el estilo de código
([P235](docs/prompts.md#prompt-235)):

> sobre el estilo de código, quisiera permitir lineas de hasta 120 caracteres

Ese estilo quedó en `CLAUDE.md`, que es lo que lee el agente en cada sesión. Las
historias añadieron después `contractmaker/contract_pdf/` y `open_jobs.py`, y I1 la
carpeta `tests/browser/`.

- Resultado: [cambio I0-T1](openspec/changes/archive/2026-12-08-i0-t1-skeleton/), [CLAUDE.md](CLAUDE.md)

### **2.4. Infraestructura y despliegue**

**Prompt 1:** **el arranque** (skill `make-decision`, D-6, [P182](docs/prompts.md#prompt-182))

> /arch-decisions:make-decision D-6

La herramienta se arranca con un único script, que funciona con el Docker de cualquier
distribución y concentra todo lo que el contenedor toma del equipo: los directorios de
datos, de salida y de configuración, y el usuario. La zona horaria va fija en la imagen,
la de España. Más tarde, un
hallazgo de la revisión de la arquitectura añadió el aviso si los datos están en un
directorio de red.

- Resultado: [ADR-0008](docs/architecture/adr/0008-script-de-arranque.md) → [ADR-0015](docs/architecture/adr/0015-script-de-arranque-aviso-directorio-de-red.md), [start.sh](start.sh)

**Prompt 2:** **GitHub e integración continua** (skill `make-decision`, D-12,
[P193](docs/prompts.md#prompt-193)–[P194](docs/prompts.md#prompt-194))

> el proyecto estará en github seguro; pronto lo crearé. Será público por el tema de la
> revisión para el máster. me vale la cobertura como informe sin umbral. También me vale
> github actions. Explícame un poco qué es eso de ruff

La integración continua ejecuta el mismo `tests.sh` que en local, así que su
mantenimiento es casi nulo. Desde I1 tiene un segundo trabajo, `browser`, con
`tests-browser.sh` (ADR-0021). Pregunté qué cambiaba si lo exigía para fusionar
([P718](docs/prompts.md#prompt-718)), y desde el 21/12/2026 las reglas de `main` exigen
los dos ([P720](docs/prompts.md#prompt-720)).

- Resultado: [ADR-0011](docs/architecture/adr/0011-integracion-continua-github-actions.md), [ADR-0021](docs/architecture/adr/0021-tests-con-navegador-real.md)

### **2.5. Seguridad**

**Prompt 1:** **relajar el requisito** ([P166](docs/prompts.md#prompt-166)–[P168](docs/prompts.md#prompt-168))

La primera versión de RNF-8 exigía que nadie pudiera abrir la herramienta desde otro
equipo de la red. Eso obligaba a imponer Docker 28.0.0 o posterior. Cuando lo vi,
cambié el requisito ([P167](docs/prompts.md#prompt-167)):

> estoy pensando en relajar el requisito para no necesitar tanta complicación. Si en
> algún momento dije que no quiero que nadie más pudiera acceder, me refería a que no
> quería una web pública. Y en cuanto a restringir el acceso desde equipos de la misma
> red, es algo que se puede hacer mediante un firewall, por ejemplo. Qué opinas?

- Resultado: RNF-8 «Sin acceso desde internet», en el [PRD](docs/prd/prd.md)

**Prompt 2:** **la decisión** (skill `make-decision`, D-7,
[P179](docs/prompts.md#prompt-179)–[P180](docs/prompts.md#prompt-180))

> no entiendo bien las diferencias entre B y lo que propusiste al principio antes de
> relajar el requisito. Lo que yo quiero evitar es todo aquel circo de tener que forzar
> una versión de docker, de sugerir instalar la versión oficial y desinstalar la de la
> distro de linux etc etc

La decisión: el puerto se publica solo en `127.0.0.1` y la aplicación rechaza las
peticiones con otra cabecera `Host`. No impone ninguna versión de Docker. Una revisión
posterior añadió que los tests de interfaz pasan por ese filtro.

- Resultado: [ADR-0007](docs/architecture/adr/0007-sin-acceso-desde-internet.md) → [ADR-0013](docs/architecture/adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md)

Además, `CLAUDE.md` prohíbe que entren en el repositorio la firma, el IBAN o el email
reales del diseñador: solo se publican los de ejemplo.

### **2.6. Tests**

**Prompt 1:** **la estrategia** (skill `make-decision`, D-10,
[P190](docs/prompts.md#prompt-190)–[P191](docs/prompts.md#prompt-191))

> me vale la A; me vale con anotar las mediciones manuales como comentas; me vale con
> citar el RF en el nombre o docstring del test.

Tests en tres niveles con pytest, sin navegador: dominio, integración e interfaz. Cada
test cita el RF o el RNF que prueba.

La estrategia cambió dos veces durante E1. Pregunté cómo elegía el agente los tests y
sus valores ([P676](docs/prompts.md#prompt-676)), y salió ADR-0020: cada criterio se
prueba donde se observa, y una regla con límites baja además a `tests/domain`, con el
último valor a cada lado del límite. Después, la revisión de E1-H4.T5 encontró un fallo
que la fixture `User` no podía ver, y reabrí lo que ADR-0010 había descartado
([P706](docs/prompts.md#prompt-706)):

> explícame acerca de la idoneidad de tener tests que usen la app como un humano, e2e.
> Sé que en un ADR los tenemos descartados, pero me gustaría evaluar eso ahora para ver
> si tiene sentido replantear algo de todo esto. No sé si playwright pintaría algo aquí

ADR-0021 añadió una capa pequeña con Playwright, aparte de `tests.sh`. Entra solo lo que
`User` no puede observar: los clics y el teclado reales, la pantalla de 1366×768, el
navegador en inglés y los errores de la consola.

- Resultado: [ADR-0010](docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md), [ADR-0020](docs/architecture/adr/0020-nivel-y-valores-de-los-tests.md), [ADR-0021](docs/architecture/adr/0021-tests-con-navegador-real.md)

**Prompt 2:** **revisión adversarial del código** (skill `adversarial-review` + agente
`code-reviewer`, I0-T2, [P273](docs/prompts.md#prompt-273)–[P274](docs/prompts.md#prompt-274))

> /adversarial-review

> sí, guarda el informe con todo lo que se necesite para tratar cada hallazgo uno a uno
> desde una sesión nueva con modelo opus

El revisor no ve la conversación: lee el cambio de OpenSpec y el diff, y hace
*mutation testing*. Mete fallos a propósito en el código y comprueba si los tests los
detectan. Veredicto: PASS WITH GAPS, con 5 hallazgos Major, 2 Minor y una pregunta.
Sobrevivieron 5 de los 9 mutantes ejecutados, dos de ellos porque `start.sh` no tenía
tests.

- Resultado: [informe](openspec/changes/archive/2026-12-11-i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md)

**Prompt 3:** **los hallazgos, uno a uno** ([P276](docs/prompts.md#prompt-276))

> Lee openspec/changes/i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md
> y trata los hallazgos uno a uno, en el orden propuesto, empezando por AR-1. En cada uno,
> comprueba la evidencia, explícamelo, propón el arreglo y espera mi decisión.

Un ejemplo de lo que salió: AR-2, «un apagón puede perder el último cambio guardado»,
terminó en un ADR nuevo, ADR-0016.

---

## 3. Modelo de Datos

Qué se guarda lo decidió D-5 (§2.2): los encargos con las copias de los textos del
catálogo y la tarifa fijada de cada orden; ni totales ni catálogos
([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
El diagrama se hizo en la Entrega 1, y cada cambio de OpenSpec lo ha completado con su
migración: en la rama de la Entrega 2, el esquema va por la versión 6, con las cinco
entidades.

**Prompt 1:** **modelo lógico y no esquema físico** ([P372](docs/prompts.md#prompt-372)–[P373](docs/prompts.md#prompt-373))

La IA me propuso un primer diagrama con nombres de tablas y columnas, tipos de SQLite y
claves compuestas, y me pidió que decidiera dos detalles. Le pregunté:

> algo que no entiendo: estos detalles de nombre de tablas y columnas no son detalles de
> implementación? este tipo de detalles no se deciden al hacer el change? es normal
> tener que decidirlo tan pronto?

Lo eran: en este proyecto el esquema real lo decide cada cambio de OpenSpec con su
migración. Lo que pide la plantilla del máster se cubre con un modelo lógico: las
entidades y sus relaciones, que salen del PRD y del glosario, con tipos lógicos,
claves y restricciones. Los dos detalles quedaron para los cambios de E2 y E3.

**Prompt 2:** **los nombres que aún no existen** ([P374](docs/prompts.md#prompt-374), [P378](docs/prompts.md#prompt-378))

El modelo usa los nombres del glosario («En código»). Cuatro no estaban en él, y
decidí dejarlos como propuesta en lugar de añadirlos al glosario antes de tiempo:

> sí, déjalos como propuesta y escríbelo en el README

Al revisar el código apareció una colisión: `RequiredDocument` ya nombra el tipo de
documentación del catálogo. Quedó anotada en el README para el cambio de E1.

Cada cambio resolvió lo suyo al escribir su `design.md`. E1-H5 llamó
`RequiredDocumentType` al tipo del catálogo y dejó `RequiredDocument` para lo que pide el
encargo ([decisión 1](openspec/changes/archive/2026-12-20-e1-h5-choose-documents/design.md)).
E2-H1 descartó la clase `JobWorkOrder`, porque duplicaba `WorkOrder` sin ninguna regla
propia, y dejó el nombre para la tabla, `job_work_orders`
([design.md](openspec/changes/archive/2026-12-21-e2-h1-estimate-default-work-orders/design.md)).
Siguen como propuesta los dos plazos a mano, que fijarán E4 y E6.

- Resultado: [README, sección 3](README.md#3-modelo-de-datos)

---

## 4. Especificación de la API

**Prompt 1:** **en lugar de endpoints, los contratos entre capas** ([P377](docs/prompts.md#prompt-377))

ContractMaker no tiene API: es una aplicación web local de un solo proceso, decidida en
D-2 y D-3 (§2.1, [P146](docs/prompts.md#prompt-146) y
[P149](docs/prompts.md#prompt-149)). La plantilla pide endpoints en OpenAPI. La IA
propuso explicar por qué no los hay y describir en su lugar los contratos entre capas:
la superficie HTTP con el filtro de `Host`, `OpenJobs` y `JobRepository`. Antes de
escribirlo, comprobó con el código el filtro y la respuesta `400`. Lo aprobé
([P377](docs/prompts.md#prompt-377)):

> sí, escribe la sección 4 y haz el commit

El enfoque se quedó y los contratos crecieron con las historias. En la Entrega 1,
`OpenJobs` tenía cuatro operaciones. Al terminar E3 tiene siete: la que avisa de que otra
pestaña ha cambiado el encargo, la que dice qué impide generar el contrato y la que lo
genera. Además, la superficie HTTP tiene la página del encargo, y hay un cuarto contrato,
`ContractStore`, para dejar el PDF en el directorio de salida. Los errores al guardar
llegan como un error del dominio
([ADR-0018](docs/architecture/adr/0018-fallo-al-guardar-error-del-dominio.md)).

- Resultado: [README, sección 4](README.md#4-especificación-de-la-api)

---

## 5. Historias de Usuario

**Prompt 1:** **las historias de E1** (skill `draft-stories`,
[P315](docs/prompts.md#prompt-315)–[P317](docs/prompts.md#prompt-317))

> explora el proyecto. Vamos a sacar las historias de usuario de la épica E1 mediante la
> skill /draft-stories

La skill comprueba que cada RF de la épica queda cubierto por alguna historia. Con RF-7
(abrir y editar un encargo) vio que ninguna épica lo cubría entero, y discutimos dónde
debía ir. Yo propuse no partir el requisito ([P316](docs/prompts.md#prompt-316),
recortado):

> […] Partir RF-7 parece demasiado papeleo porque implica editar el prd, y esta
> problemática no es acerca de definición de producto, sino acerca de la planificación
> de backlog y cómo se han dividido las responsabilidades en las épicas. Qué recomiendas?

RF-7 quedó anotado en E1 «en parte»: abrir un encargo y editar los datos que se
introducen en E1. En el mismo hilo corregí una suposición de la skill: la fecha de
comienzo no siempre se conoce al crear el encargo ([P317](docs/prompts.md#prompt-317)).

- Plantillas: [epic-stories-template.md](harness/product-backlog/skills/draft-stories/epic-stories-template.md), [story-template.md](harness/product-backlog/skills/draft-stories/story-template.md)
- Resultado: [E1](docs/backlog/E1-crear-encargo/README.md)

**Prompt 2:** **criterios de aceptación de E1-1** (skill `write-acceptance-criteria`,
[P322](docs/prompts.md#prompt-322)–[P324](docs/prompts.md#prompt-324))

> /product-backlog:write-acceptance-criteria E1-1

La skill escribe los criterios en DADO/CUANDO/ENTONCES, con datos concretos, y propone
reglas para los casos que la historia deja abiertos. Al aprobarlos vi un riesgo en un
ejemplo ([P324](docs/prompts.md#prompt-324)):

> sí, apruebo los criterios y opción (a) para las dos fechas. Para CA-7, en el ENTONCES
> pones que le corresponde 20270027 para indicar que el correlativo no se reinicia con el
> cambio de año. ¿Existe algún riesgo de que el consumidor de este CA piense que la
> coincidencia de 2027 con 0027 es porque estén relacionados? no tienen que ver entre sí
> ambos campos y ha sido solo casualidad, y ver una relación donde no la hay puede
> conducir a una implementación incorrecta o a malos tests.

CA-7 pasó a usar el 20270033, un número sin parecido con el año.

- Plantilla: [criteria-template.md](harness/product-backlog/skills/write-acceptance-criteria/criteria-template.md)
- Resultado: [E1-1](docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md)

**Prompt 3:** **un dato que no debe editarse** (skill `write-acceptance-criteria`,
[P335](docs/prompts.md#prompt-335)–[P336](docs/prompts.md#prompt-336))

> sí que me parece bien todo. En cuanto al número de contrato, no se puede cambiar de
> valor y que simultáneamente cumpla su regla de creación (año de creación concatenado
> con correlativo de cuatro cifras consecutivo al del contrato anterior en tiempo de
> creación); este campo es mejor que no sea editable.

De ahí salió el criterio CA-8, «El número de contrato no se puede cambiar».

- Resultado: [E1-H3](docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md)

El mismo flujo sirvió para las demás épicas: primero las historias, después los criterios
y, justo antes de implementar cada historia, sus tickets. Los de E2, E3, E5 y E4 están en
el [backlog](docs/backlog/README.md) ([P729](docs/prompts.md#prompt-729)–[P738](docs/prompts.md#prompt-738),
[P883](docs/prompts.md#prompt-883)–[P890](docs/prompts.md#prompt-890),
[P925](docs/prompts.md#prompt-925)–[P936](docs/prompts.md#prompt-936),
[P1012](docs/prompts.md#prompt-1012)–[P1047](docs/prompts.md#prompt-1047)). Dos casos
muestran que los criterios no se quedan cerrados:

- **Una regla que se revocó.** En los criterios de E2 decidí que las órdenes de un
  entregable se ordenaran por código ([P736](docs/prompts.md#prompt-736), H-56). E2 se
  implementó con el orden del catálogo, que es el que usa el diseñador. La contradicción
  con el PRD salió al escribir las historias de E5, y quedó el orden del catálogo (H-71).
- **Un caso que añadí yo.** Al sacar la historia de E5 pedí que corregir una oferta no
  fallara si alguien ha movido el PDF anterior del directorio de salida
  ([P926](docs/prompts.md#prompt-926)). Es uno de sus criterios.

Antes de sacar tickets después de un cambio del PRD, comprobé que las historias ya
escritas seguían valiendo ([P771](docs/prompts.md#prompt-771)).

---

## 6. Tickets de Trabajo

**Prompt 1:** **la definición de terminado** (skill `define-done`,
[P389](docs/prompts.md#prompt-389)–[P399](docs/prompts.md#prompt-399))

> ya tengo skills nuevas en el plugin de backlog para tratar con los tickets.
> Colateralmente, tengo una también para concretar el definition of done del proyecto y
> de los diferentes tipos de tickets o de sus naturalezas. […]

La skill hizo inventario de lo que el proyecto ya obliga (CI, la regla de GitHub,
revisión adversarial) y propuso capas y naturalezas. Le pedí que se adaptara al producto
([P394](docs/prompts.md#prompt-394)):

> si nos aplica mejor una distinción diferente a la propuesta por la skill por la
> naturaleza de nuestro producto, podemos cambiar esto. […] Qué propones con Cobertura?

Cobertura pasó a ser Verificación: demostrar que algo ya construido cumple un RNF, como
las mediciones de I0-T3. Cuatro condiciones que dependían de la revisión pasaron a ser
tests que bloquean la fusión ([P397](docs/prompts.md#prompt-397)).

- Plantilla: [dod-template.md](harness/product-backlog/skills/define-done/dod-template.md)
- Resultado: [definition-of-done.md](docs/definition-of-done.md)

**Prompt 2:** **los tickets de E1-1** (skill `draft-tickets`,
[P404](docs/prompts.md#prompt-404)–[P407](docs/prompts.md#prompt-407))

> /product-backlog:draft-tickets E1-1

Al repartir los criterios por capas, la skill vio que CA-9 no se podía cumplir tal y
como estaba escrito: pedía ver la fecha de comienzo en la lista, y la lista no la tiene
(RF-5). Decidí resolverlo antes de seguir
([P405](docs/prompts.md#prompt-405)):

> acepto tu recomendación y lo podemos intentar resolver ahora

Con `write-acceptance-criteria` reescribimos CA-9. La fecha se comprueba con un test,
como excepción explícita a que todo se vea en la pantalla
([P407](docs/prompts.md#prompt-407)).

- Plantilla: [tickets-template.md](harness/product-backlog/skills/draft-tickets/tickets-template.md)
- Resultado: [tickets de E1-1](docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md#tickets)

**Prompt 3:** **talla y riesgo con lo que solo sé yo** ([P410](docs/prompts.md#prompt-410))

> no tengo encargos reales en base de datos. Me gustaría usar un campo de calendario
> porque es más cómodo para el usuario, pero esto es sujeto a ver si complica demasiado
> la implementación. Sí sigo pensando en mirar lo de la guía visual antes de empezar con
> la implementación en openspec, pero después de tener algunos tickets creados y de hacer
> la entrega. Apruebo todo.

Sin datos reales, la migración de E1-1.2 se quedó en riesgo medio. El calendario quedó
como preferencia en la talla de E1-1.3, y la guía de interfaz, como dependencia de ese
ticket.

La definición de terminado siguió cambiando con la implementación. La guía de interfaz
trajo C-UI-4 y C-UI-5: los colores salen del tema, y cada componente lista sus estados. Con
una rama por historia, P-1 y P-3 pasaron a comprobarse tras el push de cada ticket y sobre
sus commits. Y después de preguntar por los tests de aceptación
([P699](docs/prompts.md#prompt-699)–[P700](docs/prompts.md#prompt-700)) añadí N-FUN-3: el
último ticket de cada épica añade un test que recorre su «Terminada cuando», de la
pantalla de inicio a lo que queda en disco
([P701](docs/prompts.md#prompt-701)–[P702](docs/prompts.md#prompt-702)).

Los tickets de las demás historias salieron igual, justo antes de implementar cada una.
Los de E3-H1, que muestra el README, en [P897](docs/prompts.md#prompt-897)–[P899](docs/prompts.md#prompt-899).
Mientras se implementaba E3-H1 seguí sacando los de E3-H2 y E3-H3, después de preguntar
si eso daba problemas ([P901](docs/prompts.md#prompt-901),
[P910](docs/prompts.md#prompt-910)–[P918](docs/prompts.md#prompt-918)).

- Resultado: [tickets de E3-H1](docs/backlog/E3-generar-contrato-pdf/E3-H1-generar-el-contrato-de-un-encargo.md#tickets)

---

## 7. Pull Requests

Cada historia es una rama que vuelve a `main` por un pull request al terminar su último
ticket, con los trabajos `checks` y `browser` en verde y sin aplastar los commits. Los
tickets de I0 e I1 y los cambios sueltos de documentación o del arnés van en su propia
rama y su propio PR. Hasta la fusión del PR #66 son 66.

**Prompt 1:** **la definición antes que el código** ([P238](docs/prompts.md#prompt-238))

> sí, archiva en esta rama antes del PR.  crees que conviene hacer un commit con toda la
> definición del cambio openspec antes de aplicarlo?

Desde entonces, la rama de cada ticket empieza con un commit que contiene el cambio de
OpenSpec completo (propuesta, diseño, specs y tareas). Después, el agente hace un commit
por cada tarea terminada, solo si `tests.sh` pasa, y el archivado del cambio va en la
misma rama, antes del PR. En I0, cada ticket era un cambio y un PR. En E1-1, el cambio ya
era de la historia, pero cada ticket seguía con su rama y su PR. Desde E1-H2 hay una rama
y un PR por historia (Prompt 3), y la propuesta del cambio, con un grupo de tareas por
ticket, va antes que el código. Así se ve en el
[PR #8 de I0-T2](https://github.com/albertojimenezramiro/contractmaker/pull/8) y en el
[PR #60 de E3-H1](https://github.com/albertojimenezramiro/contractmaker/pull/60).

**Prompt 2:** **commits atómicos** ([P271](docs/prompts.md#prompt-271))

Tras la verificación de I0-T2, pedí un commit separado para cada arreglo:

> arregla la validación de decimales con sus dos tests en un commit.
> para la sugerencia 1, quita el paréntesis, en otro commit.
> para la sugerencia 3, añade las decisiones al design, en otro commit.
>
> cuál es la divergencia en el caso límite que detectó?

- Resultado: [PR #8 de I0-T2](https://github.com/albertojimenezramiro/contractmaker/pull/8)

**Prompt 3:** **una rama y un PR por historia** ([P558](docs/prompts.md#prompt-558)–[P561](docs/prompts.md#prompt-561))

Después de E1-1 pedí repasar la estrategia ([P558](docs/prompts.md#prompt-558), recortado):

> […] creo que el hecho de tener una rama por cada ticket en lugar de tener una rama para
> toda la historia, me ha chocado un poco. […] Eso también empujaba a un PR por cada
> ticket y a una revisión adversarial por cada ticket, que también me han parecido
> demasiados […]

Me quedé con la revisión adversarial por ticket y cambié lo demás
([P561](docs/prompts.md#prompt-561)):

> prefiero ser conservador. Viendo tu opinión me quedó con la revisión adversarial por
> ticket. […] El adversarial, cómo sabría entonces qué commits tiene que mirar? con el
> cambio de las ramas, es importante que cada commit quede identificado con el ticket al
> que pertenece […]

Por eso todo commit de una rama de historia lleva el id de su ticket como ámbito
(`feat(E3-H1.T4): …`): es lo que delimita cada ticket para la revisión adversarial.

- Resultado: [CLAUDE.md, «Flujo de trabajo»](CLAUDE.md#flujo-de-trabajo), [PR #60 de E3-H1](https://github.com/albertojimenezramiro/contractmaker/pull/60)

---

## Criterio humano

Momentos en los que mi decisión cambió lo que proponía la IA:

| Momento | Qué pasó | Qué cambió |
|---|---|---|
| [P3](docs/prompts.md#prompt-3) | La IA tomó el documento de visión como un primer alcance | La visión se queda como notas sueltas, que pueden caerse |
| [P18](docs/prompts.md#prompt-18) | Di de memoria «30-45 minutos» | Lo cronometré: 53 minutos; es la línea base de M-1 (§1) |
| [H-19](docs/prd/hallazgos-prd.md) | El PRD decía en algunas partes que la estimación venía de fuera y solo se transcribía, y la revisión adversarial no lo vio | Lo añadí como hallazgo mío: la estimación se hace dentro de la herramienta; cambiaron el problema, el usuario, JTBD-1 y cómo se mide M-1 (§1) |
| [P167](docs/prompts.md#prompt-167) | El requisito de no acceso desde la red obligaba a imponer una versión de Docker | Lo relajé a «sin acceso desde internet» (§2.5) |
| [P308](docs/prompts.md#prompt-308) | La comprobación de RNF-8 necesitaba un acceso real desde fuera | La hice yo con el móvil: no carga ni con wifi ni con datos |
| [P324](docs/prompts.md#prompt-324) | Un ejemplo de un criterio sugería una relación falsa entre año y correlativo | Cambiamos el ejemplo (§5) |
| [P333](docs/prompts.md#prompt-333) | CA-5 de E1-H2 no dejaba claro si «se ve completa» era tiempo de carga o caber en una pantalla | Ahora dice «aunque haya que desplazarse» |
| [P399](docs/prompts.md#prompt-399) | La definición de terminado explicaba las marcas `[CI]`, `[revisión]`… al final, después de las condiciones que las usan | La explicación va antes, y cambié también la plantilla de la skill (§6) |
| [P556](docs/prompts.md#prompt-556)–[P557](docs/prompts.md#prompt-557) | Los ids de historias y tickets (`E1-3`, `E1-3.2`) costaba saber qué eran | Pasaron a `E1-H3` y `E1-H3.T2`, sin renombrar la historia ya terminada, E1-1, ni tocar la rama congelada de la Entrega 1 |
| [P558](docs/prompts.md#prompt-558)–[P561](docs/prompts.md#prompt-561) | Una rama, un PR y una revisión adversarial por ticket: demasiadas paradas | Una rama y un PR por historia, con la revisión adversarial todavía por ticket, y el id del ticket en cada commit para delimitarla (§7) |
| [P559](docs/prompts.md#prompt-559) | El agente paraba a preguntar en cada arreglo de la verificación y antes de cada push | Arregla lo que no es crítico y me lo cuenta después; yo sigo decidiendo los hallazgos de la revisión adversarial, y el push lo hace el agente (§0.3) |
| [P676](docs/prompts.md#prompt-676) | No había un criterio escrito de en qué nivel probar cada regla ni con qué valores | ADR-0020: cada criterio se prueba donde se observa, y una regla con límites, además en `tests/domain`, a los dos lados del límite (§2.6) |
| [P706](docs/prompts.md#prompt-706) | ADR-0010 había descartado los tests con navegador, y un fallo se escapó a la fixture `User` | Reabrí la decisión: ADR-0021, una capa pequeña con Playwright, aparte de `tests.sh` (§2.6) |
| [P760](docs/prompts.md#prompt-760)–[P761](docs/prompts.md#prompt-761) | La revisión adversarial del PRD leía «editar cláusulas» del no-alcance al pie de la letra (H-58) | Lo descarté y dejé la fila más precisa: «desde la herramienta» (§1) |
| [P926](docs/prompts.md#prompt-926) | La historia de E5 suponía que el PDF anterior sigue en el directorio de salida | Corregir una oferta no falla si alguien lo ha movido, borrado o renombrado; es un criterio de E5-H1 (§5) |
