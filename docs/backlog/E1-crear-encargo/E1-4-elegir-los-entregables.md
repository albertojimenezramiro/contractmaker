# E1-4 - Elegir los entregables

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-2 \
**RF**: RF-9, RF-10, RF-11, RF-32 \
**Pendiente de incorporar al PRD**: H-44, H-45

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
