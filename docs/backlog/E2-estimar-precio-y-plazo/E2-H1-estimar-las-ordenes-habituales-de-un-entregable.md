# E2-H1 - Estimar las órdenes habituales de un entregable

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-41, RF-14, RF-15, RF-17, RF-21, RF-35

## Historia

**Como** diseñador que acaba de añadir un entregable al encargo, \
**quiero** que traiga sus órdenes habituales y poner las horas de cada una, \
**para** que de mis horas salga el precio de ese entregable sin copiar filas ni fórmulas.

## Criterios de aceptación

**CA-1 — Un entregable nuevo trae las órdenes habituales de su tipo, sin horas** \
**DADO** que el encargo 20260031 no tiene entregables \
**CUANDO** el diseñador le añade un entregable de tipo «Perspectiva peatonal interior» \
**ENTONCES** el entregable muestra las órdenes de la 140-100 «Render - Dirección creativa» a la 140-111 «Render – Postproducción y generación de entregables», en el orden del catálogo y sin horas \
**Y** cada orden y el entregable tienen un importe de 0,00 €

**CA-2 — Las órdenes habituales son las que dice el fichero del catálogo** \
**DADO** que en el fichero del catálogo la «Perspectiva de planta con corte superior» tiene como órdenes habituales solo la 140-100 y la 140-110, y se ha reiniciado la herramienta \
**CUANDO** el diseñador añade ese tipo de entregable al encargo 20260031 \
**ENTONCES** el entregable trae solo la 140-100 y la 140-110, sin horas

**CA-3 — Con las horas sale el importe de cada orden y del entregable** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida \
**CUANDO** el diseñador escribe 0,7 horas en la 140-108 y 8 horas en la 140-110 \
**ENTONCES** la 140-108 muestra 15,40 €, la 140-110 muestra 56,00 € y el entregable, 71,40 €

**CA-4 — Las horas se pueden cambiar** \
**DADO** que la 140-110 de la «Perspectiva peatonal interior» del encargo 20260031 tiene 8 horas y el entregable importa 71,40 € \
**CUANDO** el diseñador cambia sus horas a 7 \
**ENTONCES** la 140-110 muestra 49,00 € y el entregable, 64,40 €

**CA-5 — El importe de una orden se redondea al céntimo, y el medio céntimo hacia arriba** \
**DADO** que en el fichero del catálogo la 140-100 tiene una tarifa de 22,50 €/h, y se ha reiniciado la herramienta \
**CUANDO** el diseñador escribe 0,33 horas en la 140-100 de un entregable nuevo \
**ENTONCES** la orden muestra 7,43 €

**CA-6 — El importe del entregable suma los importes ya redondeados** \
**DADO** que en el fichero del catálogo la 140-100 y la 140-102 tienen una tarifa de 22,50 €/h, y se ha reiniciado la herramienta \
**CUANDO** el diseñador escribe 0,33 horas en cada una, en un entregable nuevo \
**ENTONCES** el entregable muestra 14,86 €, y no 14,85 €

**CA-7 — El desglose del entregable se ve dentro del encargo** \
**DADO** que la «Perspectiva peatonal interior» del encargo 20260031 tiene las horas de la «Perspectiva baño 4K» del contrato 20240024 (0,5 h en la 140-100, 0,3 en la 140-102, 0,2 en la 140-103, 0,5 en la 140-104, 0,4 en la 140-105, 0,2 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111) \
**CUANDO** el diseñador mira el entregable, sin generar el PDF \
**ENTONCES** cada orden muestra su código, descripción, horas, tarifa e importe; por ejemplo, 140-110 «Render – Renderizado», 8 h, 7,00 €/h, 56,00 € \
**Y** el entregable muestra 117,60 €

**CA-8 — Solo se aceptan horas no negativas, con coma y hasta 2 decimales** \
**DADO** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas \
**CUANDO** el diseñador escribe en ella `0,333`, `-1`, `abc` o `0.5` \
**ENTONCES** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €

**CA-9 — Borrar las horas deja la orden sin horas** \
**DADO** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas \
**CUANDO** el diseñador borra sus horas o escribe 0 \
**ENTONCES** la orden muestra 0,00 € y el entregable baja 56,00 €

**CA-10 — Los importes no se escriben a mano** \
**DADO** que el encargo 20260031 tiene un entregable con horas \
**CUANDO** el diseñador intenta cambiar directamente el importe de una orden o el del entregable \
**ENTONCES** no puede: solo cambian al cambiar las horas

**CA-11 — Cada entregable tiene su propia estimación** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», sin horas \
**CUANDO** el diseñador escribe 8 horas en la 140-110 del primero \
**ENTONCES** el segundo sigue sin horas y con 0,00 €

**CA-12 — Las horas se conservan aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha escrito 8 horas en la 140-110 de un entregable del encargo 20260031 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** la 140-110 de ese entregable tiene 8 horas y 56,00 €

