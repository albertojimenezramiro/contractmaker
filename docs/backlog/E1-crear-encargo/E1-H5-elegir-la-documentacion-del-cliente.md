# E1-H5 - Elegir la documentación del cliente

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-2 \
**RF**: RF-12, RF-32

## Historia

**Como** diseñador que sabe qué necesita del cliente para empezar, \
**quiero** indicar en el encargo qué documentación debe aportar, \
**para** que el contrato pida solo lo que aplica a este encargo.

## Criterios de aceptación

**CA-1 — Un tipo de documentación se añade desde el catálogo** \
**DADO** que el encargo 20260031 no pide ninguna documentación \
**CUANDO** el diseñador le añade «Plano arquitectónico ortogonal de planta…» \
**ENTONCES** el encargo pide ese documento

**CA-2 — Un tipo ya añadido no se puede añadir otra vez** \
**DADO** que el encargo 20260031 ya pide «Plano arquitectónico ortogonal de planta…» \
**CUANDO** el diseñador intenta añadirlo de nuevo \
**ENTONCES** no puede, y el encargo lo sigue pidiendo una sola vez

**CA-3 — Un tipo quitado deja de aparecer en el encargo** \
**DADO** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…» y «Plano arquitectónico ortogonal de alzado…» \
**CUANDO** el diseñador quita el de planta \
**ENTONCES** el encargo solo pide «Plano arquitectónico ortogonal de alzado…»

**CA-4 — Un tipo quitado se puede volver a añadir** \
**DADO** que el diseñador ha quitado «Plano arquitectónico ortogonal de planta…» del encargo 20260031 \
**CUANDO** lo vuelve a añadir \
**ENTONCES** el encargo lo pide de nuevo, una sola vez

**CA-5 — La documentación aparece en el orden del catálogo** \
**DADO** que el encargo 20260031 no pide ninguna documentación \
**CUANDO** el diseñador añade, por este orden, «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas», «Plano arquitectónico ortogonal de alzado…» y «Plano arquitectónico ortogonal de planta…» \
**ENTONCES** el encargo los muestra en el orden del catálogo: el plano de planta, el plano de alzado y los esquemas de puertas y ventanas

**CA-6 — El catálogo tiene los 6 tipos de documentación desde el primer arranque** \
**DADO** que la herramienta se arranca por primera vez, sin configurar nada \
**CUANDO** el diseñador va a elegir la documentación del encargo 20260031 \
**ENTONCES** puede elegir entre los 6 tipos de la plantilla, con la misma descripción completa que la plantilla y en su mismo orden: «Plano arquitectónico ortogonal de planta…», «Plano arquitectónico ortogonal de alzado…», «Detalle de los materiales utilizados para el suelo, paredes y techo…», «Detalle de forma, medidas, materiales y colores de elementos de fontanería…», «Esquemas acotados con las medidas, forma, materiales y colores de todo el mobiliario específico…» y «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas»

**CA-7 — Las descripciones se ven enteras** \
**DADO** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…», cuya descripción tiene 248 caracteres \
**CUANDO** el diseñador ve la documentación del encargo \
**ENTONCES** la descripción se ve entera, sin recortar

**CA-8 — La documentación elegida se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de añadir «Plano arquitectónico ortogonal de planta…» al encargo 20260031 \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo 20260031 sigue pidiendo ese documento

**CA-9 — Si no se puede guardar, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador añade un tipo de documentación al encargo 20260031 \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

## Tickets

### E1-H5.T1 - El encargo pide documentación

**Naturaleza:** Funcionalidad · **Capas:** Dominio \
**Entrega:** a un encargo se le añaden y se le quitan tipos de documentación; cada uno aparece como mucho una vez, en el orden que tenía en el catálogo al añadirse, y conserva la descripción que tenía en ese momento. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a todos menos a CA-6. \
**Depende de:** — \
**Talla:** S. Una capa y dos operaciones, con el patrón de los entregables; lo nuevo es no repetir y mantener el orden del catálogo. Menor que E1-H4.T1 (M), que abrió el patrón y tenía notas. \
**Riesgo:** medio \
**Nota de riesgo:** que el orden salga del catálogo actual y no del que había al añadir cada tipo. No se notaría mientras el catálogo no cambie: probarlo con un catálogo reordenado y con un tipo ya borrado. Si se reordena entre dos añadidos, dos documentos pueden tener la misma posición: fijar en el `design.md` un desempate estable. E1-H5.T2, E1-H5.T4 y la cláusula de documentación del contrato (E3) se apoyan en esta pieza. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3
- El glosario y el `README.md` (§3) dicen cómo se distinguen en el código el tipo de documentación del catálogo y el documento que pide un encargo; hoy `RequiredDocument` nombra los dos. *(propia)*

