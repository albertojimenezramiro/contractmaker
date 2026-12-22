# E3-H3 - Tener el contrato ya firmado

**Épica**: E3 - Generar el contrato en PDF firmado \
**Job**: JTBD-1 \
**RF**: RF-30, RF-33 \
**Pendiente de incorporar al PRD**: H-69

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
