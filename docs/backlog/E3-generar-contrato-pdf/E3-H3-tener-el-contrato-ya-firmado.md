# E3-H3 - Tener el contrato ya firmado

**Épica**: E3 - Generar el contrato en PDF firmado \
**Job**: JTBD-1 \
**RF**: RF-30, RF-33

## Historia

**Como** diseñador que va a enviar el contrato al cliente, \
**quiero** que salga ya con mi firma, \
**para** enviarlo en cuanto lo genero y volver a los encargos que tengo contratados.

## Criterios de aceptación

**El encargo de referencia** es el de E3-H1, completo y no urgente.

**CA-1 — El contrato sale firmado sin configurar nada** \
**DADO** que la herramienta se ha arrancado de la forma documentada, sin configurar nada \
**CUANDO** el diseñador genera el contrato del encargo de referencia \
**ENTONCES** el PDF muestra la firma de ejemplo en el apartado «Conformidad», junto al nombre del diseñador y no junto al del cliente

**CA-2 — Con datos propios, sale la firma propia** \
**DADO** que el diseñador ha puesto sus datos y su `firma.png` en su directorio de configuración y ha reiniciado la herramienta \
**CUANDO** genera el contrato \
**ENTONCES** el PDF muestra su firma, y no la de ejemplo

**CA-3 — Con datos propios sin firma no se genera el contrato** \
**DADO** que el directorio de configuración del diseñador tiene sus datos, pero no `firma.png` \
**CUANDO** intenta generar el contrato \
**ENTONCES** no aparece ningún PDF, el encargo sigue «en preparación» y el aviso dice que falta `firma.png` y que, después de ponerla, hay que reiniciar la herramienta

**CA-4 — Con una firma que no es un PNG válido no se genera el contrato** \
**DADO** que la `firma.png` del diseñador está vacía, es un JPG con el nombre cambiado o es un PNG cortado a la mitad \
**CUANDO** intenta generar el contrato \
**ENTONCES** no aparece ningún PDF, el encargo sigue «en preparación» y el aviso dice que `firma.png` no es una imagen PNG válida y que, después de cambiarla, hay que reiniciar la herramienta

**CA-5 — Lo que falta en el encargo y lo que falla en la firma se dicen a la vez** \
**DADO** que falta `firma.png` y que el encargo no tiene documentación requerida \
**CUANDO** el diseñador intenta generar el contrato \
**ENTONCES** el mismo aviso nombra las dos cosas

**CA-6 — Una firma de cualquier tamaño cabe sin deformarse** \
**DADO** que la firma del diseñador mide 360 × 120, 4000 × 1000 o 600 × 1200 píxeles \
**CUANDO** genera el contrato \
**ENTONCES** la firma se ve entera y con sus proporciones, dentro de los márgenes y sin tapar ningún texto

**CA-7 — El apartado «Conformidad» no se parte entre dos páginas** \
**DADO** encargos de 1 a 10 entregables, todos con notas de 140 caracteres \
**CUANDO** el diseñador genera sus contratos \
**ENTONCES** en cada uno, el título «Conformidad», su texto, la firma y los nombres del cliente y del diseñador están en la misma página

**CA-8 — El contrato está listo en 10 segundos o menos** \
**DADO** un encargo completo con 10 entregables y 12 órdenes con horas en cada uno \
**CUANDO** el diseñador genera el contrato \
**ENTONCES** el PDF está en el directorio de salida en 10 segundos o menos

## Tickets

### E3-H3.T1 - No generar el contrato sin una firma válida

**Naturaleza:** Funcionalidad · **Capas:** Configuración, Dominio, Aplicación, Interfaz \
**Entrega:** si falta `firma.png` o no es un PNG válido, no se genera el contrato, y el aviso lo dice junto con lo que le falte al encargo; al arrancar, la herramienta avisa también de una firma no válida, como ya hace si falta. Cierra CA-3, CA-4, CA-5. \
**Depende de:** E3-H1.T6 \
**Talla:** M. Tres criterios y cuatro capas, con poco código en cada una; el aviso ya existe desde E3-H1.T6. Lo nuevo es validar el PNG, distinguir «falta» de «no es válida» y avisar al arrancar. Entre S y M, la mayor. Si validar el PNG pide una dependencia nueva, se añade la capa Entorno. \
**Riesgo:** alto \
**Nota de riesgo:** si se cuela una firma dañada, el contrato puede salir sin firma o con la firma cortada, y lo vería el cliente. Un PNG cortado a la mitad empieza como uno válido: mirar solo el principio del fichero no basta, hay que comprobarlo entero. Probar los tres casos de CA-4, y también que las firmas de CA-6 se aceptan. Varios tests actuales usan como firma un texto que no es un PNG y habrá que cambiarlos. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CFG-1, C-CFG-2 + C-DOM-1, C-DOM-2, C-DOM-3 + C-APP-1, C-APP-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- La nota «Pendiente de I0» (AR-6) se quita del README de E3. *(propia)*

