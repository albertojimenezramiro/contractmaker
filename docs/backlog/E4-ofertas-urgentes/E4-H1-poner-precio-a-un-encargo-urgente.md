# E4-H1 - Poner precio a un encargo urgente

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-3 \
**RF**: RF-13, RF-17, RF-19, RF-21, RF-35, RF-37, RF-40

## Historia

**Como** diseñador al que un cliente pide el trabajo antes de lo que yo propongo, \
**quiero** que el precio y los plazos del encargo tengan en cuenta que es urgente, \
**para** dar un precio que cubra el esfuerzo de entregarlo antes.

## Criterios de aceptación

**El encargo de referencia** es el 20260031, en preparación, con las horas del contrato 20240024 en tres entregables: 33,2 horas, un subtotal de 370,40 € y, sin ser urgente, un total de 448,18 €.

### El precio y los plazos

**CA-1 — Un encargo urgente lleva un recargo del 50 % del subtotal** \
**DADO** el encargo de referencia, que no es urgente \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve, sin hacer nada más, un subtotal de 370,40 €, un recargo por urgencia de 185,20 €, IVA 116,68 €, total 672,28 €, anticipo 336,14 € y último pago 336,14 €

**CA-2 — Un encargo urgente no tiene plazo de cambios** \
**DADO** el encargo de referencia, con 5 días laborables de realización y 10 de cambios \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve, sin hacer nada más, un plazo de cambios de 0 días laborables, y el de realización sigue en 5

**CA-3 — Al desmarcarlo, vuelven el precio y el plazo de cambios de antes** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador lo desmarca \
**ENTONCES** no aparece ningún recargo, y ve IVA 77,78 €, total 448,18 €, anticipo 224,09 €, último pago 224,09 € y un plazo de cambios de 10 días laborables

**CA-4 — El recargo se redondea con el medio céntimo hacia arriba, y los dos pagos suman el total** \
**DADO** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,11 en la 140-110 (subtotal 99,77 €) \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve un recargo de 49,89 €, IVA 31,43 €, total 181,09 €, anticipo 90,55 € y último pago 90,54 €

**CA-5 — En un encargo urgente, cambiar unas horas recalcula también el recargo** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 7 horas \
**ENTONCES** ve, sin hacer nada más, un subtotal de 363,40 €, un recargo de 181,70 €, IVA 114,47 €, total 659,57 €, anticipo 329,79 € y último pago 329,78 €

**CA-6 — Un encargo urgente sin horas muestra el recargo a cero** \
**DADO** un encargo con una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador lo marca como urgente \
**ENTONCES** ve un recargo por urgencia de 0,00 € y un total de 0,00 €

**CA-7 — La lista de encargos muestra el total con el recargo** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador vuelve a la lista de encargos \
**ENTONCES** la fila del 20260031 muestra 672,28 €

**CA-8 — El recargo no se escribe a mano** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador intenta cambiar directamente el recargo \
**ENTONCES** no puede: solo cambia a través de las horas, de los entregables y de la marca de urgente

**CA-9 — El precio y los plazos se actualizan en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador lo marca como urgente, y después lo desmarca \
**ENTONCES** las dos veces ve los importes y los plazos actualizados en 1 segundo o menos

### La marca

**CA-10 — Un encargo no es urgente hasta que se marca** \
**DADO** un encargo recién creado, y otro con un total de 448,18 € creado antes de que la herramienta permitiera marcar la urgencia \
**CUANDO** el diseñador los abre \
**ENTONCES** ninguno está marcado como urgente ni muestra recargo, y el segundo sigue con un total de 448,18 €

**CA-11 — La marca se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de marcar como urgente el encargo de referencia \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo sigue marcado como urgente, con un total de 672,28 €

**CA-12 — Si no se puede guardar la marca, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador marca como urgente el encargo de referencia \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-13 — Una ventana atrasada no quita la marca, y se pone al día** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera el diseñador lo marca como urgente \
**CUANDO** en la segunda cambia la 140-110 del segundo entregable de 8 a 7 horas \
**ENTONCES** la segunda ventana muestra el encargo marcado como urgente y un total de 659,57 € \
**Y** al volver a abrir el encargo se ven los dos cambios

