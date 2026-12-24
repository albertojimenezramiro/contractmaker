# E4-H2 - Enviar un contrato con las condiciones de urgencia

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-2 \
**RF**: RF-24, RF-27, RF-28

## Historia

**Como** diseñador que va a enviar la oferta de un encargo urgente, \
**quiero** que el contrato recoja las condiciones de la urgencia y su recargo, \
**para** no comprometerme a aceptar cambios ni reclamaciones que no entran en lo pactado.

## Criterios de aceptación

**El encargo de referencia** es el de E3-H1 y E3-H2, completo y marcado como urgente: el 20260031 de «Interiorismos García», con tres entregables, 5 días laborables de realización, un subtotal de 370,40 € y un total de 672,28 €.

### El contrato urgente

**CA-1 — Las condiciones particulares llevan la cláusula «Urgencias»** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares tienen, entre «Documentación requerida» y «Tarifa y forma de pago», la cláusula «Urgencias» con este texto:

> Debido al carácter de urgencia del servicio, no se aceptarán cambios ni modificaciones de ningún tipo. El cliente no tendrá derecho a realizar ninguna reclamación por el resultado. Ver cláusula de “urgencias” de las condiciones del servicio para saber más sobre las particularidades de un trabajo calificado como urgente.

**CA-2 — El contrato no da ningún plazo de cambios** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares no tienen el párrafo que empieza por «El tiempo para cambios es de», y el presupuesto no tiene la fila «Plazo de cambios» \
**Y** las dos partes siguen mostrando un plazo de realización de 5 días laborables

**CA-3 — El presupuesto muestra el recargo entre el subtotal y el IVA** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** debajo de las líneas de los entregables aparecen, en este orden, «Subtotal» con 370,40 €, «Recargo por urgencia (50 %)» con 185,20 €, «IVA (21 %)» con 116,68 € y «Total» con 672,28 €

**CA-4 — Las condiciones particulares y el presupuesto dan los mismos importes** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las dos partes muestran un total de 672,28 €, un anticipo de 336,14 € y un último pago de 336,14 €

**CA-5 — El resto del texto fijo no cambia con la urgencia** \
**DADO** el encargo de referencia y otro igual, pero no urgente \
**CUANDO** el diseñador genera los dos contratos el mismo día \
**ENTONCES** sus condiciones particulares solo se diferencian en el número de contrato, los importes, la cláusula «Urgencias» y el párrafo del plazo de cambios \
**Y** sus condiciones generales son iguales, y las dos tienen su propia cláusula «Urgencias»

**CA-6 — El contrato urgente no tiene defectos de maquetación** \
**DADO** encargos urgentes de 1 a 10 entregables, todos con notas de 140 caracteres \
**CUANDO** el diseñador genera sus contratos \
**ENTONCES** en ninguno hay texto fuera de los márgenes ni un título de cláusula solo al final de una página \
**Y** el presupuesto y el apartado «Conformidad» están cada uno entero en una sola página

### Cuando deja de ser urgente

**CA-7 — Al desmarcarlo y generar de nuevo, no queda nada de la urgencia** \
**DADO** que el diseñador ha generado el contrato del encargo de referencia, lo ha puesto en preparación y lo ha desmarcado como urgente \
**CUANDO** genera el contrato de nuevo \
**ENTONCES** las condiciones particulares del PDF no tienen la cláusula «Urgencias» y dan un plazo de cambios de 10 días laborables, y el presupuesto no tiene la línea del recargo y muestra un total de 448,18 €

## Tickets

### E4-H2.T1 - Las condiciones de urgencia en el contrato

**Naturaleza:** Funcionalidad · **Capas:** Dominio, Contrato \
**Entrega:** el contrato de un encargo urgente lleva la cláusula «Urgencias» y el recargo, sin plazo de cambios y sin defectos de maquetación; el de uno no urgente sale como hasta ahora. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7. \
**Depende de:** E4-H1.T1; E4-H1.T3 (solo impide cerrar: los criterios se comprueban marcando la urgencia en la página); E5-H1.T1 (solo impide cerrar: CA-7 pone el encargo en preparación); E3-H3.T2 (solo impide cerrar: CA-6 pide «Conformidad» entera en una página, y la firma cambia su altura) \
**Talla:** M. Siete criterios y dos capas, pero con poco código: el recargo llega calculado de E4-H1.T1, y la plantilla y las pruebas de maquetación ya existen. El coste está en los tests: el texto completo del contrato urgente y su maquetación con 1 a 10 entregables. Como E3-H2.T1 (M). Entre S y M, la mayor. Si al añadir la cláusula aparecen defectos de maquetación que obligan a rehacer estilos comunes, pasa a L y el riesgo, a alto. \
**Riesgo:** medio \
**Nota de riesgo:** una condición equivocada no da ningún error y la ve el cliente, como ya pasó con el contrato 20240024, que no era urgente y salió con la cláusula: comparar el texto completo de los dos contratos, el urgente y el no urgente. «Urgencias» sale siempre en las condiciones generales, así que un test que solo busque esa palabra pasaría aunque faltara la cláusula: hay que mirar dentro de las condiciones particulares. Lo que decide es la marca, no los valores: un encargo urgente con todas sus tarifas a 0 €/h tiene un recargo de 0,00 €, y su línea tiene que salir igual. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3 + C-CON-1, C-CON-2, C-CON-3
- La nota sobre el contrato urgente incompleto, que añade E4-H1.T3, se quita del README de E4. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E4-H2.T1 | — |
| CA-2 | E4-H2.T1 | — |
| CA-3 | E4-H2.T1 | — |
| CA-4 | E4-H2.T1 | E4-H1.T1 |
| CA-5 | E4-H2.T1 | — |
| CA-6 | E4-H2.T1 | — |
| CA-7 | E4-H2.T1 | E4-H1.T3, E5-H1.T1 |

### Dependencias

```mermaid
flowchart LR
  H1T1(["E4-H1.T1 - El encargo urgente, con su recargo y sin plazo de cambios"]) --> T1
  H1T3(["E4-H1.T3 - Marcar un encargo como urgente en su página"]) -.-> T1
  E5T1(["E5-H1.T1 - Poner en preparación un encargo con PDF generado"]) -.-> T1
  E3T2(["E3-H3.T2 - La firma en el apartado «Conformidad»"]) -.-> T1
  T1["E4-H2.T1 - Las condiciones de urgencia en el contrato"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E4-H2.T1 | Es el único; puede empezar con E4-H1.T1 hecho y se cierra con E4-H1.T3, E5-H1.T1 y E3-H3.T2 | — |
