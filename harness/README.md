# Arnés

Copia de consulta de las skills, agentes y plantillas usados con Claude Code para
desarrollar este proyecto.

**Estas copias no se cargan en Claude Code.** Las versiones activas están en mi
directorio personal y son comunes a todos mis proyectos. Lo que hay aquí sirve para
que se pueda consultar desde el repositorio. Como esta carpeta está fuera de `.claude/`,
Claude Code no la detecta y no hay duplicados.

| Carpeta | Original | Qué es |
|---|---|---|
| `product-definition/` | `~/.claude/skills/product-definition/` | Plugin para definir el producto: del borrador de alcance al PRD. |
| `product-backlog/` | `~/.claude/skills/product-backlog/` | Plugin para sacar del PRD las épicas del MVP y su orden de entrega, de cada épica sus historias de usuario y sus criterios de aceptación, la definición de terminado del proyecto y, de cada historia, sus tickets. |
| `arch-decisions/` | `~/.claude/skills/arch-decisions/` | Plugin para las decisiones de arquitectura: mapa de decisiones, ADR, diagrama C4 y revisión adversarial. |

## Actualizar la copia

Cada vez que cambie un original, se vuelve a copiar entero:

```bash
rsync -a --delete ~/.claude/skills/product-definition/ harness/product-definition/
rsync -a --delete ~/.claude/skills/product-backlog/ harness/product-backlog/
rsync -a --delete ~/.claude/skills/arch-decisions/ harness/arch-decisions/
```

La versión de cada plugin está en `<carpeta>/.claude-plugin/plugin.json`.