### E3-H3.T2 - La firma en el apartado «Conformidad»

**Naturaleza:** Funcionalidad · **Capas:** Contrato \
**Entrega:** el contrato muestra la firma del diseñador junto a su nombre, entera y sin deformar, con todo el apartado en la misma página. Cierra CA-1, CA-2, CA-6, CA-7. \
**Depende de:** E3-H1.T2; E3-H1.T5 (solo impide cerrar: los criterios se comprueban generando el contrato desde la página); E3-H2.T1 (solo impide cerrar: el presupuesto va antes y mueve «Conformidad») \
**Talla:** M. Una capa y cuatro criterios. La plantilla, el CSS y las pruebas de maquetación llegan hechos de E3-H1.T2; lo nuevo es la imagen, sus límites de tamaño y mantener junto el apartado. Como E3-H2.T1 (M). Si el final del contrato no deja sitio para el apartado con una firma alta, pasa a L. \
**Riesgo:** medio \
**Nota de riesgo:** una firma deformada, recortada o encima de un texto no da ningún error: probar los tres tamaños de CA-6 y mirar los PDF. «Conformidad» solo se parte si cae cerca del final de una página, así que unos pocos casos pueden no provocarlo: probar de 1 a 10 entregables y comprobar que el test falla al quitar la regla de salto. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-CON-1, C-CON-2, C-CON-3
- Los tests de maquetación cubren el contrato completo que pide ADR-0023: de 1 a 10 entregables con notas de 140 caracteres, toda la documentación y nombres largos de cliente y de proyecto. *(propia)*

### E3-H3.T3 - Medir el contrato completo y recorrer la épica

**Naturaleza:** Verificación · **Capas:** Contrato \
**Entrega:** queda demostrado que el contrato completo cumple el tiempo y la presentación exigidos, y que la épica está terminada. Cierra CA-8. \
**Depende de:** E3-H3.T2, E3-H2.T1; E3-H3.T1 (solo impide cerrar: se mide el código definitivo) \
**Talla:** M. Un criterio y nada de código de producción, pero con un test de recorrido, tres mediciones y la revisión visual de los contratos de 1 a 10 entregables. No hay ningún ticket de Verificación con talla para comparar. Entre S y M, la mayor. \
**Riesgo:** bajo \
**Nota de riesgo:** el tiempo tiene mucho margen: las pruebas de ADR-0023 tardaron menos de 1 segundo, aunque con texto de relleno. Lo más probable es que la revisión visual encuentre un defecto de maquetación; en ese caso se abre un Bug, y la épica no se cierra hasta corregirlo. \
**Definición de terminado:** proyecto + N-VER-1, N-VER-2, N-VER-3 + C-CON-1, C-CON-2, C-CON-3
- Cumple N-FUN-3, aunque no sea de Funcionalidad: es el último ticket de la épica y añade el test que recorre su «Terminada cuando». *(propia)*
- En `docs/prd/mediciones-rnf.md` quedan RNF-5 (generar), la revisión visual de RNF-4 y la de RNF-10 en el PDF, que esa hoja dejaba para E1 a E3. *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E3-H3.T2 | — |
| CA-2 | E3-H3.T2 | — |
| CA-3 | E3-H3.T1 | — |
| CA-4 | E3-H3.T1 | — |
| CA-5 | E3-H3.T1 | — |
| CA-6 | E3-H3.T2 | — |
| CA-7 | E3-H3.T2 | — |
| CA-8 | E3-H3.T3 | E3-H3.T2 |

### Dependencias

```mermaid
flowchart LR
  H1T6(["E3-H1.T6 - Decir por qué no se puede generar"]) --> T1
  H1T2(["E3-H1.T2 - El contrato en PDF con el texto de la plantilla"]) --> T2
  H1T5(["E3-H1.T5 - Generar el contrato desde la página"]) -.-> T2
  H2T1(["E3-H2.T1 - El presupuesto en el contrato"]) -.-> T2
  H2T1 --> T3
  T1["E3-H3.T1 - No generar el contrato sin una firma válida"] -.-> T3
  T2["E3-H3.T2 - La firma en el apartado «Conformidad»"] --> T3
  T3["E3-H3.T3 - Medir el contrato completo y recorrer la épica"]
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E3-H3.T1 | Riesgo alto, y evita que salga un contrato con una firma que no vale | E3-H3.T2 |
| 2 | E3-H3.T2 | E3-H3.T3 no puede empezar sin él | E3-H3.T1 |
| 3 | E3-H3.T3 | Mide el contrato definitivo y cierra la épica | — |
