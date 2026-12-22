# E2-H4 - Conocer los plazos del encargo

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-18, RF-19, RF-21, RF-35

## Historia

**Como** diseñador que ha terminado de estimar los entregables, \
**quiero** ver el total de horas del encargo y los plazos de realización y de cambios que salen de ellas, \
**para** comprometer con el cliente un plazo que cubra el trabajo real.

## Criterios de aceptación

**CA-1 — Los plazos cuadran con el contrato 20240024** \
**DADO** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables: la «Perspectiva frontal desde la puerta 4K», con la maqueta y el mobiliario, la «Perspectiva baño 4K» y la «Perspectiva inodoro 4K» \
**CUANDO** el diseñador mira el encargo, sin generar el PDF \
**ENTONCES** ve un total de 33,2 horas, un plazo de realización de 5 días laborables y un plazo de cambios de 10 días laborables

**CA-2 — Los plazos cuadran con el contrato 20230023** \
**DADO** que un encargo tiene las horas del contrato 20230023 en dos entregables: la «Perspectiva 4K – general salón», con la maqueta y el mueble de TV, y la «Perspectiva 1080 – detalle mueble de tv», con el aparador \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un total de 26,85 horas, un plazo de realización de 4 días laborables y un plazo de cambios de 8 días laborables

**CA-3 — El plazo de realización redondea hacia arriba, y el de cambios es el doble** \
**DADO** que el único entregable de un encargo tiene horas solo en la 140-110 \
**CUANDO** el diseñador le pone 8, 8,01 o 32 horas \
**ENTONCES** ve un plazo de realización de 1 día laborable, 2 o 4 días laborables, y un plazo de cambios de 2, 4 u 8 días laborables, respectivamente

**CA-4 — Un encargo sin horas tiene los plazos a cero** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» sin horas \
**CUANDO** el diseñador mira el encargo \
**ENTONCES** ve un total de 0 horas, un plazo de realización de 0 días laborables y un plazo de cambios de 0 días laborables

**CA-5 — Las horas de una orden a 0 €/h cuentan para el plazo** \
**DADO** que el único entregable de un encargo no tiene horas \
**CUANDO** el diseñador escribe 1 hora en la 140-107 «Render – Adquisición de mapas o texturas», a 0,00 €/h \
**ENTONCES** el importe del encargo sigue en 0,00 €, el total pasa a 1 hora y el plazo de realización, a 1 día laborable

**CA-6 — Al quitar una orden, el total de horas baja** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador quita la 140-109, con 0,2 horas, de la «Perspectiva baño 4K» \
**ENTONCES** ve un total de 33 horas y sigue con 5 días laborables de realización

**CA-7 — Al cambiar unas horas, los plazos se recalculan solos** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador cambia la 140-110 de la «Perspectiva baño 4K» de 8 a 6,8 horas \
**ENTONCES** ve, sin hacer nada más, un total de 32 horas, 4 días laborables de realización y 8 de cambios

**CA-8 — El total de horas y el plazo de realización no se escriben a mano** \
**DADO** el encargo 20260031 de CA-1 \
**CUANDO** el diseñador intenta cambiar directamente el total de horas o el plazo de realización \
**ENTONCES** no puede: solo cambian a través de las horas de las órdenes

**CA-9 — Los plazos se actualizan en 1 segundo o menos en un encargo grande** \
**DADO** un encargo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador cambia las horas de una orden \
**ENTONCES** ve el total de horas y los plazos actualizados en 1 segundo o menos

## Tickets

