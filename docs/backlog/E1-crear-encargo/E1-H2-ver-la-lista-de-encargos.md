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
