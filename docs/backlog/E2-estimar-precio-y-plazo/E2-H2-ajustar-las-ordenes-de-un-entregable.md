# E2-H2 - Ajustar las órdenes de un entregable

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-14, RF-42

## Historia

**Como** diseñador que estima un entregable cuyo trabajo no coincide con sus órdenes habituales, \
**quiero** quitar las órdenes que no se necesitan y añadir cualquier otra del catálogo, sea de la categoría que sea, \
**para** que el precio cubra el trabajo real, también el que no es un entregable, como la maqueta.

## Criterios de aceptación

**CA-1 — A un entregable se le cargan órdenes de otras categorías** \
**DADO** que una «Perspectiva peatonal interior» del encargo 20260031 tiene las horas de la «Perspectiva frontal desde la puerta 4K» del contrato 20240024 (1 h en la 140-100, 0,3 en la 140-102, 0,3 en la 140-103, 0,2 en la 140-104, 0,5 en la 140-105, 0,7 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111) e importa 137,40 € \
**CUANDO** el diseñador le añade la 130-100 con 0,1 horas, la 130-102 con 0,2 y la 150-102 con 0,7 \
**ENTONCES** esas órdenes muestran 2,20 €, 4,40 € y 15,40 €, y el entregable pasa a 159,40 €

**CA-2 — Una orden añadida entra sin horas, con la descripción y la tarifa del catálogo** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida \
**CUANDO** el diseñador le añade la 150-102 \
**ENTONCES** el entregable muestra la 150-102 «Modelado mobiliario – Modelado ortogonal», sin horas, a 22,00 €/h y con 0,00 €

**CA-3 — Las órdenes de un entregable van en el orden del catálogo** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con sus órdenes habituales \
**CUANDO** el diseñador le añade la 150-102 y, después, la 130-102 \
**ENTONCES** el entregable muestra primero la 130-102, después de la 140-100 a la 140-111 y, al final, la 150-102

**CA-4 — Se puede elegir cualquiera de las 29 órdenes del catálogo, agrupadas en sus 7 categorías** \
**DADO** que la herramienta se arranca por primera vez, sin configurar nada \
**CUANDO** el diseñador va a añadir una orden a un entregable del encargo 20260031 \
**ENTONCES** puede elegir entre las 29 órdenes de la plantilla de presupuesto, agrupadas en las categorías 100, 110, 120, 130, 140, 150 y 160, cada una con el código, la descripción y la tarifa de la plantilla

**CA-5 — Una categoría no se puede estimar** \
**DADO** que el encargo 20260031 tiene un entregable \
**CUANDO** el diseñador intenta añadirle la 140 «Imagen estática, render» \
**ENTONCES** no puede: solo se añaden órdenes

**CA-6 — Una orden no puede estar dos veces en el mismo entregable** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 140-110 y a la segunda se le ha quitado \
**CUANDO** el diseñador intenta añadir la 140-110 a cada una \
**ENTONCES** a la primera no puede añadírsela otra vez, y a la segunda sí

**CA-7 — Al quitar una orden desaparecen sus horas y su importe, sin pedir confirmación** \
**DADO** que un entregable del encargo 20260031 tiene la 140-109 con 0,2 horas a 22 €/h \
**CUANDO** el diseñador quita la 140-109 \
**ENTONCES** la orden desaparece del entregable sin que se pida confirmación, y el importe del entregable baja 4,40 €

**CA-8 — Una orden quitada se puede volver a añadir, sin horas y en su sitio** \
**DADO** que al entregable del encargo 20260031 se le ha quitado la 140-109, que tenía 0,2 horas \
**CUANDO** el diseñador la vuelve a añadir \
**ENTONCES** aparece entre la 140-108 y la 140-110, sin horas y con 0,00 €

**CA-9 — Un entregable puede quedarse sin órdenes** \
**DADO** que un entregable del encargo 20260031 tiene órdenes con horas \
**CUANDO** el diseñador quita todas sus órdenes \
**ENTONCES** el entregable sigue en el encargo, sin órdenes, con un importe de 0,00 € y sin horas \
**Y** se le pueden volver a añadir órdenes

**CA-10 — Las órdenes añadidas y quitadas se conservan aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha añadido la 130-102 con 0,2 horas a un entregable del encargo 20260031, le ha quitado la 140-109 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el entregable tiene la 130-102 con 0,2 horas y no tiene la 140-109

**CA-11 — Una orden que ya no está en ningún entregable vuelve a entrar con la tarifa del catálogo** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», las dos con la 140-109 a 22,00 €/h \
**CUANDO** el diseñador quita la 140-109 de la primera, la tarifa de la 140-109 se cambia a 25,00 €/h en el fichero del catálogo, se reinicia la herramienta y el diseñador vuelve a añadir la 140-109 a la primera \
**ENTONCES** la 140-109 de la primera entra a 22,00 €/h, porque la segunda la conserva \
**Y** si después la quita de las dos y la vuelve a añadir a una, entra a 25,00 €/h

## Tickets

### E2-H2.T1 - Añadir y quitar órdenes de un entregable

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** a un entregable se le añade cualquier orden del catálogo, sin horas y en su sitio según el orden del catálogo, con la descripción y la tarifa fijadas en el encargo o, si ningún entregable la tiene ya, las del catálogo (RF-39); una orden que ya tiene no se añade otra vez; se quita una orden con sus horas, y el entregable puede quedarse sin ninguna. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1, CA-2, CA-3 y CA-6 a CA-11. \
**Depende de:** E2-H1.T1 \
**Talla:** S. Una capa, con el patrón de `set_hours` de E2-H1; las órdenes fijadas salen de las líneas, así que olvidarlas no pide código propio. Lo nuevo es añadir con su posición en el catálogo, rechazar la repetida y quitar. Como E1-H5.T1 (S); E2-H1.T1 (M) creció con los hallazgos R-1 y R-2 de su revisión. \
**Riesgo:** medio \
**Nota de riesgo:** que al volver a añadir una orden se tome la del catálogo aunque otro entregable la tenga fijada, o al revés: no se nota hasta que el catálogo cambia, y lo prueba CA-11. Que una orden vuelva a entrar con la posición que tenía y no con la del catálogo actual. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3