### E1-H5.T2 - Guardar la documentación elegida

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** la documentación del encargo y su orden se guardan y se recuperan, también tras un cierre forzado y en una base de datos anterior al cambio. No cierra ningún criterio, porque todos se comprueban en pantalla: contribuye a CA-1, CA-3, CA-4, CA-5, CA-8 y CA-9. \
**Depende de:** E1-H5.T1 \
**Talla:** S. Una capa; la migración, la transacción, el cierre forzado y los tests de los dos repositorios ya tienen patrón. Menor que E1-H4.T2 (M), que tuvo que rehacer la transacción. \
**Riesgo:** medio \
**Nota de riesgo:** que la documentación quede fuera de la transacción o de una de las dos lecturas, la de abrir un encargo y la de listarlos. Si la lista la omite, el encargo se abre sin ella y el siguiente guardado la borra sin avisar. Probar las dos lecturas, un fallo a mitad del guardado y que 500 encargos siguen en 2 segundos o menos (RNF-6). \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E1-H5.T3 - Los 6 tipos de documentación en el catálogo

**Naturaleza:** Funcionalidad · **Capas:** Configuración \
**Entrega:** el catálogo que trae la herramienta pasa de 2 a 6 tipos, con los textos y el orden de la plantilla, y un catálogo con una descripción de documentación repetida se rechaza al arrancar. No cierra ningún criterio: contribuye a CA-5 y a CA-6, que pide elegirlos en pantalla. \
**Depende de:** — \
**Talla:** S. Cuatro entradas más en un fichero que ya se carga, y una validación nueva con su mensaje. Algo mayor que E1-H4.T3 (XS), que solo añadía entradas. \
**Riesgo:** bajo \
**Nota de riesgo:** una errata en una descripción llegaría al contrato sin que nada fallara: comparar los 6 textos con la plantilla. Un catálogo propio con una descripción repetida, que hoy se acepta, dejará de arrancar: el mensaje tiene que decir cuál es. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CFG-1, C-CFG-2

### E1-H5.T4 - Elegir la documentación en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la página del encargo muestra la documentación que pide, con la descripción entera, o dice que no pide ninguna; permite añadir y quitar tipos, y avisa si no se puede guardar. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-6, CA-7, CA-8, CA-9. \
**Depende de:** E1-H5.T1; E1-H3 (entregada); E1-H5.T2 y E1-H5.T3 (solo impiden cerrar) \
**Talla:** L. Nueve criterios, un componente nuevo con sus estados, un patrón por decidir en la guía de interfaz y revisión manual; el guardado y el aviso ya existen. Entre M y L, la mayor: comparable a E1-H4.T4 (L). \
**Riesgo:** medio \
**Nota de riesgo:** que un documento que ya no está en el catálogo, o cuyo texto cambió, no se vea en la página aunque el encargo lo pida: solo se nota si se prueba con un catálogo cambiado. Que, con dos pestañas, añadir o quitar lo que ya se cambió en la otra falle o lo duplique: ningún criterio lo cubre, así que hay que probarlo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La guía de interfaz dice cómo se elige la documentación, con la aprobación del usuario: el patrón «Añadir desde el catálogo» no encaja tal cual, porque deja el tipo elegido para repetirlo y usa un nombre corto, y la documentación ni se repite ni lo tiene. *(propia)*
- Queda apuntado en el README de E3 que, con «PDF generado», la documentación no se puede añadir ni quitar desde la página. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E1-H5.T4 | E1-H5.T1, E1-H5.T2 |
| CA-2 | E1-H5.T4 | E1-H5.T1 |
| CA-3 | E1-H5.T4 | E1-H5.T1, E1-H5.T2 |
| CA-4 | E1-H5.T4 | E1-H5.T1, E1-H5.T2 |
| CA-5 | E1-H5.T4 | E1-H5.T1, E1-H5.T2, E1-H5.T3 |
| CA-6 | E1-H5.T4 | E1-H5.T3 |
| CA-7 | E1-H5.T4 | E1-H5.T1 |
| CA-8 | E1-H5.T4 | E1-H5.T1, E1-H5.T2 |
| CA-9 | E1-H5.T4 | E1-H5.T1, E1-H5.T2 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E1-H3 - Completar los datos del encargo (entregada)"]) --> T4
  T1["E1-H5.T1 - El encargo pide documentación"] --> T2["E1-H5.T2 - Guardar la documentación elegida"]
  T1 --> T4["E1-H5.T4 - Elegir la documentación en la página"]
  T2 -.-> T4
  T3["E1-H5.T3 - Los 6 tipos de documentación en el catálogo"] -.-> T4
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E1-H5.T1 | E1-H5.T2 y E1-H5.T4 no pueden empezar sin él | E1-H5.T3 |
| 2 | E1-H5.T2 | Más riesgo que E1-H5.T3; E1-H5.T4 no se puede cerrar sin él | E1-H5.T3, E1-H5.T4 |
| 3 | E1-H5.T3 | Pequeño e independiente; E1-H5.T4 no se puede cerrar sin él | E1-H5.T1, E1-H5.T2, E1-H5.T4 |
| 4 | E1-H5.T4 | Necesita E1-H5.T1; con E1-H5.T2 y E1-H5.T3 hechos, se cierra sin esperas | E1-H5.T2, E1-H5.T3 |
