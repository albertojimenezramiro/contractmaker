# E6-H2 - Acordar el plazo de cambios

**Épica**: E6 - Ajustar lo negociado con el cliente \
**Job**: JTBD-4 \
**RF**: RF-20, RF-22

## Historia

**Como** diseñador que ha pactado con un cliente un plazo de cambios que no es el de la fórmula, \
**quiero** que el encargo y su contrato lleven el plazo pactado, \
**para** reenviar enseguida una versión correcta.

## Criterios de aceptación

**El encargo de referencia** es el 20260031 de «Interiorismos García», completo, no urgente y en preparación, con 33,2 horas, 5 días de realización y 10 de cambios.

### El plazo acordado

**CA-1 — Se puede poner a mano el plazo de cambios** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** ve 7 días laborables de cambios, con 5 de realización y un total de 448,18 €

**CA-2 — Puede ser cualquier entero desde 1, también mayor que el calculado** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador pone un plazo de cambios de 1 día, o de 30 \
**ENTONCES** ve 1 día laborable o 30 días laborables, respectivamente

**CA-3 — No cambia al cambiar las horas** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 6,8 horas \
**ENTONCES** ve 32 horas y 4 días de realización, y el plazo de cambios sigue en 7

**CA-4 — Al borrar el plazo acordado, vuelve el calculado** \
**DADO** el encargo de referencia, con 32 horas y un plazo de cambios de 7 días \
**CUANDO** el diseñador lo borra \
**ENTONCES** ve, sin ningún error, 8 días laborables de cambios \
**Y** si después devuelve la 140-110 a 8 horas, ve 10

**CA-5 — No cambia ningún otro encargo** \
**DADO** otro encargo, el 20260032, con 10 días de cambios \
**CUANDO** el diseñador pone 7 en el encargo de referencia \
**ENTONCES** el 20260032 sigue con 10

### Al cambiar la urgencia

**CA-6 — En un encargo urgente no se pone a mano** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador intenta poner un plazo de cambios \
**ENTONCES** no puede, y ve 0 días laborables

**CA-7 — Marcar urgente no borra el plazo acordado** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador lo marca como urgente y después lo desmarca \
**ENTONCES** al marcarlo ve 0 días, y al desmarcarlo, 7

### Valores no válidos

**CA-8 — Un plazo no válido no se acepta** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador escribe `0`, `-1`, `2,5` o `tres` \
**ENTONCES** ve un error en castellano, y al volver a abrir el encargo el plazo sigue en 7

**CA-9 — Con un plazo no válido en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `0` en el plazo de cambios \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir el plazo de cambios

**CA-10 — Al marcar urgente, un plazo no válido deja de contar** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días y un `0` escrito encima, sin corregir \
**CUANDO** el diseñador lo marca como urgente y genera el contrato \
**ENTONCES** el contrato se genera \
**Y** si lo pone en preparación y lo desmarca, ve 7 días

### El contrato

**CA-11 — El contrato lleva el plazo acordado** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** las condiciones particulares y el presupuesto dicen 7 días laborables de cambios

**CA-12 — Un plazo de cambios menor que el de realización impide generar** \
**DADO** el encargo de referencia, con 5 días de realización y un plazo de cambios de 4 \
**CUANDO** el diseñador intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que el plazo de cambios, de 4 días, es menor que el de realización, de 5 \
**Y** si pone 5, se genera

**CA-13 — También si las horas crecen después** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días \
**CUANDO** el diseñador cambia la 140-110 del segundo entregable de 8 a 32 horas e intenta generar el contrato \
**ENTONCES** el plazo de cambios sigue en 7, con 8 días de realización, y el contrato no se genera

**CA-14 — En un encargo urgente no se comprueba** \
**DADO** el encargo de referencia, con un plazo de cambios de 4 días y marcado como urgente \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** se genera, sin ningún plazo de cambios

### Estado y conservación

**CA-15 — Con «PDF generado», el plazo se ve, pero no se cambia** \
**DADO** el encargo de referencia, con un plazo de cambios de 7 días y «PDF generado» \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve 7 días y no puede cambiarlos \
**Y** si lo pone en preparación, siguen siendo 7 y ya puede cambiarlos

**CA-16 — Otra ventana abierta tampoco puede cambiarlo** \
**DADO** que el encargo de referencia está abierto en dos ventanas, y que en la primera se genera el contrato \
**CUANDO** en la segunda el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** el encargo sigue con 10, y la segunda ventana avisa de que tiene el PDF generado

**CA-17 — Se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha puesto un plazo de cambios de 7 días y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y la vuelve a abrir \
**ENTONCES** el encargo tiene 7 días de cambios

**CA-18 — Si no se puede guardar, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador pone un plazo de cambios de 7 días \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

## Tickets

