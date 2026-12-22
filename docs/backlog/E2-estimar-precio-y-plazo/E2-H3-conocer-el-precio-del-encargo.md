# E2-H3 - Conocer el precio del encargo

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-17, RF-21, RF-35

## Historia

**Como** diseñador que ha terminado de estimar los entregables, \
**quiero** ver el subtotal, el IVA, el total, el anticipo y el último pago del encargo, actualizados con cada cambio, \
**para** dar al cliente un precio que cubra el trabajo real.

## Criterios de aceptación

**CA-1 — El precio del encargo cuadra con el contrato 20240024** \
**DADO** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario (159,40 €), la «Perspectiva baño 4K» (117,60 €) y la «Perspectiva inodoro 4K» (93,40 €) \
**CUANDO** el diseñador mira el encargo, sin generar el PDF \
**ENTONCES** ve un subtotal de 370,40 €, IVA 77,78 €, total 448,18 €, anticipo 224,09 € y último pago 224,09 €

**CA-2 — El precio del encargo cuadra con el contrato 20230023** \
**DADO** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV (373,50 €), y la «Perspectiva 1080 – detalle mueble de tv», con el aparador (82,20 €) \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un subtotal de 455,70 €, IVA 95,70 €, total 551,40 €, anticipo 275,70 € y último pago 275,70 €

**CA-3 — El IVA y el anticipo se redondean con el medio céntimo hacia arriba, y los dos pagos suman el total** \
**DADO** que el único entregable de un encargo tiene 4,5 horas en la 140-100 y 0,5 en la 140-110 (subtotal 102,50 €) \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve IVA 21,53 €, total 124,03 €, anticipo 62,02 € y último pago 62,01 €

**CA-4 — Al quitar un entregable, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la «Perspectiva inodoro 4K» y lo confirma \
**ENTONCES** ve, sin hacer nada más, un subtotal de 277,00 €, IVA 58,17 €, total 335,17 €, anticipo 167,59 € y último pago 167,58 €

**CA-5 — Al cambiar unas horas, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 7 horas \
**ENTONCES** ve, sin hacer nada más, un subtotal de 363,40 €, IVA 76,31 €, total 439,71 €, anticipo 219,86 € y último pago 219,85 €

**CA-6 — Un encargo sin horas tiene todos los importes a cero** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un subtotal, IVA, total, anticipo y último pago de 0,00 €

**CA-7 — La lista de encargos muestra el total del encargo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador vuelve a la lista de encargos \
**ENTONCES** la fila del 20260031 muestra 448,18 €

**CA-8 — Los importes del encargo no se escriben a mano** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador intenta cambiar directamente el subtotal, el IVA, el total, el anticipo o el último pago \
**ENTONCES** no puede: solo cambian a través de las horas y de los entregables

**CA-9 — El precio se actualiza en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador cambia las horas de una orden \
**ENTONCES** ve los importes del encargo actualizados en 1 segundo o menos

**CA-10 — Al quitar una orden con horas, el precio se recalcula solo** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la 140-109, con 0,2 horas a 22,00 €/h, de la «Perspectiva baño 4K» \
**ENTONCES** ve, sin hacer nada más, un subtotal de 366,00 €, IVA 76,86 €, total 442,86 €, anticipo 221,43 € y último pago 221,43 €

## Tickets

### E2-H3.T1 - Los importes del encargo

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** el encargo tiene subtotal (la suma de sus entregables), IVA al 21 %, total, anticipo al 50 % y último pago (el total menos el anticipo), con el IVA y el anticipo redondeados con el medio céntimo hacia arriba; el total de la lista deja de ser siempre 0,00 €. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1 a CA-7, CA-9 y CA-10. \
**Depende de:** E2-H1.T1 \
**Talla:** S. Una capa, con el patrón de `calculation.py` ya hecho (`round_to_cent`, `sum_amounts`); lo nuevo son cuatro reglas cortas y la decisión de `job.total()`, con las cifras dadas en los criterios. Menor que E2-H1.T1 (M), que además fue la primera vez que un entregable contenía otros objetos. \
**Riesgo:** medio \
**Nota de riesgo:** un error de redondeo no salta, solo sale un céntimo distinto: los casos de 21,525 → 21,53 y de 62,015 → 62,02 / 62,01 (CA-3), y que los dos pagos sumen el total, tienen que estar en los tests del dominio, no solo en pantalla. La lista calcula ahora el total de cada encargo con todas sus órdenes: comprobar que 500 encargos siguen en 2 segundos o menos (RNF-6). El presupuesto de E3 se apoya en esta pieza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3
- El `design.md` decide si los importes del encargo los da el propio encargo (`job.total()`…) o siguen como funciones de `calculation.py`, con el criterio de la decisión 4 de E2-H1, que dejó esa pregunta a esta historia. *(propia)*