**CA-13 — Si no se pueden guardar las horas, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador escribe horas en una orden del encargo 20260031 \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-14 — Quitar un entregable con horas pide confirmación** \
**DADO** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110 \
**CUANDO** el diseñador lo quita y cancela la confirmación \
**ENTONCES** el entregable sigue en el encargo con sus 8 horas \
**Y** si confirma, el entregable desaparece; un entregable sin horas se quita sin preguntar

## Tickets

### E2-H1.T1 - Las órdenes de un entregable y sus importes

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** un entregable nuevo trae sin horas las órdenes habituales de su tipo, en el orden del catálogo, cada una con la descripción y la tarifa que tiene en el catálogo en ese momento (RF-39); las horas de cada orden se cambian a través del encargo y solo se aceptan si son válidas; cada orden tiene su importe redondeado, y el entregable suma esos importes y sabe si tiene horas. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1 a CA-6, CA-8, CA-9, CA-11 y CA-14. \
**Depende de:** E1-H4 (entregada) \
**Talla:** M. Una capa, pero es la primera vez que un entregable contiene otros objetos: órdenes habituales, cambio de horas con su validación, importe de cada orden, suma del entregable y si tiene horas, más dos decisiones pendientes del README de E2. Comparable a E1-H4.T1 (M); se acerca a L por esas decisiones. \
**Riesgo:** alto \
**Nota de riesgo:** un error de redondeo o de suma no salta, solo sale un céntimo distinto: los casos de 7,425 (CA-5) y de 14,86 € frente a 14,85 € (CA-6) tienen que estar en los tests del dominio, no solo en pantalla. Si la tarifa se lee del catálogo cada vez en lugar de guardarse en la orden, todo funciona hasta que el catálogo cambia: probarlo con un catálogo cambiado después de añadir la orden. Si las órdenes de dos entregables del mismo tipo comparten objetos, un cambio de horas aparece en los dos (CA-11). Todo E2 y el presupuesto de E3 se apoyan en esta pieza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3
- El `design.md` resuelve las dos notas «Pendiente de E1-H2» del README de E2 (el -0 y los importes no finitos de `format_amount`, y si el importe del entregable lo da el propio entregable), y se quitan del README. *(propia)*

### E2-H1.T2 - Guardar las órdenes y sus horas

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** las órdenes de cada entregable, con su código, descripción, tarifa y horas, se guardan y se recuperan, también tras un cierre forzado y en una base de datos anterior al cambio, donde los entregables que ya había se quedan sin órdenes. No cierra ningún criterio: contribuye a CA-1, CA-3, CA-4, CA-7, CA-9, CA-11, CA-12, CA-13 y CA-14. \
**Depende de:** E2-H1.T1 \
**Talla:** M. Una capa con patrón para la migración, la transacción y los dos repositorios; lo nuevo es un tercer nivel (encargo, entregable, orden), con más filas en cada guardado y en cada lectura. Como E1-H4.T2 (M) y mayor que E1-H5.T2 (S). \
**Riesgo:** alto \
**Nota de riesgo:** el id de un entregable cambia en cada guardado y se reutiliza: unas horas que no se borren antes pueden acabar en otro entregable sin ningún error; probar guardar, quitar un entregable y volver a guardar. Horas y tarifas van como texto (ADR-0012): una columna numérica pasaría por `float` sin que nada fallara; probar que 0,33 y 22,50 se releen exactos. Un fallo a mitad del guardado tiene que dejar entero lo anterior y llegar como `JobNotSavedError`. Comprobar que 500 encargos con entregables y órdenes siguen en 2 segundos o menos (RNF-6), y que guardar un encargo de 10 entregables con 12 órdenes no se come el segundo de RNF-5. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2
- El `design.md` decide si se activa `PRAGMA foreign_keys` (AR-2 de la revisión adversarial de E1-H4.T2), y las dos notas «Pendiente de E1-H4» se quitan del README de E2; la de los entregables sin órdenes, porque se decidió que se quedan sin ellas. *(propia)*