### E6-H2.T1 - El plazo de cambios acordado

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** un encargo no urgente admite un plazo de cambios acordado, que sustituye al calculado hasta que se borra; si pasa a urgente, se conserva sin contar. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1 a CA-8 y CA-11 a CA-14. \
**Depende de:** E4-H3.T1 \
**Talla:** S. Una capa y pocas reglas: poner, borrar, el mínimo de 1 y qué plazo cuenta según la urgencia. Como E4-H3.T1 (S). \
**Riesgo:** medio \
**Nota de riesgo:** un plazo equivocado no da ningún error y llega al contrato. El caso fácil de olvidar es el encargo urgente con plazo acordado, que tiene que dar 0 y recuperar el acordado al desmarcarlo (CA-7). Va en los tests del dominio. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E6-H2.T2 - Guardar el plazo de cambios acordado

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** el plazo de cambios acordado se guarda y se recupera, y los encargos anteriores quedan sin él. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-12, CA-13, CA-14 y CA-17. \
**Depende de:** E6-H2.T1 \
**Talla:** S. Un dato más del encargo con su migración, como E4-H3.T2 (S). \
**Riesgo:** medio \
**Nota de riesgo:** la migración cambia la base de datos del diseñador y es difícil de deshacer. Además, si se guarda al poner el plazo pero no al borrarlo, el antiguo vuelve al reiniciar sin avisar. Probar a ponerlo y borrarlo, leyendo cada vez con un repositorio nuevo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E6-H2.T3 - Poner el plazo de cambios en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** el diseñador pone, cambia o borra el plazo de cambios, y el contrato lo lleva. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-11, CA-17, CA-18. \
**Depende de:** E6-H2.T1; E6-H2.T2 (solo impide cerrar: CA-17) \
**Talla:** L. Once criterios, con cierre forzado y fallo al guardar. El campo de días y el patrón ya existen, así que está entre M y L, la mayor. Si una pieza común sirve para este plazo y el de realización sin tocar su comportamiento, podría bajar a M. \
**Riesgo:** medio \
**Nota de riesgo:** si el campo se rellena con el plazo calculado y lo guarda al salir, el plazo queda fijo sin que nadie lo decida. Además, reutilizar el campo del plazo de realización puede romper lo que ya funciona en los encargos urgentes. Probar a entrar y salir sin escribir, cambiar después las horas y mantener en verde los tests de E4-H3. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E6-H2.T4 - El plazo de cambios al generar el contrato

**Naturaleza:** Funcionalidad · **Capas:** Dominio, Interfaz \
**Entrega:** no se genera el contrato con un plazo de cambios menor que el de realización ni con uno no válido; con «PDF generado», el plazo se ve pero no se cambia desde ninguna ventana; un test recorre la épica entera. Cierra CA-9, CA-10, CA-12, CA-13, CA-14, CA-15, CA-16. \
**Depende de:** E6-H2.T3; E6-H1 (solo impide cerrar: el recorrido de la épica cambia una tarifa) \
**Talla:** L. Siete criterios, un motivo nuevo para no generar, dos ventanas y el recorrido de la épica. Como E4-H3.T4 (L), con algo más de dominio. \
**Riesgo:** medio \
**Nota de riesgo:** si la comprobación falla, sale un contrato con menos días para pedir cambios que para hacer el trabajo, sobre todo cuando las horas crecen después (CA-13). En CA-10, un `0` en un campo ya oculto no debe bloquear la generación ni borrar los 7 días. Probar los dos casos, también sin salir antes del campo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2, N-FUN-3 + C-DOM-1, C-DOM-2, C-DOM-3 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E6-H2.T3 | E6-H2.T1 |
| CA-2 | E6-H2.T3 | E6-H2.T1 |
| CA-3 | E6-H2.T3 | E6-H2.T1 |
| CA-4 | E6-H2.T3 | E6-H2.T1 |
| CA-5 | E6-H2.T3 | E6-H2.T1 |
| CA-6 | E6-H2.T3 | E6-H2.T1 |
| CA-7 | E6-H2.T3 | E6-H2.T1 |
| CA-8 | E6-H2.T3 | E6-H2.T1 |
| CA-9 | E6-H2.T4 | E6-H2.T3 |
| CA-10 | E6-H2.T4 | E6-H2.T1, E6-H2.T3 |
| CA-11 | E6-H2.T3 | E6-H2.T1 |
| CA-12 | E6-H2.T4 | E6-H2.T1, E6-H2.T2, E6-H2.T3 |
| CA-13 | E6-H2.T4 | E6-H2.T1, E6-H2.T2, E6-H2.T3 |
| CA-14 | E6-H2.T4 | E6-H2.T1, E6-H2.T2, E6-H2.T3 |
| CA-15 | E6-H2.T4 | E6-H2.T3 |
| CA-16 | E6-H2.T4 | E6-H2.T3 |
| CA-17 | E6-H2.T3 | E6-H2.T2 |
| CA-18 | E6-H2.T3 | — |

### Dependencias

```mermaid
flowchart LR
  H3T1(["E4-H3.T1 - El plazo de realización acordado"]) --> T1
  H1(["E6-H1 - Ajustar la tarifa a lo negociado"]) -.-> T4
  T1["E6-H2.T1 - El plazo de cambios acordado"] --> T2["E6-H2.T2 - Guardar el plazo de cambios acordado"]
  T1 --> T3["E6-H2.T3 - Poner el plazo de cambios en la página"]
  T2 -.-> T3
  T3 --> T4["E6-H2.T4 - El plazo de cambios al generar el contrato"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E6-H2.T1 | E6-H2.T2 y E6-H2.T3 no pueden empezar sin él | — |
| 2 | E6-H2.T2 | Pequeño, y E6-H2.T3 no se puede cerrar sin él | E6-H2.T3 (hasta cerrar) |
| 3 | E6-H2.T3 | Con E6-H2.T2 hecho, se cierra sin esperas | E6-H2.T2 (hasta cerrar) |
| 4 | E6-H2.T4 | Necesita el campo de E6-H2.T3 y termina la épica | — |
