# E4-H3 - Acordar el plazo de un encargo urgente

**Épica**: E4 - Preparar ofertas urgentes \
**Job**: JTBD-2 \
**RF**: RF-18, RF-21, RF-22, RF-24, RF-28, RF-35, RF-38, RF-40

## Historia

**Como** diseñador que sabe cuántas horas al día puede dedicar a un encargo urgente, \
**quiero** que el encargo y su contrato lleven el plazo de realización que acuerde con el cliente, \
**para** no comprometerme a una entrega que no puedo cumplir o que el cliente no espera.

## Criterios de aceptación

**El encargo de referencia** es el de E4-H2, completo y marcado como urgente: el 20260031, con 33,2 horas, que dan un plazo de realización calculado de 5 días laborables, y un total de 672,28 €.

### El plazo acordado

**CA-1 — En un encargo urgente se puede poner a mano el plazo de realización** \
**DADO** el encargo de referencia, que muestra 5 días laborables de realización \
**CUANDO** el diseñador pone un plazo de realización de 3 días \
**ENTONCES** ve un plazo de realización de 3 días laborables, y siguen igual el plazo de cambios, de 0 días, y el total, de 672,28 €

**CA-2 — El plazo acordado puede ser cualquier entero desde 1, también mayor que el calculado** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de realización de 1 día, o de 12 \
**ENTONCES** ve 1 día laborable o 12 días laborables, respectivamente

**CA-3 — Un plazo no válido no se acepta** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador escribe en el plazo `0`, `-1`, `2,5` o `tres` \
**ENTONCES** ve un error en castellano, y al volver a abrir el encargo el plazo sigue siendo de 3 días laborables

**CA-4 — El plazo acordado no cambia al cambiar las horas** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas \
**ENTONCES** ve un total de 32 horas, y el plazo de realización sigue en 3 días laborables

**CA-5 — Al borrar el plazo acordado, vuelve el que sale de las horas** \
**DADO** el encargo de referencia, con 32 horas y un plazo acordado de 3 días \
**CUANDO** el diseñador borra el plazo \
**ENTONCES** ve, sin ningún error, un plazo de realización de 4 días laborables \
**Y** si después devuelve la 140-110 del segundo entregable a 8 horas, ve 5

### Al cambiar la urgencia

**CA-6 — En un encargo no urgente, el plazo de realización no se escribe a mano** \
**DADO** el encargo de referencia, desmarcado como urgente \
**CUANDO** el diseñador intenta cambiar directamente el plazo de realización \
**ENTONCES** no puede: solo cambia a través de las horas

**CA-7 — Desmarcar urgente no borra el plazo acordado** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días \
**CUANDO** el diseñador lo desmarca como urgente, y después lo vuelve a marcar \
**ENTONCES** al desmarcarlo ve 5 días laborables de realización y 10 de cambios; al marcarlo, 3 y 0

### El contrato

**CA-8 — El contrato lleva el plazo acordado** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días, o de 1 \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares dicen «3 días laborables, que empezarán a contar» o «1 día laborable, que empezará a contar», y el presupuesto muestra el mismo plazo

**CA-9 — Con un plazo no válido en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `0` en el plazo de realización del encargo de referencia \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir el plazo de realización

**CA-10 — Al desmarcar urgente, un plazo no válido deja de contar** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días y un `0` escrito encima, sin corregir \
**CUANDO** el diseñador lo desmarca como urgente y genera el contrato \
**ENTONCES** el contrato se genera, con 5 días laborables de realización \
**Y** si lo pone en preparación y lo vuelve a marcar como urgente, ve 3 días laborables

### Conservar el plazo

**CA-11 — El plazo acordado se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha puesto un plazo de 3 días en el encargo de referencia y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo tiene un plazo de realización de 3 días laborables

**CA-12 — Si no se puede guardar el plazo, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador pone un plazo de 3 días en el encargo de referencia \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-13 — Una ventana atrasada no deshace el plazo acordado** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera el diseñador pone un plazo de 3 días \
**CUANDO** en la segunda cambia el proyecto a «Reforma de baño y aseo» \
**ENTONCES** al volver a abrir el encargo se ven los dos cambios

### Con el PDF generado

**CA-14 — Con «PDF generado», el plazo acordado se ve, pero no se cambia** \
**DADO** el encargo de referencia, con un plazo acordado de 3 días y «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve 3 días laborables de realización y no puede cambiarlos \
**Y** si lo pone en preparación, siguen siendo 3 y ya puede cambiarlos

**CA-15 — Otra ventana abierta tampoco puede cambiar el plazo** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera se genera el contrato con 5 días laborables \
**CUANDO** en la segunda el diseñador pone un plazo de 3 días \
**ENTONCES** el encargo sigue con 5 días laborables, y la segunda ventana avisa de que tiene el PDF generado

## Tickets

