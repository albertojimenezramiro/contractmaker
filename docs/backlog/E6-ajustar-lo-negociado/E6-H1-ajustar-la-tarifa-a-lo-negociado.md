# E6-H1 - Ajustar la tarifa a lo negociado

**Épica**: E6 - Ajustar lo negociado con el cliente \
**Job**: JTBD-3 \
**RF**: RF-16, RF-39

## Historia

**Como** diseñador que ha pactado con un cliente un precio por hora distinto en una orden de trabajo, \
**quiero** que ese encargo se calcule con la tarifa pactada, \
**para** dar un precio ajustado a lo negociado sin falsear mis horas ni tocar mi catálogo.

## Criterios de aceptación

**El encargo de referencia** es el 20260031 de «Interiorismos García», completo y en preparación, con un total de 448,18 €. Sus tres entregables tienen la 140-100 a 22,00 €/h, con 1, 0,5 y 0,2 horas.

### La tarifa pactada

**CA-1 — La tarifa cambia en todos los entregables del encargo** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia a 30 la tarifa de la 140-100 en uno de sus entregables \
**ENTONCES** la 140-100 está a 30,00 €/h en los tres, que importan 167,40 €, 121,60 € y 95,00 € \
**Y** ve un subtotal de 384,00 €, un total de 464,64 € y un anticipo y un último pago de 232,32 €, también el total en la lista, con las mismas horas y los mismos plazos

**CA-2 — No cambian los demás encargos ni el catálogo** \
**DADO** otro encargo, el 20260032, con la 140-100 a 22,00 €/h \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a 30 en el encargo de referencia \
**ENTONCES** el 20260032 sigue a 22,00 €/h y con el mismo total \
**Y** un encargo nuevo toma la 140-100 a 22,00 €/h

**CA-3 — Un cambio posterior del catálogo no pisa la tarifa pactada** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador cambia su tarifa a 25 €/h en el fichero del catálogo y reinicia la herramienta \
**ENTONCES** el encargo sigue con la 140-100 a 30,00 €/h y un total de 464,64 €

**CA-4 — Lo que se añade después entra con la tarifa pactada** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador quita la 140-100 de un entregable y la vuelve a añadir, o añade un entregable que la trae entre sus órdenes habituales \
**ENTONCES** la orden entra a 30,00 €/h

**CA-5 — Si la orden sale de todo el encargo, la tarifa pactada se olvida** \
**DADO** el encargo de referencia, con la 150-102, que solo está en el primer entregable, cambiada a 30 €/h \
**CUANDO** el diseñador quita ese entregable y después añade la 150-102 a otro \
**ENTONCES** entra a 22,00 €/h, sin ningún aviso sobre la tarifa \
**Y** lo mismo pasa con la 140-100 a 30 €/h si la quita de los tres entregables y la vuelve a añadir a uno

### Valores

**CA-6 — La tarifa admite hasta 2 decimales** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a `22,50` \
**ENTONCES** ve un subtotal de 371,25 € y un total de 449,21 €

**CA-7 — Una orden puede quedar a 0 €/h** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a `0` \
**ENTONCES** sus importes son 0,00 € y el total, 402,93 € \
**Y** siguen igual el total de 33,2 horas y los plazos

**CA-8 — Una tarifa no válida no se acepta** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador escribe en su tarifa `-1`, `22,505`, `abc` o `22.5`, o la deja vacía \
**ENTONCES** ve un error en el campo, en castellano, y al volver a abrir el encargo la tarifa sigue en 30,00 €/h

**CA-9 — Con una tarifa no válida en pantalla no se genera el contrato** \
**DADO** que el diseñador ha escrito `-1` en la tarifa de la 140-100 del encargo de referencia \
**CUANDO** intenta generar el contrato \
**ENTONCES** no se genera, y el aviso dice que hay que corregir esa tarifa

### El contrato y el estado

**CA-10 — El contrato lleva los importes nuevos y ninguna tarifa** \
**DADO** el encargo de referencia, con la 140-100 a 30 €/h \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el presupuesto muestra 167,40 €, 121,60 € y 95,00 €, y un total de 464,64 € \
**Y** no muestra ninguna tarifa por hora

**CA-11 — Con «PDF generado» no se cambia la tarifa** \
**DADO** el encargo de referencia, con «PDF generado» \
**CUANDO** el diseñador intenta cambiar una tarifa \
**ENTONCES** no puede \
**Y** después de ponerlo en preparación, sí

