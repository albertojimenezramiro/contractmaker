# E1-H4 - Elegir los entregables

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-2 \
**RF**: RF-9, RF-10, RF-11, RF-32

## Historia

**Como** diseñador que ya sabe qué imágenes pide el cliente, \
**quiero** incluir en el encargo los entregables del catálogo, distinguir con una nota los que son del mismo tipo y quitar los que sobren, \
**para** que la oferta recoja exactamente lo que voy a entregar.

## Criterios de aceptación

**CA-1 — Un entregable se añade eligiendo un tipo del catálogo** \
**DADO** que el encargo 20260031 no tiene entregables \
**CUANDO** el diseñador le añade un entregable de tipo «Perspectiva peatonal interior» \
**ENTONCES** el encargo muestra un entregable «Perspectiva peatonal interior», sin nota

**CA-2 — El mismo tipo se puede añadir varias veces** \
**DADO** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior» \
**CUANDO** el diseñador añade otro entregable del mismo tipo \
**ENTONCES** el encargo muestra dos entregables «Perspectiva peatonal interior» distintos

**CA-3 — Cada entregable conserva su propia nota** \
**DADO** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior» \
**CUANDO** el diseñador escribe la nota «Vista de zona de baño» en el primero y «Vista de zona privada» en el segundo \
**ENTONCES** al volver a abrir el encargo, cada entregable muestra su nota

**CA-4 — Un entregable puede quedarse sin nota, y una nota de solo espacios cuenta como ninguna** \
**DADO** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior» \
**CUANDO** el diseñador no escribe nota en el primero y escribe solo espacios en el segundo \
**ENTONCES** al volver a abrir el encargo, los dos entregables aparecen sin nota

**CA-5 — La nota admite 140 caracteres, y ni uno más** \
**DADO** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior» \
**CUANDO** el diseñador escribe una nota de 140 caracteres e intenta escribir uno más \
**ENTONCES** la nota se queda con los 140 caracteres, enteros, y el carácter 141 no se escribe

**CA-6 — Al quitar un entregable, solo se va ese** \
**DADO** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior», uno con la nota «Vista de zona de baño» y otro con «Vista de zona privada» \
**CUANDO** el diseñador quita el de «Vista de zona de baño» \
**ENTONCES** el encargo muestra solo el entregable «Perspectiva peatonal interior» con la nota «Vista de zona privada»

**CA-7 — El catálogo tiene los 8 tipos de entregable desde el primer arranque** \
**DADO** que la herramienta se arranca por primera vez, sin configurar nada \
**CUANDO** el diseñador va a añadir un entregable al encargo 20260031 \
**ENTONCES** puede elegir entre estos 8 tipos, cada uno con su descripción completa de la plantilla: «Perspectiva peatonal exterior», «Perspectiva peatonal interior», «Perspectiva peatonal interior con iluminación diurna», «Perspectiva peatonal interior con iluminación artificial nocturna», «Perspectiva peatonal interior con iluminación diurna y artificial», «Perspectiva peatonal exterior con iluminación diurna», «Perspectiva peatonal exterior con iluminación nocturna» y «Perspectiva de planta con corte superior» \
**Y** la descripción de la «Perspectiva peatonal interior con iluminación artificial nocturna» dice «*.JPG», como las demás

**CA-8 — Los entregables aparecen en el orden en que se añaden** \
**DADO** que el encargo 20260031 no tiene entregables \
**CUANDO** el diseñador añade, por este orden, «Perspectiva peatonal exterior», «Perspectiva de planta con corte superior» y «Perspectiva peatonal interior» \
**ENTONCES** el encargo los muestra en ese mismo orden

**CA-9 — Los entregables y sus notas se conservan aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha añadido al encargo 20260031 un entregable «Perspectiva peatonal interior», ha escrito la nota «Vista de zona de baño» y ha pasado a otra cosa \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo 20260031 tiene el entregable «Perspectiva peatonal interior» con la nota «Vista de zona de baño»

