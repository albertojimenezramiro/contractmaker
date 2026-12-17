Formato literal de la sección de tickets, al final del fichero de la historia. Las barras
invertidas al final de línea son intencionadas: fuerzan el salto de línea en Markdown.

````markdown
## Tickets

### <id-historia>.T<n> - <título>

**Naturaleza:** <naturaleza> · **Capas:** <capas> \
**Entrega:** <una frase>. Cierra <CA-n, CA-m>. \
**Depende de:** <tickets o dependencias externas; «(solo impide cerrar)» donde aplique, o «—»> \
**Talla:** <talla> [PROPUESTO]. <justificación> \
**Riesgo:** <alto, medio o bajo> [PROPUESTO] \
**Nota de riesgo:** <qué puede fallar, por qué, cómo se notaría, qué hacer> [PROPUESTO] \
**Definición de terminado:** proyecto + <ids de naturaleza> + <ids de capas>
- <condición propia> *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-n | <id> | <ids, o «—»> |

### Dependencias

```mermaid
flowchart LR
  T1["<id> - <título>"] --> T2["<id> - <título>"]
  EXT1(["<dependencia externa>"]) -.-> T2
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | <id> | <motivo> | <ids, o «—»> |
````

`[PROPUESTO]` solo en los campos no aprobados; sin condiciones propias, la lista bajo
«Definición de terminado» no se escribe.

## Línea «Desviación»

Se añade a mano al cerrar un ticket, y solo si la talla resultó desviada. Va al final de la
cabecera del ticket, después de «Nota de riesgo» (terminando esa línea con ` \`):

```markdown
**Desviación:** <mayor | menor> de lo estimado: <qué factor se juzgó mal y por qué>.
```

Por ejemplo: «mayor de lo estimado: no había patrón previo para la importación (hizo falta
intervenir)». Dice en qué se equivocó la estimación, no cuánto costó.