**CA-12 — En un encargo urgente, el recargo sale de los importes nuevos** \
**DADO** el encargo de referencia, marcado como urgente \
**CUANDO** el diseñador cambia la tarifa de la 140-100 a 30 \
**ENTONCES** ve un recargo de 192,00 € y un total de 696,96 €

**CA-13 — La tarifa pactada se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha cambiado a 30 la tarifa de la 140-100 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y la vuelve a abrir \
**ENTONCES** el encargo tiene la 140-100 a 30,00 €/h y un total de 464,64 €

## Tickets

### E6-H1.T1 - La tarifa pactada en el encargo

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** se cambia la tarifa de una orden en todos los entregables del encargo, sin tocar otros encargos ni el catálogo, y una tarifa no válida no se acepta. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1 a CA-8, CA-10, CA-12 y CA-13. \
**Depende de:** E2-H2 \
**Talla:** S. Una capa y una sola operación; fijar la tarifa y olvidarla ya está hecho. Como E4-H3.T1 (S). \
**Riesgo:** medio \
**Nota de riesgo:** al sustituir la tarifa en todos los entregables se pueden perder horas o el orden de las órdenes, sin ningún error. También puede aceptarse una tarifa que deje el encargo sin precio como urgente (RF-37). Los tests deben mirar las horas, el orden y el caso urgente. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E6-H1.T2 - Cambiar la tarifa en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** el diseñador cambia la tarifa en cualquier entregable y ve recalculado todo el encargo. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-13. \
**Depende de:** E6-H1.T1 \
**Talla:** L. Nueve criterios, un campo nuevo con su pieza y su patrón por aprobar, y cambios en filas que se repiten entre entregables. Como E2-H2.T3 y E4-H3.T3 (L). Si el campo pide más que uno como el de horas, pasaría a XL y habría que separar la pieza en un ticket propio. \
**Riesgo:** alto \
**Nota de riesgo:** hoy la página borra y vuelve a pintar una fila cuando cambia su tarifa, así que se perderían sin aviso las horas que se estuvieran escribiendo en ella. El campo tampoco debe guardar si no se ha tocado, para que una ventana atrasada no deshaga la tarifa pactada. Probar ambas cosas, la segunda con dos ventanas, y que la columna quepa a 1366 × 768. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La guía de interfaz describe el campo de tarifa, con la aprobación del usuario. *(propia)*

### E6-H1.T3 - La tarifa al generar y con el PDF generado

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** una tarifa no válida en pantalla impide generar el contrato, el PDF lleva los importes nuevos y con «PDF generado» no se cambia. Cierra CA-9, CA-10, CA-11, CA-12. \
**Depende de:** E6-H1.T2; E5-H1 \
**Talla:** M. Cuatro criterios; solo CA-9 pide código nuevo, y el aviso ya tiene patrón en las horas. Entre S y M, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** que se genere el contrato con la tarifa anterior mientras la pantalla muestra una no válida, porque el clic puede llegar antes de salir del campo. Probar a generar sin haber salido de él. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E6-H1.T2 | E6-H1.T1 |
| CA-2 | E6-H1.T2 | E6-H1.T1 |
| CA-3 | E6-H1.T2 | E6-H1.T1 |
| CA-4 | E6-H1.T2 | E6-H1.T1 |
| CA-5 | E6-H1.T2 | E6-H1.T1 |
| CA-6 | E6-H1.T2 | E6-H1.T1 |
| CA-7 | E6-H1.T2 | E6-H1.T1 |
| CA-8 | E6-H1.T2 | E6-H1.T1 |
| CA-9 | E6-H1.T3 | E6-H1.T2 |
| CA-10 | E6-H1.T3 | E6-H1.T1, E6-H1.T2 |
| CA-11 | E6-H1.T3 | E6-H1.T2 |
| CA-12 | E6-H1.T3 | E6-H1.T1, E6-H1.T2 |
| CA-13 | E6-H1.T2 | E6-H1.T1 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E2-H2 - Ajustar las órdenes de un entregable"]) --> T1
  EXT2(["E5-H1 - Corregir una oferta ya generada"]) --> T3
  T1["E6-H1.T1 - La tarifa pactada en el encargo"] --> T2["E6-H1.T2 - Cambiar la tarifa en la página"]
  T2 --> T3["E6-H1.T3 - La tarifa al generar y con el PDF generado"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E6-H1.T1 | E6-H1.T2 no puede empezar sin él | — |
| 2 | E6-H1.T2 | Es el de más riesgo y E6-H1.T3 depende de él | — |
| 3 | E6-H1.T3 | Necesita el campo de E6-H1.T2 | — |