**CA-10 — Si no se puede guardar, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador añade un entregable al encargo 20260031 \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

## Tickets

### E1-H4.T1 - El encargo tiene entregables, con su nota

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** a un encargo se le añaden entregables de un tipo del catálogo, en orden y repitiendo tipo; cada uno conserva sus textos del catálogo y su nota, y se puede quitar sin afectar a los demás. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a todos menos a CA-7. \
**Depende de:** — \
**Talla:** M. Una sola capa, pero es la primera vez que un encargo contiene otros objetos; tres operaciones (añadir, anotar y quitar), el límite de la nota y el bloqueo con «PDF generado». Mayor que E1-H2.T1 (S), que solo añadía dos datos derivados. \
**Riesgo:** medio \
**Nota de riesgo:** que dos entregables del mismo tipo y sin nota no se distingan, y se anote o se quite el que no es. No se notaría con tipos distintos: probarlo con dos iguales. E1-H4.T2, E1-H4.T4, E1-H4.T5 y toda E2 se apoyan en esta pieza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3
- Queda apuntado en el README de E2 que los entregables creados en E1 no tienen órdenes habituales (RF-41), para decidir allí qué se hace con ellos. *(propia)*

### E1-H4.T2 - Guardar los entregables

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** los entregables, su orden y sus notas se guardan y se recuperan, también tras un cierre forzado y en una base de datos anterior al cambio. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a todos menos a CA-5 y CA-7. \
**Depende de:** E1-H4.T1 \
**Talla:** M. Una capa, con los tests del repositorio, la migración y el cierre forzado ya montados; lo nuevo es que el encargo deja de caber en una sola fila. Mayor que E1-1.2 (S), que solo añadía un dato. \
**Riesgo:** alto \
**Nota de riesgo:** hoy cada guardado es una sola sentencia y por eso es atómico; con entregables serán varias. Si no van en la misma transacción, un cierre o un fallo a medias puede perder entregables sin avisar. Provocar un fallo a mitad del guardado y comprobar que queda lo anterior entero y que llega como `JobNotSavedError`. Si el repositorio en memoria comparte los entregables en vez de copiarlos, los tests pasarían sin haber guardado. La lista carga más datos: comprobar que 500 encargos con entregables siguen en 2 segundos o menos (RNF-6). \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E1-H4.T3 - Los 8 tipos de entregable en el catálogo

**Naturaleza:** Funcionalidad · **Capas:** Configuración \
**Entrega:** el catálogo que trae la herramienta pasa de 1 a 8 tipos, con los textos de la plantilla y la errata «*JPG» corregida. No cierra ningún criterio: contribuye a CA-7, que pide elegirlos en pantalla. \
**Depende de:** — \
**Talla:** XS. Siete entradas más en un fichero que ya se carga y se valida, y sus tests; el más pequeño hasta ahora. \
**Riesgo:** bajo \
**Nota de riesgo:** una errata en una descripción llegaría al contrato sin que nada fallara. Comparar los 8 textos con la plantilla, salvo la corrección de «*.JPG». \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CFG-1, C-CFG-2

### E1-H4.T4 - Añadir y ver los entregables en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz, Aplicación \
**Entrega:** la página del encargo muestra sus entregables, o dice que no tiene, y permite añadir uno del catálogo, con la descripción completa del tipo a la vista al elegirlo y con aviso si no se puede guardar. Cierra CA-1, CA-2, CA-7, CA-8, CA-10. \
**Depende de:** E1-H4.T1; E1-H3 (entregada); E1-H4.T2 y E1-H4.T3 (solo impiden cerrar) \
**Talla:** L. Cinco criterios; un componente nuevo con sus estados; es la primera vez que el catálogo llega a una página y se elige de él; requiere revisión manual. Comparable a E1-H3.T2 (L). \
**Riesgo:** medio \
**Nota de riesgo:** el aviso de «no guardado» y su reintento viven hoy en el formulario de datos. Si los entregables tienen el suyo aparte, uno puede seguir a la vista cuando el otro ya lo ha guardado todo: probar un fallo en una parte y un guardado correcto en la otra. El patrón de añadir desde el catálogo lo heredará E1-H5: ver en el `design.md` si debe ir a la guía de interfaz. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1, C-APP-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Queda apuntado en el README de E3 que, con «PDF generado», los entregables no se pueden añadir, quitar ni anotar desde la página. *(propia)*