### E2-H2.T2 - Las 29 órdenes de la plantilla en el catálogo

**Naturaleza:** Funcionalidad · **Capas:** Configuración \
**Entrega:** el catálogo que trae la herramienta pasa de 1 categoría con 12 órdenes a las 7 categorías y 29 órdenes de la plantilla de presupuesto, con sus códigos, descripciones y tarifas, y la 110-101 para «Presupuestos – presupuesto para futuro cliente» (H-57). No cierra ningún criterio: contribuye a CA-1, CA-2 y CA-4, que se comprueban en pantalla. \
**Depende de:** — \
**Talla:** S. 17 órdenes y 6 categorías más en un fichero que ya se carga y se valida, y la corrección de H-57. Algo mayor que E1-H4.T3 (XS) por el número de textos que comparar. \
**Riesgo:** bajo \
**Nota de riesgo:** una errata en una descripción o una tarifa llegaría al contrato sin que nada fallara: comparar las 29 con la plantilla, salvo el código 110-101. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CFG-1, C-CFG-2

### E2-H2.T3 - Añadir una orden en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** cada entregable permite elegir una orden del catálogo, agrupada en su categoría, con código, descripción y tarifa, y añadirla; las categorías no se pueden elegir, y una orden que el entregable ya tiene no se puede añadir. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6. \
**Depende de:** E2-H2.T1; E2-H1.T3 y E2-H1.T4 (las filas de las órdenes y sus horas); E2-H2.T2 (solo impide cerrar) \
**Talla:** L. Seis criterios; un selector nuevo en cada entregable, con las órdenes agrupadas por categoría, las categorías sin poder elegirse y las ya puestas deshabilitadas; un patrón para la guía de interfaz y revisión manual. NiceGUI no trae un selector agrupado: hay que montarlo sobre el de Quasar. Como E1-H4.T4 (L). \
**Riesgo:** medio \
**Nota de riesgo:** que el selector deje elegir una categoría o una orden ya puesta. Con dos pestañas, que añadir la misma orden en las dos falle sin avisar o la duplique: ningún criterio lo cubre, así que lleva un test de dos ventanas (README de E2). Si el selector agrupado no sale con Quasar, el ticket pasa a XL: probarlo al empezar y, si hace falta un componente propio, separarlo en un ticket aparte. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E2-H2.T4 - Quitar una orden en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** cada orden de un entregable se puede quitar con una sola acción, sin confirmación, y se guarda; un entregable sin órdenes sigue en el encargo y admite órdenes nuevas. Cierra CA-7, CA-8, CA-9, CA-10, CA-11. \
**Depende de:** E2-H2.T1; E2-H1.T3; E2-H2.T3 (solo impide cerrar: CA-8 a CA-11 vuelven a añadir órdenes) \
**Talla:** M. Cinco criterios, pero quitar filas sin repintar las demás ya tiene patrón (quitar un entregable), como el cierre forzado y las dos pestañas. Como E1-H4.T5 (M). \
**Riesgo:** medio \
**Nota de riesgo:** con dos pestañas, que una quite una orden mientras la otra escribe sus horas: al salir del campo no debe fallar ni cambiar otra orden. Que al quitar una fila se pierdan las horas que se estaban escribiendo en otra. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E2-H2.T3 | E2-H2.T1, E2-H2.T2 |
| CA-2 | E2-H2.T3 | E2-H2.T1, E2-H2.T2 |
| CA-3 | E2-H2.T3 | E2-H2.T1 |
| CA-4 | E2-H2.T3 | E2-H2.T2 |
| CA-5 | E2-H2.T3 | — |
| CA-6 | E2-H2.T3 | E2-H2.T1 |
| CA-7 | E2-H2.T4 | E2-H2.T1 |
| CA-8 | E2-H2.T4 | E2-H2.T1, E2-H2.T3 |
| CA-9 | E2-H2.T4 | E2-H2.T1, E2-H2.T3 |
| CA-10 | E2-H2.T4 | E2-H2.T1, E2-H2.T3, E2-H1.T2 |
| CA-11 | E2-H2.T4 | E2-H2.T1, E2-H2.T3 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E2-H1 - Estimar las órdenes habituales de un entregable"]) --> T1
  EXT1 --> T3
  EXT1 --> T4
  T1["E2-H2.T1 - Añadir y quitar órdenes de un entregable"] --> T3["E2-H2.T3 - Añadir una orden en la página"]
  T1 --> T4["E2-H2.T4 - Quitar una orden en la página"]
  T2["E2-H2.T2 - Las 29 órdenes de la plantilla en el catálogo"] -.-> T3
  T3 -.-> T4
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E2-H2.T1 | E2-H2.T3 y E2-H2.T4 no pueden empezar sin él | E2-H2.T2 |
| 2 | E2-H2.T2 | Pequeño e independiente; el único que puede empezar antes de fusionar E2-H1 | E2-H2.T1, E2-H2.T3 |
| 3 | E2-H2.T3 | Necesita E2-H2.T1; el de más riesgo de la interfaz | E2-H2.T2 |
| 4 | E2-H2.T4 | Para cerrarlo hay que poder añadir órdenes en pantalla (E2-H2.T3) | — |
