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

## Actualizar la copia

Cada vez que cambie el original, se vuelve a copiar entero:

```bash
rsync -a --delete ~/.claude/skills/product-definition/ harness/product-definition/
```

La versión del plugin está en `product-definition/.claude-plugin/plugin.json`.