### E2-H3.T2 - Ver el precio del encargo

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la página del encargo muestra el subtotal, el IVA, el total, el anticipo y el último pago, que solo se leen, y la lista muestra el total de cada encargo. Cierra CA-1, CA-2, CA-3, CA-6, CA-7, CA-8. \
**Depende de:** E2-H3.T1; E2-H1.T3 (la página con los entregables y sus órdenes); E2-H1.T4 y E2-H2.T3 (solo impiden cerrar: el recorrido a mano necesita escribir horas y añadir la maqueta y el mobiliario de CA-1 y CA-2) \
**Talla:** M. Seis criterios, solo de mostrar; un componente nuevo, el bloque del precio con el total en negrita, con sus estados en el catálogo y la revisión manual; la lista no cambia de código, pero lleva su test. Como E2-H1.T3 (M). \
**Riesgo:** bajo \
**Nota de riesgo:** montar en `tests/ui` los encargos 20240024 y 20230023 con todas sus horas pide datos de prueba largos: escritos a mano en cada test, una errata cambia un céntimo y el test falla por el dato, no por el código; compartir los mismos datos con los tests del dominio. El bloque tiene que dejar sitio a los plazos de E2-H4. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E2-H3.T3 - Recalcular el precio con cada cambio

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** al confirmar un cambio de horas, al quitar un entregable o al quitar una orden, los importes del encargo se actualizan solos, sin volver a dibujar la página, en 1 segundo o menos con 10 entregables de 12 órdenes. Cierra CA-4, CA-5, CA-9, CA-10. \
**Depende de:** E2-H3.T2; E2-H1.T4 (el campo de las horas); E2-H1.T5 y E2-H2.T4 (solo impiden cerrar: CA-4 quita un entregable con horas, que pide confirmación, y CA-10 quita una orden) \
**Talla:** L. Cuatro criterios, pero se engancha a tres sitios de la página (el campo de las horas, quitar un entregable y quitar una orden) sin volver a dibujarla; hay patrón para recalcular dentro de una fila (E2-H1.T4), no para avisar a otra parte de la página, y ese aviso lo reutilizará E2-H4; además, la medición de RNF-5 y el test de dos ventanas. Entre M y L, la mayor. \
**Riesgo:** alto \
**Nota de riesgo:** si a uno de los tres cambios le falta el aviso, el precio se queda antiguo sin ningún error y solo se nota al recargar: CA-4, CA-5 y CA-10 tienen que comprobar el precio después del cambio, sin recargar. Si para actualizarlo se vuelve a dibujar la página, se pierde lo que se escribía en otro campo: probar a escribir horas en una orden y salir hacia otra. Con dos pestañas, el precio de una no cambia con lo que se confirma en la otra hasta su siguiente cambio o recarga, como dice RNF-7; lleva un test de dos ventanas (README de E2) que compruebe que el precio recalculado incluye lo confirmado en la otra. Un aviso pensado solo para el precio obligaría a E2-H4 a rehacerlo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E2-H3.T2 | E2-H3.T1 |
| CA-2 | E2-H3.T2 | E2-H3.T1 |
| CA-3 | E2-H3.T2 | E2-H3.T1 |
| CA-4 | E2-H3.T3 | E2-H3.T1, E2-H3.T2 |
| CA-5 | E2-H3.T3 | E2-H3.T1, E2-H3.T2 |
| CA-6 | E2-H3.T2 | E2-H3.T1 |
| CA-7 | E2-H3.T2 | E2-H3.T1 |
| CA-8 | E2-H3.T2 | — |
| CA-9 | E2-H3.T3 | E2-H3.T1, E2-H3.T2 |
| CA-10 | E2-H3.T3 | E2-H3.T1, E2-H3.T2 |

### Dependencias

```mermaid
flowchart LR
  H1T1(["E2-H1.T1 - Las órdenes de un entregable y sus importes"]) --> T1
  H1T3(["E2-H1.T3 - Ver las órdenes de cada entregable"]) --> T2
  H1T4(["E2-H1.T4 - Escribir las horas"]) --> T3
  H1T4 -.-> T2
  H1T5(["E2-H1.T5 - Confirmar antes de quitar un entregable con horas"]) -.-> T3
  H2T3(["E2-H2.T3 - Añadir una orden en la página"]) -.-> T2
  H2T4(["E2-H2.T4 - Quitar una orden en la página"]) -.-> T3
  T1["E2-H3.T1 - Los importes del encargo"] --> T2["E2-H3.T2 - Ver el precio del encargo"]
  T2 --> T3["E2-H3.T3 - Recalcular el precio con cada cambio"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E2-H3.T1 | E2-H3.T2 y E2-H3.T3 no pueden empezar sin él; solo necesita E2-H1.T1, ya implementado | — |
| 2 | E2-H3.T2 | Necesita E2-H3.T1 y E2-H1.T3 | — |
| 3 | E2-H3.T3 | El de más riesgo, pero necesita el bloque que actualiza (E2-H3.T2) y E2-H1.T4 | — |