### E1-H4.T5 - Escribir la nota y quitar un entregable

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la nota de cada entregable se escribe en la página, se guarda al salir del campo y no pasa de 140 caracteres; y cada entregable se puede quitar. Cierra CA-3, CA-4, CA-5, CA-6, CA-9. \
**Depende de:** E1-H4.T4; E1-H4.T2 (solo impide cerrar) \
**Talla:** M. También cierra cinco criterios, pero ya hay patrón para guardar al salir del campo, para el cierre forzado y para las dos pestañas; lo nuevo son las filas que se editan y se quitan. Menor que E1-H3.T2 (L), que creó ese patrón. \
**Riesgo:** medio \
**Nota de riesgo:** que, con dos pestañas, se anote en una un entregable ya quitado en la otra: podría fallar sin avisar o cambiar otro entregable. Ningún criterio lo cubre, así que hay que probarlo. Que al quitar uno se pierda la nota recién escrita en otro. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- En la guía de interfaz, la «Primera vez» de `ConfirmDialog` pasa de E1-H4 a E2, porque solo se pide confirmación al quitar un entregable con horas. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E1-H4.T4 | E1-H4.T1, E1-H4.T2 |
| CA-2 | E1-H4.T4 | E1-H4.T1, E1-H4.T2 |
| CA-3 | E1-H4.T5 | E1-H4.T1, E1-H4.T2, E1-H4.T4 |
| CA-4 | E1-H4.T5 | E1-H4.T1, E1-H4.T2, E1-H4.T4 |
| CA-5 | E1-H4.T5 | E1-H4.T1, E1-H4.T4 |
| CA-6 | E1-H4.T5 | E1-H4.T1, E1-H4.T2, E1-H4.T4 |
| CA-7 | E1-H4.T4 | E1-H4.T3 |
| CA-8 | E1-H4.T4 | E1-H4.T1, E1-H4.T2 |
| CA-9 | E1-H4.T5 | E1-H4.T1, E1-H4.T2, E1-H4.T4 |
| CA-10 | E1-H4.T4 | E1-H4.T1, E1-H4.T2 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E1-H3 - Completar los datos del encargo (entregada)"]) --> T4
  T1["E1-H4.T1 - El encargo tiene entregables, con su nota"] --> T2["E1-H4.T2 - Guardar los entregables"]
  T1 --> T4["E1-H4.T4 - Añadir y ver los entregables en la página"]
  T3["E1-H4.T3 - Los 8 tipos de entregable en el catálogo"] -.-> T4
  T2 -.-> T4
  T4 --> T5["E1-H4.T5 - Escribir la nota y quitar un entregable"]
  T2 -.-> T5
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E1-H4.T1 | E1-H4.T2 y E1-H4.T4 no pueden empezar sin él | E1-H4.T3 |
| 2 | E1-H4.T2 | El de más riesgo; E1-H4.T4 y E1-H4.T5 no se pueden cerrar sin él | E1-H4.T3, E1-H4.T4 |
| 3 | E1-H4.T3 | Pequeño e independiente; E1-H4.T4 no se puede cerrar sin él | E1-H4.T1, E1-H4.T2, E1-H4.T4 |
| 4 | E1-H4.T4 | Necesita E1-H4.T1; con E1-H4.T2 y E1-H4.T3 hechos, se cierra sin esperas | E1-H4.T2, E1-H4.T3 |
| 5 | E1-H4.T5 | Necesita la lista de entregables de E1-H4.T4 | — |
