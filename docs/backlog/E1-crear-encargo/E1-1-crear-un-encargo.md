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

## Tickets

### E1-1.1 - El encargo nace con cliente, proyecto y fecha de comienzo

**Naturaleza:** Funcionalidad · **Capas:** Dominio, Aplicación \
**Entrega:** el encargo tiene fecha de comienzo, un dato de solo espacios cuenta como vacío, una fecha que no existe se rechaza, y se crea con los tres datos a la vez; el contrato del repositorio declara el error de encargo no guardado (`JobNotSavedError`); los criterios de numeración, que ya se cumplen, quedan enlazados a sus scenarios y tests. Cierra CA-6, CA-7, CA-8, CA-11. \
**Depende de:** — \
**Talla:** M. Ancla de la historia: dos capas con patrón previo (el encargo y `OpenJobs`), tres reglas nuevas y cuatro criterios ya cumplidos que solo hay que enlazar; sin decisiones pendientes. \
**Riesgo:** medio \
**Nota de riesgo:** que «05/02/2027» se lea como 2 de mayo. Sería un error silencioso: la fecha es válida, nadie lo nota, y más adelante movería los plazos del contrato (RF-18, RF-19). Probar días menores y mayores que 12 (05/02 y 13/02) y el 29/02 de un año no bisiesto. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DOM-1, C-DOM-2, C-DOM-3 + C-APP-1, C-APP-2

### E1-1.2 - Guardar la fecha de comienzo

**Naturaleza:** Funcionalidad · **Capas:** Persistencia \
**Entrega:** la fecha de comienzo se guarda y se recupera, también tras un cierre forzado y en una base de datos que ya existía antes del cambio; y un fallo de SQLite al crear o guardar un encargo llega como `JobNotSavedError`, sin el detalle técnico. Cierra CA-9. \
**Depende de:** E1-1.1 \
**Talla:** S. Una capa; es la primera migración real, pero el esquema versionado, la copia previa y los tests parametrizados del repositorio ya existen. \
**Riesgo:** medio \
**Nota de riesgo:** que la fecha se guarde al crear y no al guardar un cambio, o al revés. No se notaría hasta reiniciar. Cubrirlo con el test de cierre forzado con la fecha y con los tests del repositorio para crear y para guardar. La migración es difícil de deshacer, pero aún no hay encargos reales. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-DAT-1, C-DAT-2

### E1-1.3 - Crear el encargo con los tres datos desde la pantalla

**Naturaleza:** Funcionalidad · **Capas:** Interfaz \
**Entrega:** la pantalla pide cliente, proyecto y fecha de comienzo, enseña el encargo creado con su número, y avisa en castellano de una fecha no válida y de que el encargo no se ha guardado; y activa en la aplicación el tema de la guía de interfaz. Cierra CA-1, CA-2, CA-3, CA-4, CA-5, CA-10, CA-12, CA-13. \
**Depende de:** E1-1.1; E1-1.4; E1-1.2 (solo impide cerrar) \
**Talla:** L. Ocho criterios; tres comportamientos nuevos en pantalla (el encargo creado y dos avisos); el aviso de guardado exige simular un directorio sin escritura; sin patrón previo; tres comprobaciones manuales en su definición de terminado. La guía fija la fecha con calendario (`DateField`) y estrena dos piezas base, `DateField` y `Notice`. \
**Riesgo:** medio \
**Nota de riesgo:** que un fallo al guardar deje el formulario como si hubiera ido bien (AR-5): probar el directorio sin escritura. Que al activar el tema cambie algo que los tests de interfaz no ven: pasar C-UI-6 sobre todos los estados del catálogo. \
**Definición de terminado:** proyecto + N-FUN-1, N-FUN-2 + C-UI-1, C-UI-2, C-UI-3, C-UI-4, C-UI-5, C-UI-6
- Se quita del README de E1 la nota «Pendiente de I0» de AR-5, que recoge CA-10. *(propia)*

### E1-1.4 - Tema y catálogo de estados

**Naturaleza:** Habilitador · **Capas:** Interfaz, Entorno \
**Entrega:** el tema de la [guía de interfaz](../../interfaz.md) en `ui/theme.py` (paleta, colores semánticos y aspecto por defecto) y el test que prohíbe colores literales fuera de él; el catálogo de estados (`dev/component_catalog.py`), que se arranca con `./components.sh` y muestra con el tema los estados de `HomePage`, `NewJobForm` y `JobList`, y el test que abre cada estado. El tema solo se aplica en el catálogo; en la aplicación lo activa E1-1.3. Desbloquea E1-1.3 y los tickets de interfaz que vengan después. No cierra ningún criterio. \
**Depende de:** — \
**Talla:** M. Dos piezas nuevas sin patrón previo (el tema y el programa del catálogo), un script y dos tests; las decisiones ya están tomadas en la guía y en ADR-0017. \
**Riesgo:** bajo \
**Nota de riesgo:** que el test del catálogo solo compruebe que cada estado se pinta, no que se vea bien, y dé una falsa tranquilidad. Lo cubre la revisión manual de C-UI-6. Que `dev/` no entre en la imagen y `./components.sh` no arranque: probarlo desde un clon limpio. \
**Definición de terminado:** proyecto + N-HAB-1, N-HAB-2 + C-UI-2, C-UI-4, C-UI-5 + C-ENT-1, C-ENT-2, C-ENT-3
- `CLAUDE.md` apunta a la guía de interfaz en «Dónde está cada cosa». *(propia)*

### Cobertura

| Criterio | Lo cierra | Contribuyen |
|---|---|---|
| CA-1 | E1-1.3 | E1-1.1, E1-1.2 |
| CA-2 | E1-1.3 | E1-1.1 |
| CA-3 | E1-1.3 | E1-1.1 |
| CA-4 | E1-1.3 | E1-1.1 |
| CA-5 | E1-1.3 | E1-1.1 |
| CA-6 | E1-1.1 | — |
| CA-7 | E1-1.1 | — |
| CA-8 | E1-1.1 | — |
| CA-9 | E1-1.2 | E1-1.1, E1-1.3 |
| CA-10 | E1-1.3 | E1-1.1, E1-1.2 |
| CA-11 | E1-1.1 | — |
| CA-12 | E1-1.3 | E1-1.1 |
| CA-13 | E1-1.3 | E1-1.1 |

### Dependencias

```mermaid
flowchart LR
  T1["E1-1.1 - El encargo nace con cliente, proyecto y fecha de comienzo"] --> T2["E1-1.2 - Guardar la fecha de comienzo"]
  T1 --> T3["E1-1.3 - Crear el encargo con los tres datos desde la pantalla"]
  T2 -.-> T3
  T4["E1-1.4 - Tema y catálogo de estados"] --> T3
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

### Orden de implementación

| Orden | Ticket | Motivo | En paralelo con |
|---|---|---|---|
| 1 | E1-1.1 | E1-1.2 y E1-1.3 no pueden empezar sin él | E1-1.4 |
| 2 | E1-1.4 | E1-1.3 no puede empezar sin él; riesgo bajo y sin dependencias | E1-1.1, E1-1.2 |
| 3 | E1-1.2 | Más arriesgado que E1-1.3 (migración difícil de deshacer), y E1-1.3 lo necesita para cerrar | E1-1.3, E1-1.4 |
| 4 | E1-1.3 | Necesita E1-1.4 y solo se cierra con E1-1.2 hecho; es el de más valor | E1-1.2 |