### E2-H4.T1 - El total de horas y los plazos del encargo

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** el encargo tiene un total de horas, que suma las de todas sus órdenes, también las de 0 €/h; un plazo de realización, que es ese total entre 8 redondeado hacia arriba; y un plazo de cambios, que es el doble. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1 a CA-7 y CA-9. \
**Depende de:** E2-H1.T1 \
**Talla:** S. Una capa y tres reglas cortas (sumar las horas, dividir entre 8 hacia arriba y doblar), con la fórmula fijada en ADR-0012 y el patrón de `calculation.py` ya hecho. Menor que E2-H3.T1 (S), que tenía cuatro reglas y una decisión; entre XS y S, la mayor. \
**Riesgo:** medio \
**Nota de riesgo:** un error de redondeo no salta, solo da un día distinto: con `ROUND_HALF_UP` en lugar de `ROUND_CEILING`, 33,2 h darían 4 días, y truncando, 8,01 h darían 1. Los casos 33,2, 26,85, 8, 8,01, 32 y 0 tienen que estar en los tests del dominio, no solo en pantalla. Si el total de horas sale de las órdenes con importe, se pierden las de 0 €/h (CA-5). El PDF de E3, la urgencia de E4 (RF-38) y el plazo manual de E6 (RF-20) se apoyan en esta pieza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E2-H4.T2 - Ver los plazos del encargo

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la página del encargo muestra el total de horas, el plazo de realización y el plazo de cambios, que solo se leen. Cierra CA-1, CA-2, CA-4, CA-8. \
**Depende de:** E2-H4.T1; E2-H3.T2 (el bloque del precio, donde van los plazos); E2-H2.T3 (solo impide cerrar: CA-1 y CA-2 necesitan añadir la maqueta y el mobiliario) \
**Talla:** S. Cuatro criterios, solo de mostrar, en el bloque que deja E2-H3.T2; lo nuevo son tres valores con su singular y su plural («1 día laborable», «1 hora»), sus estados en el catálogo y la revisión manual. Menor que E2-H3.T2 (M), que además crea el componente. \
**Riesgo:** bajo \
**Nota de riesgo:** tres valores más en el bloque pueden dar desplazamiento a 1366 × 768; se nota en `tests/browser` (C-UI-3). Montar en `tests/ui` los encargos 20240024 y 20230023 a mano en cada test lleva a erratas: reutilizar los datos de prueba de E2-H3. Si el bloque de E2-H3.T2 no deja sitio a los plazos, el ticket pasa a M. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E2-H4.T3 - Recalcular los plazos con cada cambio

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** al confirmar un cambio de horas o al quitar una orden, el total de horas y los plazos se actualizan solos, en 1 segundo o menos con 10 entregables de 12 órdenes. Cierra CA-3, CA-5, CA-6, CA-7, CA-9. \
**Depende de:** E2-H4.T2; E2-H3.T3 (el aviso que recalcula el precio, que este ticket reutiliza); E2-H2.T4 (solo impide cerrar: CA-6 quita una orden) \
**Talla:** M. Cinco criterios; el aviso lo construye E2-H3.T3 y aquí solo se engancha a él, pero lleva la medición de RNF-5 y el test de dos ventanas. Entre S y M, la mayor; si el aviso de E2-H3.T3 sirve solo para el precio, pasa a L. \
**Riesgo:** medio \
**Nota de riesgo:** si a un cambio le falta el aviso, los plazos se quedan antiguos sin ningún error y solo se nota al recargar: CA-5, CA-6 y CA-7 comprueban los plazos después del cambio, sin recargar. Si para actualizar se vuelve a dibujar la página, se pierde lo que se escribía en otra orden. Con dos pestañas, los plazos siguen RNF-7 (README de E2): un test de dos ventanas comprueba que el plazo recalculado incluye lo confirmado en la otra. CA-5 mira también el importe del encargo, así que no se cierra sin el precio de E2-H3. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E2-H4.T2 | E2-H4.T1 |
| CA-2 | E2-H4.T2 | E2-H4.T1 |
| CA-3 | E2-H4.T3 | E2-H4.T1, E2-H4.T2 |
| CA-4 | E2-H4.T2 | E2-H4.T1 |
| CA-5 | E2-H4.T3 | E2-H4.T1, E2-H4.T2 |
| CA-6 | E2-H4.T3 | E2-H4.T1, E2-H4.T2 |
| CA-7 | E2-H4.T3 | E2-H4.T1, E2-H4.T2 |
| CA-8 | E2-H4.T2 | — |
| CA-9 | E2-H4.T3 | E2-H4.T1, E2-H4.T2 |

### Dependencias

```mermaid
flowchart LR
  H1T1(["E2-H1.T1 - Las órdenes de un entregable y sus importes"]) --> T1
  H3T2(["E2-H3.T2 - Ver el precio del encargo"]) --> T2
  H3T3(["E2-H3.T3 - Recalcular el precio con cada cambio"]) --> T3
  H2T3(["E2-H2.T3 - Añadir una orden en la página"]) -.-> T2
  H2T4(["E2-H2.T4 - Quitar una orden en la página"]) -.-> T3
  T1["E2-H4.T1 - El total de horas y los plazos del encargo"] --> T2["E2-H4.T2 - Ver los plazos del encargo"]
  T2 --> T3["E2-H4.T3 - Recalcular los plazos con cada cambio"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E2-H4.T1 | E2-H4.T2 y E2-H4.T3 no pueden empezar sin él; solo necesita E2-H1.T1, ya implementado | E2-H3.T1, E2-H3.T2 |
| 2 | E2-H4.T2 | Necesita E2-H4.T1 y el bloque de E2-H3.T2 | E2-H3.T3 |
| 3 | E2-H4.T3 | Necesita E2-H4.T2 y el aviso de E2-H3.T3 | — |
