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

## Tickets

### E1-H3.T1 - La página del encargo, que se abre desde la lista

**Naturaleza:** Funcionalidad · **Capas:** Interfaz, Aplicación \
**Entrega:** cada encargo de la lista se abre en su página, que muestra el número (sin poder cambiarlo), el cliente, el proyecto, la fecha de comienzo y el estado, con «← Encargos» para volver; estrena la pieza base `PageHeader`. Cierra CA-1, CA-8. \
**Depende de:** E1-H2 (entregada) \
**Talla:** M. Es la primera página con su propia ruta y el número en la dirección, sin patrón previo; estrena `PageHeader`; abrir un encargo pulsando una fila de `ui.table` no tiene patrón, porque las filas son datos y no componentes. Solo cierra dos criterios, y los dos se apoyan en lo que el dominio ya hace: menor que E1-1.3 y E1-H2.T2, que cerraban ocho. \
**Riesgo:** medio \
**Nota de riesgo:** que pulsar la fila no funcione con el teclado o choque con las celdas que tienen plantilla (`last_pdf`, `status`); se notaría en la revisión manual (C-UI-6), no en los tests. Decidir en el `design.md` cómo se abre una fila y probarlo con la fixture `user`. Que el catálogo de estados no pueda mostrar la página con un encargo fijo, porque `components.sh` todavía no tiene páginas con parámetros: comprobarlo pronto. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Al crear un encargo se abre su página, como pide la [guía de interfaz](../../interfaz.md) (§5, «Formularios»). *(propia)*

### E1-H3.T2 - El cliente y el proyecto se cambian en la página y se guardan al salir del campo

**Naturaleza:** Funcionalidad · **Capas:** Interfaz, Aplicación \
**Entrega:** el cliente y el proyecto se guardan solos al salir del campo; si no se pueden guardar, aparece el aviso en pantalla; dos pestañas con el mismo encargo no se pisan. Cierra CA-2, CA-4, CA-9, CA-10, CA-11. \
**Depende de:** E1-H3.T1 \
**Talla:** L. Cinco criterios y cuatro mecanismos con su test: guardar al salir del campo (la primera vez), el aviso de «no guardado», el cierre forzado y las dos pestañas. Hay patrón para el `Notice`, para simular un directorio sin escritura (`test_job_repository`), para el `SIGKILL` (`test_durability`) y para las dos pestañas (`test_open_jobs`), pero el patrón de guardado que salga de aquí lo heredan E1-H4, E1-H5 y E2. Entre M y L, la mayor. \
**Riesgo:** alto \
**Nota de riesgo:** que una pestaña pise a la otra sin que se note: la segunda pestaña sigue mostrando el cliente antiguo, y si el diseñador sale del campo sin tocarlo y la página guarda en cada salida, escribe el valor antiguo encima de la corrección de la primera. CA-11 no lo detecta, porque en él cada pestaña cambia un dato distinto. Guardar solo lo que el diseñador ha cambiado en ese campo, con un test de dos pestañas en el que una sale de un campo sin cambiarlo. Si guardar falla, el encargo, que comparten las pestañas, se queda con lo escrito: la lista y las demás pestañas lo muestran aunque no esté guardado, y se guarda en cuanto otro cambio se guarde bien. Se acepta así (decidido con el usuario el 19/12/2026). Como el patrón lo heredan las historias siguientes, comprobar en el `design.md` si hay que fijarlo en la guía de interfaz o en un ADR. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-APP-1, C-APP-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### E1-H3.T3 - La fecha de comienzo se cambia en la página

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la fecha de comienzo se escribe, se borra o se corrige en la página; una fecha que no existe muestra su error y se conserva la anterior; una fecha anterior a hoy se guarda sin aviso. Cierra CA-3, CA-5, CA-6, CA-7. \
**Depende de:** E1-H3.T1, E1-H3.T2 \
**Talla:** S. `DateField` (con `on_blur`), `parse_date` y el error debajo del campo ya existen en `NewJobForm`, y el guardado llega hecho de E1-H3.T2. Cuatro criterios con pocos casos; CA-7 no necesita reloj, porque no hay ninguna regla sobre hoy. Del tamaño de E1-H2.T1. \
**Riesgo:** medio \
**Nota de riesgo:** que una fecha elegida en el calendario no se guarde: elegir en el calendario no siempre hace salir del campo de texto, así que la pantalla mostraría la fecha y se perdería al cerrar, sin aviso. La guía dice que lo que se elige se guarda al elegir; probarlo eligiendo en el calendario y leyendo el repositorio. En CA-6, el campo conserva «31/02/2027» pero el encargo sigue con 05/02/2027: el test lo comprueba en el repositorio, no en el campo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E1-H3.T1 | — |
| CA-2 | E1-H3.T2 | E1-H3.T1 |
| CA-3 | E1-H3.T3 | E1-H3.T1, E1-H3.T2 |
| CA-4 | E1-H3.T2 | E1-H3.T1 |
| CA-5 | E1-H3.T3 | E1-H3.T1, E1-H3.T2 |
| CA-6 | E1-H3.T3 | E1-H3.T1 |
| CA-7 | E1-H3.T3 | E1-H3.T1 |
| CA-8 | E1-H3.T1 | — |
| CA-9 | E1-H3.T2 | E1-H3.T1 |
| CA-10 | E1-H3.T2 | E1-H3.T1 |
| CA-11 | E1-H3.T2 | E1-H3.T1 |

### Dependencias

```mermaid
flowchart LR
  EXT1(["E1-H2 - Ver la lista de encargos (entregada)"]) --> T1["E1-H3.T1 - La página del encargo, que se abre desde la lista"]
  T1 --> T2["E1-H3.T2 - El cliente y el proyecto se cambian en la página y se guardan al salir del campo"]
  T2 --> T3["E1-H3.T3 - La fecha de comienzo se cambia en la página"]
  T1 --> T3
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E1-H3.T1 | E1-H3.T2 y E1-H3.T3 no pueden empezar sin la página | — |
| 2 | E1-H3.T2 | El de más riesgo; monta el guardado que usa E1-H3.T3 | — |
| 3 | E1-H3.T3 | Reutiliza el guardado de E1-H3.T2 | — |
