# E1-H3 - Completar los datos del encargo

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-1 \
**RF**: RF-7 (en parte), RF-1, RF-43

## Historia

**Como** diseñador que vuelve a un encargo a medio preparar, \
**quiero** abrirlo y completar o corregir su cliente, su proyecto y su fecha de comienzo, \
**para** tener la oferta lista sin tener que crear el encargo de nuevo.

## Criterios de aceptación

**CA-1 — Un encargo se abre desde la lista y muestra sus datos** \
**DADO** que existe el encargo 20260031 de «Interiorismos García», sin proyecto y sin fecha de comienzo \
**CUANDO** el diseñador lo abre desde la lista de encargos \
**ENTONCES** ve su número 20260031, el cliente «Interiorismos García», el proyecto y la fecha de comienzo vacíos, y el estado «en preparación»

**CA-2 — Un dato se completa o se corrige, y el cambio se ve en la lista** \
**DADO** que el encargo 20260031 tiene el cliente «Interiorismos Garcia» y no tiene proyecto \
**CUANDO** el diseñador lo abre, corrige el cliente a «Interiorismos García» y escribe el proyecto «Reforma para baño estrecho» \
**ENTONCES** la lista de encargos muestra el 20260031 con el cliente «Interiorismos García» y el proyecto «Reforma para baño estrecho»

**CA-3 — Un dato se puede dejar vacío** \
**DADO** que el encargo 20260031 tiene el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027 \
**CUANDO** el diseñador borra el proyecto y la fecha de comienzo \
**ENTONCES** al volver a abrir el encargo, el proyecto y la fecha de comienzo están vacíos

**CA-4 — Un dato cambiado a solo espacios cuenta como vacío** \
**DADO** que el encargo 20260031 tiene el cliente «Interiorismos García» \
**CUANDO** el diseñador cambia el cliente a un texto formado solo por espacios \
**ENTONCES** al volver a abrir el encargo, el cliente está vacío

**CA-5 — La fecha de comienzo se completa cuando ya se conoce** \
**DADO** que el encargo 20260031 no tiene fecha de comienzo \
**CUANDO** el diseñador escribe la fecha de comienzo 05/02/2027 \
**ENTONCES** al volver a abrir el encargo, su fecha de comienzo es 05/02/2027

**CA-6 — Una fecha no válida no se acepta y se conserva la anterior** \
**DADO** que el encargo 20260031 tiene la fecha de comienzo 05/02/2027 \
**CUANDO** el diseñador intenta cambiarla a «31/02/2027» \
**ENTONCES** ve un aviso en castellano de que la fecha no es válida \
**Y** al volver a abrir el encargo, su fecha de comienzo sigue siendo 05/02/2027

**CA-7 — Se acepta una fecha anterior a hoy** \
**DADO** que hoy es 13/12/2026 y el encargo 20260031 no tiene fecha de comienzo \
**CUANDO** el diseñador escribe la fecha de comienzo 01/12/2026 \
**ENTONCES** la fecha se guarda, sin ningún aviso

**CA-8 — El número de contrato no se puede cambiar** \
**DADO** que el diseñador tiene abierto el encargo 20260031 \
**CUANDO** quiere cambiar su número de contrato \
**ENTONCES** ve el número 20260031, pero no puede cambiarlo

**CA-9 — Un cambio se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha cambiado el proyecto del encargo 20260031 a «Reforma para baño estrecho» y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo 20260031 tiene el proyecto «Reforma para baño estrecho»

**CA-10 — Si no se puede guardar un cambio, se avisa** \
**DADO** que el encargo 20260031 tiene el cliente «Interiorismos García» y el directorio de datos no admite escritura \
**CUANDO** el diseñador cambia el cliente a «Estudio Martín» \
**ENTONCES** ve un aviso en castellano de que el cambio no se ha guardado

**CA-11 — Dos pestañas con el mismo encargo no se pisan** \
**DADO** que el encargo 20260031 está abierto en dos pestañas \
**CUANDO** el diseñador cambia el cliente en una pestaña y el proyecto en la otra \
**ENTONCES** al volver a abrir el encargo se ven los dos cambios