### E4-H3.T1 - El plazo de realización acordado

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** un encargo urgente admite un plazo acordado, que sustituye al calculado hasta que se borra; si deja de ser urgente, se conserva sin usarse. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a todos menos a CA-9 y CA-12. \
**Depende de:** E4-H1.T1 \
**Talla:** S. Una capa y pocas reglas: poner, borrar, el mínimo de 1 y qué plazo cuenta según la urgencia. Como E4-H1.T1 (S). \
**Riesgo:** medio \
**Nota de riesgo:** un plazo equivocado no da ningún error y llega al contrato. El caso más fácil de olvidar es el encargo desmarcado que conserva su plazo acordado: tiene que usar el calculado, también para el plazo de cambios (CA-7: 5 y 10 días, no 3 y 6). Ese caso va en los tests del dominio. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E4-H3.T2 - Guardar el plazo acordado

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** el plazo acordado se guarda y se recupera, también tras un cierre forzado, y los encargos anteriores quedan sin él. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-11, CA-13 y CA-14. \
**Depende de:** E4-H3.T1 \
**Talla:** S. Un dato más del encargo, con el patrón de E4-H1.T2 (S). Entre XS y S, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** si el plazo se guarda al ponerlo pero no al borrarlo, el antiguo vuelve al reiniciar, sin ningún error; también se perdería si solo se guardara mientras el encargo es urgente. Probar a ponerlo, borrarlo y desmarcar la urgencia, leyendo cada vez con un repositorio nuevo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E4-H3.T3 - Poner el plazo acordado en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** en un encargo urgente, el diseñador pone, cambia o borra el plazo de realización, y el contrato lo lleva. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-11, CA-12. \
**Depende de:** E4-H3.T1, E4-H1.T3; E4-H3.T2 (solo impide cerrar: CA-11) \
**Talla:** L. Diez criterios, un campo nuevo para días y un patrón por aprobar en la guía de interfaz; el guardado, el aviso y los errores de campo ya tienen patrón en las horas. Como E4-H1.T3 (L). Si E4-H1.T3 deja resuelto cómo aparece y desaparece una fila según la urgencia, podría bajar a M; si el patrón aprobado pide algo más que un campo que se vacía para volver al calculado, se acerca a XL y habría que separar la pieza nueva. \
**Riesgo:** medio \
**Nota de riesgo:** el diseñador tiene que distinguir un plazo calculado de uno acordado. Si el campo se rellena con el calculado y al salir lo guarda, el plazo queda fijo sin que nadie lo haya decidido, y ya no cambia con las horas: probar a entrar y salir del campo sin escribir, y cambiar después las horas. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La guía de interfaz dice cómo se sustituye un valor calculado por uno puesto a mano y cómo se vuelve al calculado, con la aprobación del usuario. *(propia)*

### E4-H3.T4 - El plazo al generar, con el PDF generado y con dos ventanas

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** un plazo no válido impide generar el contrato, salvo que el encargo deje de ser urgente; con «PDF generado», el plazo se ve pero no se cambia desde ninguna ventana, y una ventana atrasada no lo deshace; un test recorre la épica entera. Cierra CA-9, CA-10, CA-13, CA-14, CA-15. \
**Depende de:** E4-H3.T3; E5-H1.T1 (solo impide cerrar: CA-10 y CA-14 ponen el encargo en preparación); E4-H2.T1 (solo impide cerrar: el recorrido de la épica comprueba la cláusula en el PDF) \
**Talla:** L. Cinco criterios con poco código, pero con dos ventanas, un dato no válido que deja de contar y el recorrido de la épica. E4-H1.T4 y E5-H1.T3 son M, y este junta trabajo de los dos. Entre M y L, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** en CA-10, el campo desaparece con un `0` sin corregir. Si sigue contando, el contrato no se puede generar y el aviso pide corregir algo que no se ve; si el `0` llega al encargo, se pierden los 3 días acordados. Probar las dos cosas, y también a desmarcar la urgencia sin salir antes del campo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2, N-FUN-3 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E4-H3.T3 | E4-H3.T1 |
| CA-2 | E4-H3.T3 | E4-H3.T1 |
| CA-3 | E4-H3.T3 | E4-H3.T1 |
| CA-4 | E4-H3.T3 | E4-H3.T1 |
| CA-5 | E4-H3.T3 | E4-H3.T1 |
| CA-6 | E4-H3.T3 | E4-H3.T1 |
| CA-7 | E4-H3.T3 | E4-H3.T1 |
| CA-8 | E4-H3.T3 | E4-H3.T1 |
| CA-9 | E4-H3.T4 | E4-H3.T3 |
| CA-10 | E4-H3.T4 | E4-H3.T1, E4-H3.T3 |
| CA-11 | E4-H3.T3 | E4-H3.T1, E4-H3.T2 |
| CA-12 | E4-H3.T3 | — |
| CA-13 | E4-H3.T4 | E4-H3.T1, E4-H3.T2, E4-H3.T3 |
| CA-14 | E4-H3.T4 | E4-H3.T1, E4-H3.T2, E4-H3.T3 |
| CA-15 | E4-H3.T4 | E4-H3.T1, E4-H3.T3 |

### Dependencias

```mermaid
flowchart LR
  H1T1(["E4-H1.T1 - El encargo urgente, con su recargo y sin plazo de cambios"]) --> T1
  H1T3(["E4-H1.T3 - Marcar un encargo como urgente en su página"]) --> T3
  E5T1(["E5-H1.T1 - Poner en preparación un encargo con PDF generado"]) -.-> T4
  H2T1(["E4-H2.T1 - Las condiciones de urgencia en el contrato"]) -.-> T4
  T1["E4-H3.T1 - El plazo de realización acordado"] --> T2["E4-H3.T2 - Guardar el plazo acordado"]
  T1 --> T3["E4-H3.T3 - Poner el plazo acordado en la página"]
  T2 -.-> T3
  T3 --> T4["E4-H3.T4 - El plazo al generar, con el PDF generado y con dos ventanas"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E4-H3.T1 | E4-H3.T2 y E4-H3.T3 no pueden empezar sin él | — |
| 2 | E4-H3.T2 | Pequeño, y E4-H3.T3 no se puede cerrar sin él | E4-H3.T3 (hasta cerrar) |
| 3 | E4-H3.T3 | Necesita E4-H3.T1 y E4-H1.T3; con E4-H3.T2 hecho, se cierra sin esperas | E4-H3.T2 (hasta cerrar) |
| 4 | E4-H3.T4 | Necesita E4-H3.T3, y E5-H1.T1 y E4-H2.T1 para cerrarse; termina la épica | — |