### Con el PDF generado

**CA-14 — Con «PDF generado», la marca se ve, pero no se cambia** \
**DADO** el encargo de referencia, marcado como urgente y con «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve que es urgente y su recargo de 185,20 €, y no puede desmarcarlo

**CA-15 — Otra ventana abierta tampoco puede cambiar la marca** \
**DADO** que el encargo de referencia, que no es urgente, está abierto en dos ventanas, y que en la primera se genera el contrato \
**CUANDO** en la segunda el diseñador lo marca como urgente \
**ENTONCES** el encargo sigue sin ser urgente, con un total de 448,18 €, y la segunda ventana avisa de que tiene el PDF generado

**CA-16 — De vuelta en preparación, la marca se conserva y se puede cambiar** \
**DADO** el encargo de referencia, marcado como urgente y con «PDF generado» \
**CUANDO** el diseñador lo pone en preparación \
**ENTONCES** sigue marcado como urgente, y puede desmarcarlo

## Tickets

### E4-H1.T1 - El encargo urgente, con su recargo y sin plazo de cambios

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** un encargo se marca y se desmarca como urgente mientras no tenga el PDF generado; si lo es, su precio lleva el recargo del 50 % y su plazo de cambios es 0. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a todos menos a CA-8. \
**Depende de:** — \
**Talla:** S. Una capa y pocas reglas (la marca, el recargo, la base del IVA y el plazo a 0), con el redondeo ya hecho y las cifras en los criterios. Como E2-H3.T1 (S). \
**Riesgo:** medio \
**Nota de riesgo:** un error de cálculo no salta, solo cambia el importe, por ejemplo si el IVA se calcula sin el recargo: los casos de CA-1, CA-4 y CA-5 tienen que estar en los tests del dominio. Hoy no se aceptan unas horas que dejen un importe imposible de calcular; el recargo sube los importes, así que marcar la urgencia no puede romper esa garantía. Solo pasa con horas disparatadas; se decide en el `design.md`. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E4-H1.T2 - Guardar la marca de urgente

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** la marca se guarda y se recupera, también tras un cierre forzado, y los encargos anteriores quedan como no urgentes. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-10, CA-11, CA-13, CA-14 y CA-16. \
**Depende de:** E4-H1.T1 \
**Talla:** S. Un dato más del encargo; la migración, los dos repositorios y el cierre forzado ya tienen patrón. Como E3-H1.T3 (S). Entre XS y S, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** si la marca se guarda al crear el encargo pero no al modificarlo, se pierde sin ningún error y solo se nota al reiniciar: probarlo marcando y desmarcando un encargo ya guardado, y leyéndolo con un repositorio nuevo, tanto al abrirlo como en la lista. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E4-H1.T3 - Marcar un encargo como urgente en su página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** el diseñador marca o desmarca la urgencia y ve al momento el recargo, los importes y el plazo de cambios; la lista muestra el total con el recargo. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-9, CA-10, CA-11, CA-12. \
**Depende de:** E4-H1.T1; E4-H1.T2 (solo impide cerrar: CA-10 y CA-11) \
**Talla:** L. Doce criterios, un control nuevo, un patrón por aprobar en la guía de interfaz, estados nuevos en el catálogo y la medición de RNF-5; el guardado, el aviso y el recálculo ya existen. Como E1-H5.T4 (L). Si marcar la urgencia pide una pieza base nueva, se acerca a XL y habría que separarla. \
**Riesgo:** medio \
**Nota de riesgo:** hoy, al recalcular, solo cambia el texto de unas filas fijas, y la del recargo tiene que aparecer y desaparecer: si para eso se repinta el bloque o la página, el teclado puede perder su sitio. Un recargo de 0,00 € se tiene que ver en un encargo urgente sin horas (CA-6): mostrar la fila según el importe, y no según la marca, la ocultaría. La rama de E5-H1 cambia `job_page.py`, que este ticket también tocará: si no se fusiona antes, habrá que resolver conflictos. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La guía de interfaz dice cómo se marca la urgencia y dónde va en la página, con la aprobación del usuario: el patrón «Elegir con casillas» es para elementos del catálogo. *(propia)*
- Queda apuntado en el README de E4 que, hasta E4-H2, el contrato de un encargo urgente sale sin la línea del recargo, con un plazo de cambios de 0 días y sin la cláusula «Urgencias», y que no se envían contratos urgentes reales hasta entonces. *(propia)*

