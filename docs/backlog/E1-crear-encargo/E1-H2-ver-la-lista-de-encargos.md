# E1-H2 - Ver la lista de encargos

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-4 \
**RF**: RF-5, RF-6 · RNF-6

## Historia

**Como** diseñador que vuelve a la herramienta para seguir con una oferta, \
**quiero** ver todos mis encargos con sus datos principales sin tener que abrirlos, \
**para** encontrar enseguida el que tengo que preparar.

## Criterios de aceptación

**CA-1 — Cada encargo muestra sus seis datos sin abrirlo** \
**DADO** que existe el encargo 20260031 de «Interiorismos García», con el proyecto «Reforma para baño estrecho», sin horas y sin PDF generado \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** la fila del encargo muestra: 20260031, «Interiorismos García», «Reforma para baño estrecho», 0,00 €, «sin generar» y «en preparación»

**CA-2 — Los encargos van del número más alto al más bajo** \
**DADO** que existen los encargos 20260031, 20260032 y 20270033 \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** aparecen en el orden 20270033, 20260032 y 20260031

**CA-3 — Sin encargos, la lista lo indica y ofrece crear uno** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** ve un aviso de que no hay encargos \
**Y** tiene una forma directa de crear uno desde ahí

**CA-4 — Al crear el primer encargo, la lista deja de estar vacía** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea desde la lista vacía un encargo de «Interiorismos García» \
**ENTONCES** el aviso de que no hay encargos desaparece \
**Y** la lista muestra el encargo 20260025 de «Interiorismos García»

**CA-5 — La lista tiene los 500 encargos en 2 segundos o menos** \
**DADO** que existen 500 encargos \
**CUANDO** el diseñador abre la lista de encargos \
**ENTONCES** en 2 segundos o menos están en la lista los 500 encargos, cada uno con sus seis datos, aunque haya que desplazarse para verlos todos

**CA-6 — Un dato vacío se ve en blanco** \
**DADO** que existe el encargo 20260031, sin cliente y sin proyecto \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** en ese encargo, las casillas del cliente y del proyecto aparecen en blanco, sin ningún texto \
**Y** se ven igualmente su número, su importe total, la fecha del último PDF y su estado

**CA-7 — Un encargo creado en otra pestaña aparece al volver a cargar la lista** \
**DADO** que la herramienta está abierta en dos pestañas y la lista solo tiene el encargo 20260031 \
**CUANDO** el diseñador crea en una pestaña el encargo 20260032 y, después, vuelve a cargar la lista en la otra pestaña \
**ENTONCES** la lista de la segunda pestaña muestra el 20260032 y el 20260031

**CA-8 — Los nombres largos se ven enteros** \
**DADO** que existe un encargo cuyo proyecto tiene 150 caracteres \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** el proyecto se ve entero, sin recortar

## Tickets

### E1-H2.T1 - El encargo da su importe total y la fecha de su último PDF

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** el encargo da su importe total, calculado por el dominio (0,00 € mientras no tenga órdenes), y la fecha de su último PDF, vacía mientras no se haya generado ninguno; la fecha no se guarda todavía. No cierra ningún criterio: contribuye a CA-1 y CA-5, que solo se comprueban de punta a punta en la lista. \
**Depende de:** — \
**Talla:** S. Una capa con patrón previo (el encargo y `domain/calculation.py`), dos datos derivados con pocos casos y sin decisiones pendientes; menor que E1-1.1 (M), que tenía dos capas y tres reglas nuevas. \
**Riesgo:** bajo \
**Nota de riesgo:** que el total se calcule fuera del módulo de cálculo o sin `Decimal`; con 0,00 € no se notaría hasta E2. Que el total salga de `calculation.py` y su test compruebe que es `Decimal`. Que E3 no guarde la fecha del último PDF, que este ticket deja solo en el dominio: tras generar un PDF la lista seguiría diciendo «sin generar» sin que fallara ningún test. Queda apuntado en el README de E3, en «Pendiente de E1-H2». \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E1-H2.T2 - La lista de encargos con sus seis datos

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la lista muestra en cada fila el número, el cliente, el proyecto, el importe total, la fecha del último PDF («sin generar» si no hay) y el estado; sin encargos, lo dice en el sitio de la lista; los nombres largos se ven enteros, y aguanta 500 encargos. Estrena las piezas base `EmptyState`, `StatusBadge` y `Amount`. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8. \
**Depende de:** E1-H2.T1 \
**Talla:** L. Ocho criterios, aunque CA-2 y CA-7 ya se cumplen y CA-6 y CA-8 casi; tres piezas base nuevas (E1-1.3 estrenó dos y fue L), cuatro columnas y estados nuevos en el catálogo; un test con 500 encargos, una medición manual de RNF-6 y la lista de revisión manual (C-UI-6). \
**Riesgo:** medio \
**Nota de riesgo:** que las piezas no se puedan usar dentro de la tabla: la lista es un solo `ui.table` con las filas como datos (guía de interfaz, «Tablas»), y en una celda no cabe un componente de Python, sino una plantilla de Quasar en el *slot* de la celda; no hay patrón previo. Resolverlo con un componente por fila incumpliría la guía y podría empeorar RNF-6. Decidirlo lo primero, en el `design.md` del cambio, y medir RNF-6 después. Si obliga a duplicar cada pieza, valorar sacarlas a un ticket habilitador previo. Que seis columnas con nombres de 150 caracteres obliguen a desplazarse en horizontal a 1366 × 768 (C-UI-3): comprobarlo con el estado «nombre largo» del catálogo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La medición de RNF-6 se repite con los seis datos y se anota en `docs/prd/mediciones-rnf.md`. *(propia)*
- En la guía de interfaz, la «Primera vez» de `Amount` pasa de E2 a E1-H2. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E1-H2.T2 | E1-H2.T1 |
| CA-2 | E1-H2.T2 | — |
| CA-3 | E1-H2.T2 | — |
| CA-4 | E1-H2.T2 | — |
| CA-5 | E1-H2.T2 | E1-H2.T1 |
| CA-6 | E1-H2.T2 | — |
| CA-7 | E1-H2.T2 | — |
| CA-8 | E1-H2.T2 | — |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E1-1 - Crear un encargo (entregada)"]) --> T1["E1-H2.T1 - El encargo da su importe total y la fecha de su último PDF"]
  T1 --> T2["E1-H2.T2 - La lista de encargos con sus seis datos"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E1-H2.T1 | E1-H2.T2 no puede empezar sin él | — |
| 2 | E1-H2.T2 | Necesita E1-H2.T1; es el que cierra todos los criterios | — |
