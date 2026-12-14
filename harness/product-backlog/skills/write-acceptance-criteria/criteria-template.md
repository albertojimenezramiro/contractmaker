Formato literal del apartado de criterios. Las barras invertidas al final de línea son
intencionadas: fuerzan el salto de línea en Markdown.

```markdown
## Criterios de aceptación

**CA-1 — <regla>** \
**DADO** <…> \
**CUANDO** <…> \
**ENTONCES** <…> \
**Y** <…>

**CA-2 — <regla>** \
**DADO** <…> \
**CUANDO** <…> \
**ENTONCES** <…>

## Preguntas abiertas

- <pregunta, y qué criterio queda pendiente de ella>
```

Si no hay preguntas abiertas, la sección no se escribe.

Si hay reglas nuevas pendientes de incorporar al PRD, se añade esta línea al final de la
cabecera de la historia, después de «RF», terminando la línea de «RF» con ` \`:

```markdown
**Pendiente de incorporar al PRD**: <H-n, H-m>
```
