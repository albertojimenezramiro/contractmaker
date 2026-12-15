# E1-1 - Crear un encargo

**Épica**: E1 - Crear un encargo y elegir lo que incluye \
**Job**: JTBD-1 \
**RF**: RF-1, RF-2, RF-4, RF-43 · RNF-7

## Historia

**Como** diseñador que acaba de recibir la petición de un cliente, \
**quiero** dar de alta el encargo con lo que ya sé de él (el cliente, el proyecto, la fecha de comienzo si la tengo) y saber qué número de contrato le corresponde, \
**para** empezar a preparar la oferta cuanto antes.

## Criterios de aceptación

**CA-1 — El encargo se crea con los tres datos** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea un encargo con el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027 \
**ENTONCES** al crearlo ve el encargo con esos tres datos

**CA-2 — El diseñador ve el número que le corresponde al crearlo** \
**DADO** que no hay ningún encargo y es 2026 \
**CUANDO** el diseñador crea un encargo \
**ENTONCES** ve que le corresponde el número de contrato 20260025, sin tener que buscarlo

**CA-3 — Se puede crear solo con el cliente** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea un encargo solo con el cliente «Interiorismos García» \
**ENTONCES** el encargo se crea con el número 20260025, sin proyecto ni fecha de comienzo \
**Y** aparece en la lista de encargos

**CA-4 — Se puede crear sin ningún dato** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea un encargo sin cliente, sin proyecto y sin fecha de comienzo \
**ENTONCES** el encargo se crea con el número 20260025 y con los tres datos vacíos

**CA-5 — Un dato de solo espacios cuenta como vacío** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea un encargo con un cliente, un proyecto y una fecha de comienzo formados solo por espacios \
**ENTONCES** el encargo se crea con el número 20260025 y con los tres datos vacíos

**CA-6 — El correlativo sigue la serie dentro del año** \
**DADO** que existe el encargo 20260031 \
**CUANDO** el diseñador crea otro encargo en 2026 \
**ENTONCES** le corresponde el 20260032

**CA-7 — El correlativo no se reinicia al cambiar de año** \
**DADO** que existen los encargos 20260031 y 20260032 \
**CUANDO** el diseñador crea un encargo en 2027 \
**ENTONCES** le corresponde el 20270033

**CA-8 — El año es el de España** \
**DADO** que existe el encargo 20260032 \
**CUANDO** el diseñador crea un encargo el 01/01/2027 a las 00:30, hora de España \
**ENTONCES** le corresponde el 20270033

**CA-9 — El encargo se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de crear el encargo 20260025 de «Interiorismos García», con el proyecto «Reforma para baño estrecho» y la fecha 05/02/2027, y no ha hecho nada más \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo 20260025 sigue en la lista de encargos, con ese cliente y ese proyecto \
**Y** conserva la fecha de comienzo 05/02/2027

**CA-10 — Si no se puede guardar, se avisa** \
**DADO** que el directorio de datos no admite escritura \
**CUANDO** el diseñador crea un encargo de «Interiorismos García» \
**ENTONCES** ve un aviso en castellano de que el encargo no se ha guardado \
**Y** el encargo no aparece en la lista de encargos

**CA-11 — Dos encargos nunca comparten número** \
**DADO** que existe el encargo 20260040 y la herramienta está abierta en dos pestañas \
**CUANDO** el diseñador crea un encargo en cada pestaña \
**ENTONCES** uno recibe el 20260041 y el otro el 20260042

**CA-12 — Una fecha no válida no se acepta** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador intenta crear un encargo con la fecha de comienzo «31/02/2027», o con «mañana» \
**ENTONCES** ve un aviso en castellano de que la fecha no es válida \
**Y** el encargo no se crea hasta que corrige la fecha o la deja vacía

**CA-13 — Se acepta una fecha anterior a hoy** \
**DADO** que hoy es 12/12/2026 \
**CUANDO** el diseñador crea un encargo con la fecha de comienzo 01/12/2026 \
**ENTONCES** el encargo se crea con esa fecha, sin ningún aviso