### E2-H1.T3 - Ver las órdenes de cada entregable

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** en la página del encargo, cada entregable muestra sus órdenes con código, descripción, horas, tarifa e importe, y su propio importe; los importes solo se leen. Cierra CA-1, CA-2, CA-7, CA-10. \
**Depende de:** E2-H1.T1; E2-H1.T2 (solo impide cerrar) \
**Talla:** M. Cuatro criterios, solo de mostrar; `Amount` y la lista de entregables ya existen; lo nuevo es la primera tabla de la página, con sus estados en el catálogo y la revisión manual. Menor que E1-H4.T4 (L), que además elegía del catálogo y guardaba. \
**Riesgo:** medio \
**Nota de riesgo:** las descripciones largas y cinco columnas, en 12 filas por entregable, pueden dar desplazamiento horizontal a 1366 px; se nota en `tests/browser` (C-UI-3), no en `tests/ui`. Con 10 entregables la página es muy larga: si se lee mal, es una pregunta para la guía de interfaz, no algo que se arregle en este ticket. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E2-H1.T4 - Escribir las horas

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** las horas de cada orden se escriben con la pieza base `HoursField`, con coma y con error en el campo si no son válidas, se guardan al salir del campo y recalculan los importes de la orden y del entregable. Cierra CA-3, CA-4, CA-5, CA-6, CA-8, CA-9, CA-11, CA-12, CA-13. \
**Depende de:** E2-H1.T3; E2-H1.T2 (solo impide cerrar) \
**Talla:** L. Nueve criterios, una pieza base nueva con sus estados que va a la guía, recalcular sin volver a dibujar los campos y revisión manual; guardar al salir del campo, el cierre forzado y el aviso ya tienen patrón. Comparable a E1-H4.T4 y E1-H5.T4 (L). \
**Riesgo:** medio \
**Nota de riesgo:** `Decimal("0.5")` acepta el punto: si se convierte el texto sin comprobar el formato, `0.5` entraría sin error contra CA-8; probar las cuatro entradas del criterio. Si al recalcular se vuelve a dibujar la fila, se pierde lo que se escribía en otra orden: probar a escribir en dos órdenes seguidas. Con dos pestañas, las horas siguen RNF-7 (vale el último cambio confirmado y no se deshacen las de otras órdenes); ningún criterio lo cubre, así que lleva un test de dos ventanas como el de E1-H3 (CA-11). Medir RNF-5: con 10 entregables de 12 órdenes, 1 segundo o menos hasta ver el importe. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E2-H1.T5 - Confirmar antes de quitar un entregable con horas

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** quitar un entregable con horas pide confirmación con la pieza base `ConfirmDialog`; si se cancela, sigue con sus horas, y uno sin horas se quita sin preguntar. Cierra CA-14. \
**Depende de:** E2-H1.T1; E2-H1.T2 y E2-H1.T4 (solo impiden cerrar: el recorrido a mano necesita escribir horas) \
**Talla:** S. Un criterio y una pieza base pequeña; el botón de quitar ya existe. Menor que E1-H4.T5 (M). \
**Riesgo:** bajo \
**Nota de riesgo:** mientras el diálogo está abierto, la otra pestaña puede quitar el entregable o borrarle las horas: al confirmar no debe fallar ni quitar otro; probarlo con dos pestañas. La respuesta del diálogo es asíncrona: si se quita el entregable antes de que llegue, cancelar no sirve; probar a cancelar. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E2-H1.T3 | E2-H1.T1, E2-H1.T2 |
| CA-2 | E2-H1.T3 | E2-H1.T1 |
| CA-3 | E2-H1.T4 | E2-H1.T1, E2-H1.T2, E2-H1.T3 |
| CA-4 | E2-H1.T4 | E2-H1.T1, E2-H1.T2, E2-H1.T3 |
| CA-5 | E2-H1.T4 | E2-H1.T1, E2-H1.T3 |
| CA-6 | E2-H1.T4 | E2-H1.T1, E2-H1.T3 |
| CA-7 | E2-H1.T3 | E2-H1.T2 |
| CA-8 | E2-H1.T4 | E2-H1.T1, E2-H1.T3 |
| CA-9 | E2-H1.T4 | E2-H1.T1, E2-H1.T2, E2-H1.T3 |
| CA-10 | E2-H1.T3 | — |
| CA-11 | E2-H1.T4 | E2-H1.T1, E2-H1.T2, E2-H1.T3 |
| CA-12 | E2-H1.T4 | E2-H1.T2, E2-H1.T3 |
| CA-13 | E2-H1.T4 | E2-H1.T2 |
| CA-14 | E2-H1.T5 | E2-H1.T1, E2-H1.T2 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E1-H4 - Elegir los entregables (entregada)"]) --> T1
  T1["E2-H1.T1 - Las órdenes de un entregable y sus importes"] --> T2["E2-H1.T2 - Guardar las órdenes y sus horas"]
  T1 --> T3["E2-H1.T3 - Ver las órdenes de cada entregable"]
  T3 --> T4["E2-H1.T4 - Escribir las horas"]
  T1 --> T5["E2-H1.T5 - Confirmar antes de quitar un entregable con horas"]
  T2 -.-> T3
  T2 -.-> T4
  T2 -.-> T5
  T4 -.-> T5
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E2-H1.T1 | E2-H1.T2, E2-H1.T3 y E2-H1.T5 no pueden empezar sin él, y su riesgo es alto | — |
| 2 | E2-H1.T2 | Riesgo alto; E2-H1.T3, E2-H1.T4 y E2-H1.T5 no se pueden cerrar sin él | E2-H1.T3 |
| 3 | E2-H1.T3 | Necesita E2-H1.T1; E2-H1.T4 no puede empezar sin él | E2-H1.T2 |
| 4 | E2-H1.T4 | Necesita E2-H1.T3; es el que más criterios cierra | E2-H1.T5 (hasta cerrar) |
| 5 | E2-H1.T5 | Para cerrarlo hay que poder escribir horas en pantalla (E2-H1.T4) | E2-H1.T4 |
