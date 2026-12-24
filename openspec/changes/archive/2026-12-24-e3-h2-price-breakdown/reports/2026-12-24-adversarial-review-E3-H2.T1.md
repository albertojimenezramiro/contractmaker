# Revisión adversarial de E3-H2.T1

- **Fecha:** 24/12/2026.
- **Veredicto:** PASS.
- **Rango revisado:** `f84e28b..bef202f`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `bef202f` | En verde: 1118 tests, cobertura del 99 %, Ruff, prueba de humo y comprobaciones de la imagen |
| Sonda de maquetación con `ContractPdfRenderer.layout`: de 8 a 10 entregables, con distintas notas, plazos e importes | Con 10 entregables y algunas notas, la tabla no cabe bajo su título (AR-1). Repetida al filtrar, con el mismo resultado |
| 6 mutantes, contra los tests del contrato de los tres niveles | 3 muertos y 3 supervivientes |
| Los 3 supervivientes juntos, con Ruff y los tres niveles completos | 1118 tests en verde: confirmados |

## Hallazgos

### AR-1 (Minor, confirmado): la tabla no cabe en la página con cualquier nota de 140 caracteres

Con 10 entregables y el nombre corto más largo del ejemplo, el título queda en una página y la tabla
entera en la siguiente con palabras largas de «W» separadas por espacios, con 140 rayas «—» o puntos
suspensivos «…», o con 140 «W» y un plazo de cambios de 100 días.

**Acotado** (`07cc84c`): la spec garantiza la página única para los nombres cortos del ejemplo,
plazos de hasta dos cifras y las notas que miden los tests; `design.md` recoge el riesgo aceptado.
RNF-4 del PRD no se cambia. Con plazos de 99 días se midió que cabe de 1 a 10 entregables con las
tres clases de nota.

### AR-2 (Minor, confirmado): los tests no ven un texto de la tabla que esté fuera de sus celdas

Con un `<caption>` añadido a la tabla, todos los tests seguían en verde.

**Corregido** (`f529630`): un test comprueba que la tabla no tiene texto fuera de sus celdas. Falla
con ese mutante.

### AR-3 (Minor, confirmado): el escape del nombre corto no tenía test

`{{ line.short_name | safe }}` sobrevivía.

**Corregido** (`2a91c6e`): el test de caracteres especiales los pone también en el nombre corto y mira
el HTML, porque la lectura de las filas daba por texto una etiqueta sin escapar. Falla si se quita el
escape del nombre corto o el de la nota.

### AR-4 (Minor, confirmado): la negrita de «Total» no la comprueba ningún test

**Aceptado** por el usuario, sin test: ninguna spec la pide y se mira en la comprobación a la vista
(tarea 1.4).

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Líneas y entregables en orden inverso | sí | Muerto |
| `description` en vez de `short_name` | sí | Muerto |
| Letra de la tabla de 9 pt a 10 pt | sí | Muerto |
| `short_name` con `safe` | sí | Superviviente; muerto tras AR-3 |
| `<caption>` añadido a la tabla | sí | Superviviente; muerto tras AR-2 |
| Quitar `class="total"` | sí | Superviviente, aceptado (AR-4) |
| Intercambiar anticipo y último pago | no, razonado | Muerto |
| Quitar `white-space: nowrap` | no, razonado | Muerto, por el control del importe |
| Quitar `break-inside: avoid` | no, razonado | Muerto, por el control de la tabla que no cabe |
| Quitar la condición de la nota | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario tiene un test que comprueba su `THEN`; CA-5 usa un encargo ya guardado y un catálogo
  cambiado de verdad.
- No hay `float` ni redondeos nuevos.
- Las condiciones particulares y la tabla leen el mismo `QuoteSummary`.
- `QuoteLine` y `QuoteSummary` no llevan órdenes, horas ni tarifas.
- Hay un test de dato que falta por cada campo de `Contract`, `QuoteSummary` y `QuoteLine`.
- No hay firmas, IBAN ni emails reales en las líneas añadidas.
