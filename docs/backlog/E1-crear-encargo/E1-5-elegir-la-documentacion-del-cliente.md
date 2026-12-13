# E1-5 - Elegir la documentación del cliente

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-2 \
**RF**: RF-12, RF-32 \
**Pendiente de incorporar al PRD**: H-46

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
