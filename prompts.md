# Prompts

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
`CLAUDE.md` (convenciones, flujo de ramas y commits, reglas de documentación),
OpenSpec 2.3 con sus skills instaladas en el repositorio y la revisión adversarial del
código.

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
  ca --> os["OpenSpec: propose → apply → verify"]
  os --> adv["/adversarial-review<br/><i>subagente code-reviewer + mutation testing</i>"]
  adv --> arch["OpenSpec: archive → pull request"]

  glo["/product-definition:update-glossary<br/><i>transversal</i>"]
  glo -.- prd
  glo -.- dec
  glo -.- ca
```

`update-glossary` es transversal: se usa al terminar el PRD y cada vez que aparece o
cambia un término, en cualquier punto del recorrido.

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
| OpenSpec | Un ticket | Propuesta, diseño, specs y tareas; código | [config.yaml](openspec/config.yaml) | [cambios archivados](openspec/changes/archive/) |
| `adversarial-review` + `code-reviewer` | Rama del cambio | Informe con veredicto y mutation testing | [skill](.claude/skills/adversarial-review/SKILL.md) | [informe de I0-T2](openspec/changes/archive/2026-12-11-i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md) |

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
  conversación (Prompt 265), y así lo puede aplicar otra sesión, incluso con Sonnet
  (Prompt 268).