### E4-H1.T4 - La marca con dos ventanas y con el PDF generado

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** una ventana atrasada se pone al día sin quitar la marca; con «PDF generado», la marca se ve pero no se cambia desde ninguna ventana, y de vuelta en preparación se conserva y se puede cambiar. Cierra CA-13, CA-14, CA-15, CA-16. \
**Depende de:** E4-H1.T3; E5-H1.T1 (solo impide cerrar: CA-16 pone el encargo en preparación) \
**Talla:** M. Cuatro criterios y seguramente poco código, porque el bloqueo y el aviso ya existen; el coste está en los tests con dos ventanas. Como E5-H1.T1 (M). \
**Riesgo:** medio \
**Nota de riesgo:** al poner al día la marca de la segunda ventana, el programa puede tomarlo como una pulsación del diseñador y guardar otra vez, o quitar la marca; `RequiredDocumentList` ya resuelve ese caso. En CA-15, la marca no puede quedarse puesta en pantalla si el cambio se rechaza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E4-H1.T3 | E4-H1.T1 |
| CA-2 | E4-H1.T3 | E4-H1.T1 |
| CA-3 | E4-H1.T3 | E4-H1.T1 |
| CA-4 | E4-H1.T3 | E4-H1.T1 |
| CA-5 | E4-H1.T3 | E4-H1.T1 |
| CA-6 | E4-H1.T3 | E4-H1.T1 |
| CA-7 | E4-H1.T3 | E4-H1.T1 |
| CA-8 | E4-H1.T3 | — |
| CA-9 | E4-H1.T3 | E4-H1.T1 |
| CA-10 | E4-H1.T3 | E4-H1.T1, E4-H1.T2 |
| CA-11 | E4-H1.T3 | E4-H1.T1, E4-H1.T2 |
| CA-12 | E4-H1.T3 | E4-H1.T1 |
| CA-13 | E4-H1.T4 | E4-H1.T1, E4-H1.T2, E4-H1.T3 |
| CA-14 | E4-H1.T4 | E4-H1.T1, E4-H1.T2, E4-H1.T3 |
| CA-15 | E4-H1.T4 | E4-H1.T1, E4-H1.T3 |
| CA-16 | E4-H1.T4 | E4-H1.T1, E4-H1.T2, E4-H1.T3 |

### Dependencias

```mermaid
flowchart LR
  T1["E4-H1.T1 - El encargo urgente, con su recargo y sin plazo de cambios"] --> T2["E4-H1.T2 - Guardar la marca de urgente"]
  T1 --> T3["E4-H1.T3 - Marcar un encargo como urgente en su página"]
  T2 -.-> T3
  T3 --> T4["E4-H1.T4 - La marca con dos ventanas y con el PDF generado"]
  EXT1(["E5-H1.T1 - Poner en preparación un encargo con PDF generado"]) -.-> T4
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E4-H1.T1 | Los demás no pueden empezar sin él | — |
| 2 | E4-H1.T2 | Pequeño, y E4-H1.T3 no se puede cerrar sin él | E4-H1.T3 (hasta cerrar) |
| 3 | E4-H1.T3 | Necesita E4-H1.T1; con E4-H1.T2 hecho, se cierra sin esperas | E4-H1.T2 (hasta cerrar) |
| 4 | E4-H1.T4 | Necesita E4-H1.T3, y E5-H1.T1 para cerrarse | — |
